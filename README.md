# MOSS — Mongolian Open Source Services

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

[![UB traffic simulation: Peace Ave today vs a one-way loop round Sukhbaatar Square](projects/ub-traffic-jam/03-solution-simulation/results/media/corridor-today-vs-loop-20min.png)](projects/ub-traffic-jam#simulation)

*001: Peace Ave simulation, minute 20, today (top) vs a one-way loop round Sukhbaatar Square (bottom). Synthetic demand, not yet calibrated.*

## Licenses

- Code: MIT ([LICENSE](LICENSE))
- Data and write-ups: CC BY 4.0, unless a source's license says otherwise (noted per dataset)

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).
