#!/usr/bin/env python3
"""What-if: signals that react like a traffic officer instead of fewer lanes (2026-12-22).

Idea (Badral): keep the lanes, and run the junction like a police officer unblocking it by hand:
don't give green to a movement whose exit is blocked, give it to the movement that can actually
move. The textbook form of this is max-pressure control.

Controller (every 1 s, per signal):
  stages   = the green phases of that signal's program (as loaded, re-timed / J13 plan)
  link pressure = cars halting on its approach lane - cars halting on its exit lane,
                  and 0 if the exit lane is over 85 % occupied (blocked: green there is wasted)
  stage pressure = sum over its green car links
  hold a stage at least 8 s, at most 60 s; switch when another stage's pressure is clearly
  higher (> 1.2 x current + 2), or the current one has nothing to move; 3 s yellow on switch.
Pedestrian crossings keep the state they have in each stage.

All on C1 of study_lanes_islands.py (system package + hard bus lane, lanes kept), 60 % car demand,
600 people/h per crossing round the square, seeds 1-3:
  C5  C1 + "officer" at J13 and J16 only
  C6  C1 + reactive (max-pressure) signals at every junction
  C7  C1 + officer at J13/J16 who keeps the normal plan and only cuts a wasted green short
  C8  C7's rule at every junction

Run inside the SUMO Docker image from the project folder, after study_lanes_islands.py:
  python3 scripts/study_police.py
Appends to 03-solution-simulation/results/lanes-islands.csv
"""
import csv
import os
import sys
import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.environ.get("SUMO_HOME", "/usr/share/sumo"), "tools"))
import study_sw_se_package as P  # noqa: E402
import study_lanes_islands as L  # noqa: E402

W, OUT = P.W, P.OUT
MIN_G, MAX_G, YELLOW, BLOCKED = 8, 60, 3, 0.85
NOSKIP = os.environ.get("POLICE_NOSKIP") == "1"     # check: the skipper without skipping = C1


def active(traci, tls):
    pid = traci.trafficlight.getProgram(tls)
    return next(p for p in traci.trafficlight.getAllProgramLogics(tls) if p.programID == pid)


class Officer:
    def __init__(self, traci, tls):
        self.t, self.id = traci, tls
        prog = active(traci, tls)
        self.stages = [p.state for p in prog.phases
                       if "y" not in p.state.lower() and any(c in "Gg" for c in p.state)]
        links = traci.trafficlight.getControlledLinks(tls)
        self.car = {}                     # link index -> (in lane, out lane) for car links
        for i, ls in enumerate(links):
            for inl, outl, _ in ls[:1]:
                if not inl.startswith(":") and list(traci.lane.getAllowed(inl)) != ["pedestrian"]:
                    self.car[i] = (inl, outl)           # crossings start on a walking area (":...")
        self.cur, self.since, self.yellow_until, self.next = 0, 0.0, -1.0, None
        # take over where the active (re-timed, offset) program is now, so the green wave stays
        green = [i for i, p in enumerate(prog.phases)
                 if "y" not in p.state.lower() and any(c in "Gg" for c in p.state)]
        ph, now = traci.trafficlight.getPhase(tls), traci.simulation.getTime()
        left = traci.trafficlight.getNextSwitch(tls) - now
        if ph in green:
            self.cur = green.index(ph)
            self.since = now - (prog.phases[ph].duration - left)
        else:                                   # in a yellow: next green comes when it ends
            nxt = next((j for j, g in enumerate(green) if g > ph), 0)
            self.cur = (nxt - 1) % len(green)
            self.next, self.yellow_until = nxt, now + left

    def pressure(self, state, q, occ):
        p = 0.0
        for i, (inl, outl) in self.car.items():
            if state[i] in "Gg":
                if occ[outl] > BLOCKED:
                    continue
                p += q[inl] - q[outl]
        return p

    def step(self, now, q, occ):
        t = self.t
        if self.next is not None:
            if now >= self.yellow_until:
                self.cur, self.next, self.since = self.next, None, now
                t.trafficlight.setRedYellowGreenState(self.id, self.stages[self.cur])
            return
        held = now - self.since
        if held < MIN_G or len(self.stages) < 2:
            return
        ps = [self.pressure(s, q, occ) for s in self.stages]
        best = max(range(len(ps)), key=ps.__getitem__)
        cur = ps[self.cur]
        if best != self.cur and (held >= MAX_G or ps[best] > 1.2 * cur + 2 or (cur <= 0 < ps[best])):
            a, b = self.stages[self.cur], self.stages[best]
            y = "".join("y" if x in "Gg" and z in "rs" else x for x, z in zip(a, b))
            t.trafficlight.setRedYellowGreenState(self.id, y)
            self.next, self.yellow_until = best, now + YELLOW


class Skipper(Officer):
    """Officer who keeps the normal plan (order and green times, so the green wave stays) and only
    cuts a green short when it is wasted: none of its car links can move (exit blocked or no
    queue) while another stage has cars waiting."""

    def __init__(self, traci, tls):
        super().__init__(traci, tls)
        prog = active(traci, tls)
        self.dur = [p.duration for p in prog.phases
                    if "y" not in p.state.lower() and any(c in "Gg" for c in p.state)]

    def useful(self, state, q, occ):
        return sum(q[inl] for i, (inl, outl) in self.car.items() if state[i] in "Gg" and occ[outl] <= BLOCKED)

    def step(self, now, q, occ):
        if self.next is not None:
            return Officer.step(self, now, q, occ)
        held = now - self.since
        nxt = (self.cur + 1) % len(self.stages)
        wasted = not NOSKIP and held >= 5 and self.useful(self.stages[self.cur], q, occ) == 0 and any(
            self.useful(s, q, occ) > 0 for j, s in enumerate(self.stages) if j != self.cur)
        if len(self.stages) > 1 and (held >= self.dur[self.cur] or wasted):
            a, b = self.stages[self.cur], self.stages[nxt]
            y = "".join("y" if x in "Gg" and z in "rs" else x for x, z in zip(a, b))
            self.t.trafficlight.setRedYellowGreenState(self.id, y)
            self.next, self.yellow_until = nxt, now + YELLOW


def run_with_officers(cmd, which, netf):
    """Run a sumo command line with the officer controller (used by make_police_gif.py)."""
    import libsumo as traci
    traci.start(cmd)
    ids = traci.trafficlight.getIDList() if which.endswith("all") else sorted(P.corner_tls(netf))
    offs = [(Skipper if which.startswith("skip") else Officer)(traci, i) for i in ids]
    lanes = sorted({ln for o in offs for pair in o.car.values() for ln in pair})
    end = float(cmd[cmd.index("--end") + 1])
    k = 0
    while traci.simulation.getTime() < end:
        traci.simulationStep()
        k += 1
        if k % 2:
            continue
        now = traci.simulation.getTime()
        q = {ln: traci.lane.getLastStepHaltingNumber(ln) for ln in lanes}
        occ = {ln: traci.lane.getLastStepOccupancy(ln) for ln in lanes}
        for o in offs:
            o.step(now, q, occ)
    traci.close()


def simulate(job):
    tag, netf, routes, adds, seed, n, corners, which = job
    import libsumo as traci
    stats = f"{OUT}/{tag}-s{seed}.stats.xml"
    ed = f"{OUT}/{tag}-s{seed}.ed.xml"
    add = f"{OUT}/{tag}-s{seed}.ed.add.xml"
    open(add, "w").write(f'<additional><edgeData id="ed" file="{os.path.basename(ed)}" begin="0" end="3600"/></additional>')
    traci.start(["sumo", "-n", netf, "-r", routes, "-a", ",".join(adds + [add]), "--end", str(W.END),
                 "--step-length", W.STEP, "--seed", str(seed), "--time-to-teleport", "300",
                 "--no-step-log", "--no-warnings", "--collision.action", "warn",
                 "--statistic-output", stats, "--duration-log.statistics"])
    ids = traci.trafficlight.getIDList() if which.endswith("all") else sorted(P.corner_tls(netf))
    offs = [(Skipper if which.startswith("skip") else Officer)(traci, i) for i in ids]
    lanes = sorted({ln for o in offs for pair in o.car.values() for ln in pair})
    k = 0
    while traci.simulation.getTime() < W.END:
        traci.simulationStep()
        k += 1
        if k % 2:
            continue
        now = traci.simulation.getTime()
        q = {ln: traci.lane.getLastStepHaltingNumber(ln) for ln in lanes}
        occ = {ln: traci.lane.getLastStepOccupancy(ln) for ln in lanes}
        for o in offs:
            o.step(now, q, occ)
    traci.close()
    r = ET.parse(stats).getroot()
    v, t, tp = r.find("vehicles"), r.find("vehicleTripStatistics"), r.find("teleports")
    out = {"trips_demanded": n + 2 * W.BUS_PER_HOUR, "trips_completed": int(t.get("count")),
           "not_entered": int(v.get("loaded")) - int(v.get("inserted")),
           "avg_delay_s": round(float(t.get("timeLoss")), 1), "avg_speed_kmh": round(float(t.get("speed")) * 3.6, 1),
           "gridlock_teleports": int(tp.get("total")),
           "collisions": int(r.find("safety").get("collisions")) if r.find("safety") is not None else -1}
    st = r.find("pedestrianStatistics")
    out["peds_done"] = int(st.get("number")) if st is not None else 0
    edges = {e.get("id"): e for e in ET.parse(ed).getroot().iter("edge")}
    for key, eids in corners.items():
        name = {"SW": "J13", "SE": "J16"}[key]
        out[f"{name}_veh_per_h"] = int(sum(float(edges[i].get("left", 0)) for i in eids if i in edges))
        out[f"{name}_wait_veh_min"] = int(sum(float(edges[i].get("waitingTime", 0)) for i in eids if i in edges) / 60)
    return out


def main():
    netf = f"{OUT}/bus-bridges.net.xml"
    src = "d60-C1"
    n = next(int(r["trips_per_hour"]) for r in csv.DictReader(open(L.RES)) if r["scenario"].startswith("C1 "))
    routes = ",".join(f"{OUT}/{src}.{x}" for x in ("rou.xml", "bus.rou.xml", "peds.rou.xml"))
    adds = [f"{OUT}/vtypes-bus.add.xml", f"{OUT}/{src}.stops.add.xml"] + \
        [f"{OUT}/{src}.{x}.add.xml" for x in ("tls", "sysoffsets", "j13")]
    corners = P.corner_edges(netf)
    scen = {"C5 C1 + officer at J13/J16": "corners", "C6 C1 + reactive signals everywhere": "all",
            "C7 C1 + officer skips wasted greens, J13/J16": "skip-corners",
            "C8 C1 + skip wasted greens everywhere": "skip-all"}
    only = os.environ.get("POLICE_ONLY")
    if only:
        scen = {k: v for k, v in scen.items() if k.split()[0] in only.split(",")}
    jobs, meta = [], []
    for name, which in scen.items():
        for seed in W.SEEDS:
            jobs.append((f"d60-{name.split()[0]}", netf, routes, adds, seed, n, corners, which))
            meta.append({"demand_share": 0.6, "car_factor": 1.0, "trips_per_hour": n, "scenario": name, "seed": seed})
    print(f"running {len(jobs)} simulations ...", flush=True)
    with ProcessPoolExecutor(max_workers=6) as ex:
        res = list(ex.map(simulate, jobs))
    old = [r for r in csv.DictReader(open(L.RES)) if r["scenario"] not in scen]
    rows = old + [{**m, **r} for m, r in zip(meta, res)]
    with open(L.RES, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(old[0].keys()), extrasaction="ignore"); w.writeheader(); w.writerows(rows)
    for name in ["B0 today", "B1 system package", "C1 B1 + bus lane", "C2 C1 + smaller J13/J16",
                 *dict.fromkeys(r["scenario"] for r in rows if r["scenario"].startswith(("C5", "C6", "C7", "C8")))]:
        rs = [r for r in rows if r["scenario"] == name]
        m = lambda k: sum(float(r[k] or 0) for r in rs) / len(rs)  # noqa: E731
        done = [round(100 * float(r["trips_completed"]) / float(r["trips_demanded"])) for r in rs]
        print(f"{name:<36} delay {m('avg_delay_s'):4.0f} done {sum(done) / len(done):3.0f}% {done} "
              f"gridlock {m('gridlock_teleports'):5.0f} J13 {m('J13_veh_per_h'):4.0f} J16 {m('J16_veh_per_h'):4.0f}")


if __name__ == "__main__":
    main()
