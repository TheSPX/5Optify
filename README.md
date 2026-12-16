<div align="center">

<img src="assets/banner.svg" alt="5Optify - FiveM resource engineering and optimization skill" width="100%"/>

<br/>

![type](https://img.shields.io/badge/type-agent%20skill-ff7a1a?style=flat-square)
![platform](https://img.shields.io/badge/platform-FiveM%20%2F%20Cfx.re-2ee6c8?style=flat-square)
![langs](https://img.shields.io/badge/Lua%20%7C%20JS%20%7C%20C%23%20%7C%20NUI%20%7C%20SQL-262c3a?style=flat-square)
![license](https://img.shields.io/badge/license-MIT-7bdc6a?style=flat-square)

</div>

<img src="assets/divider.svg" width="100%"/>

## What is 5Optify?

5Optify is an instruction pack that turns an AI coding agent into a disciplined FiveM resource engineer. Load it, and the agent stops guessing: it inspects your runtime first, finds the real hot paths, changes the highest-impact things first, and proves the result with measurements.

It is not a library and it adds nothing to your server. It is a skill (`SKILL.md`) plus repository instructions (`AGENTS.md`) and two reference documents that an agent reads while it works on your resources.

The central rule: never claim a performance gain without a measurement, and never trade correctness or security for a lower idle `resmon` number.

## What it covers

<img src="assets/pillars.svg" width="100%"/>

| Area | What the agent is told to do |
| --- | --- |
| Client scheduling | Events over polling, `Wait(0)` only for real frame work, cached handles with correct invalidation |
| Algorithms | Indexed lookups, spatial grids for proximity, chunked work with a budget |
| Server | Capture `src` before yielding, serialize conflicting ops, bounded queues, backoff with jitter |
| Network | Interest-scoped delivery, deltas after a snapshot, payload x recipients x frequency estimates |
| OneSync | Owned-entity registries, cleanup on stop and disconnect, routing buckets for real isolation |
| Database | Parameterized SQL, indexes from real access patterns, atomic conditional updates |
| NUI | Deltas and throttling, suspend hidden work, respond on every callback path |
| Assets | Inventory sizes, LODs, collision, texture budgets, Legacy/Enhanced compatibility |
| Security | Server-side validation, rate limits with bounded state, no trust in client rewards |

<img src="assets/divider.svg" width="100%"/>

## How the agent works

<img src="assets/workflow.svg" width="100%"/>

1. Inspect the repo, manifests, framework, artifact and game build. Do not assume a framework.
2. Map hot paths and fan-out by players, entities, zones and requests.
3. Baseline with a reproducible scenario. Without runtime access, label findings static and give the exact tests to run.
4. Prioritize algorithmic, scheduling, network and database changes before micro-optimizations.
5. Implement small, reviewable changes with regression tests.
6. Reprofile under identical conditions and report before/after, trade-offs and what remains.

## The scheduling idea

<img src="assets/lanes.svg" width="100%"/>

The biggest wins usually come from doing less work, not from faster work. A thread that runs every frame for something that changes once a minute is the typical offender. The skill pushes the agent from the top lane to the bottom lane, as far as the gameplay allows:

- Polling everything every frame is the worst case.
- Adaptive polling, with enter/exit hysteresis so it does not flicker at a boundary, is the common middle.
- Event or state-change driven work costs nothing until something happens.

The figure is a scheduling model, not a benchmark.

<img src="assets/divider.svg" width="100%"/>

## Honest reporting

<img src="assets/labels.svg" width="100%"/>

The agent must tag each finding as `MEASURED`, `STATIC`, `INFERRED` or `NOT TESTED`. Fabricated profiler data, player counts and FPS gains are explicitly forbidden. See [references/audit-and-benchmarks.md](references/audit-and-benchmarks.md) for the test matrix, patterns and report template.

## Release gates

<img src="assets/gates.svg" width="100%"/>

The suggested idle target for a lightweight script is 0.05 ms or less on a specified test client. It is an illustrative budget, not a platform requirement; real budgets are set per workload.

<img src="assets/divider.svg" width="100%"/>

## Repository layout

```
5Optify/
  SKILL.md                         the skill (name: fivem-optimization)
  AGENTS.md                        short repo-level instructions for agents
  references/
    audit-and-benchmarks.md        test matrix, patterns, checklist, report format
    sources.md                     documentation links and evidence boundaries
  scripts/
    build-readme-assets.py         generates the PS1-style assets/*.svg
    install.py                     copies the skill into an agent skills folder
  tests/
    validate.py                    checks frontmatter, sections, links, SVGs
  assets/                          animated SVGs used by this README
```

## Install

The skill folder name must match the skill name, `fivem-optimization`.

Use the installer (it copies `SKILL.md` and `references/`):

```
python scripts/install.py --dest <your-agent-skills-dir>
```

Examples of `<your-agent-skills-dir>`: `~/.claude/skills` for Claude Code, or the `skills` folder of your Hermes profile. Add `--dry-run` to preview.

Or by hand: create `<skills-dir>/fivem-optimization/`, then copy `SKILL.md` and `references/` into it.

To apply it to a single FiveM repository, copy `AGENTS.md` and `SKILL.md` (and `references/`) into that repo's root. Agents that read `AGENTS.md` will pick up the rules automatically.

## Use

Ask your agent for the work in plain words. The skill triggers on creating or modifying a resource, investigating hitches, reducing `resmon`, reviewing scalability, or preparing a production release. For example:

```
Audit resources/[jobs]/garage for hot paths and report findings with evidence labels.
```

## Develop

```
python scripts/build-readme-assets.py   # regenerate assets/*.svg
python tests/validate.py                # run the checks
```

The README art is PS1 style: a 320-pixel-wide canvas scaled up, dithered blue menu windows, a built-in 5x7 bitmap font drawn as paths, and stepped (low frame rate) animation. It uses CSS animation only, with no JavaScript, no fonts and no external images, so it animates inside GitHub README images.

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines and [CHANGELOG.md](CHANGELOG.md) for history.

## License

MIT. See [LICENSE](LICENSE).

<img src="assets/footer.svg" width="100%"/>
