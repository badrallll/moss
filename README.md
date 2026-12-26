# MOSS — Mongolian Open Source Services

[![Where do Ulaanbaatar's traffic jams start? Map of Sukhbaatar Square with model traffic](docs/hero.png)](projects/ub-traffic-jam)

**Улаанбаатарын түгжрэл хаанаас эхэлдэг вэ?** MOSS бол түгжрэлийн жинхэнэ шалтгааныг өгөгдлөөр олох нээлттэй эхийн
төсөл. Хэн ч шалгаж, засаж, нэмж болно.

**[Асуудал / The problem](projects/ub-traffic-jam)** · **[Туслах / Help](#help-in-five-minutes)** · **[Хувь нэмэр / Contributors](#contributors)**

*The picture is a computer model with assumed traffic, not a live view. Nothing has been measured on the street yet.*

---

An online, open-source database of engineering work on real Mongolian problems.
Each project goes from **understanding a problem**, through **measured research**,
to a **tested solution** — and publishes its data, code and findings in the open
so anyone can check, reuse or improve them.

## Principles

1. **Evidence first.** No solution before the problem is measured.
2. **Open by default.** Code, data and write-ups are public unless they contain personal data.
3. **Reproducible.** Every number in a report can be rebuilt from data + scripts in the repo.
4. **Stage gates.** A project only moves to the next stage when the current stage's exit criteria are met.

## How a MOSS project runs

| Stage | Question | Output |
|---|---|---|
| 1. Understand | Is the problem real, how big, where? | Problem report + go / no-go decision |
| 2. Research | Why does it happen at each location? | One research file per location, shared dataset |
| 3. Solve & simulate | What change fixes it, and by how much? | Proposed fixes + simulation results |

Template: [docs/project-template.md](docs/project-template.md)

## Projects

| # | Project | Stage | Folder |
|---|---|---|---|
| 001 | UB traffic jam problem | 1 — Understand | [projects/ub-traffic-jam](projects/ub-traffic-jam) |
| 002 | UB winter air pollution | 1 — Understand | [projects/ub-winter-air](projects/ub-winter-air) |

## Licenses

- Code: MIT ([LICENSE](LICENSE))
- Data and write-ups: CC BY 4.0, unless a source's license says otherwise (noted per dataset)

## Help in five minutes

You do not have to be an engineer. A free GitHub account is enough.

| Туслах | Help | Where |
|---|---|---|
| Замын хугацаагаа бичих | Time your commute on Peace Avenue | [#2](https://github.com/badrallll/moss/issues/2) |
| Уулзварын зураг илгээх | Send a junction photo, taken from a safe place | [#1](https://github.com/badrallll/moss/issues/1) |
| Буруу байршлыг засах | Fix a wrong location | [#3](https://github.com/badrallll/moss/issues/3) |
| Дараагийн уулзварыг сонгох | Choose the next junction to study | [#4](https://github.com/badrallll/moss/issues/4) |

To add code or data, see [CONTRIBUTING.md](CONTRIBUTING.md).

## Contributors

Ideas count as much as code.

| Who | Contribution |
|---|---|
| [Badral](https://github.com/badrallll) | Started the project; research, model and code |
| Enkhtaivan, CEO of ARSH | Idea: a camera system for counting traffic |
| [Sukh-Ochir](https://github.com/Sukh-Ochir927) | Idea: a web viewer for the simulation ([#5](https://github.com/badrallll/moss/issues/5)) |

Details and how to be added: [CONTRIBUTORS.md](CONTRIBUTORS.md).
