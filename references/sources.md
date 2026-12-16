# Sources and Evidence Boundaries

Companion to `SKILL.md`. Lists where the guidance comes from and how far to trust it.

## Primary documentation

- Cfx.re documentation: https://docs.fivem.net/docs/
- Scripting manual (resources, manifests, events, state bags, OneSync): https://docs.fivem.net/docs/scripting-manual/
- Native reference: https://docs.fivem.net/natives/
- Server commands and convars, including `resmon` and `profiler`: https://docs.fivem.net/docs/server-manual/server-commands/
- OneSync: https://docs.fivem.net/docs/scripting-reference/onesync/
- Lua 5.4 reference manual (CfxLua is based on Lua 5.4): https://www.lua.org/manual/5.4/
- Framework and library docs for the stack in use (Qbox, QBCore, ESX, ox_lib, oxmysql): read the installed version, not memory.

## Evidence boundaries

1. Documentation describes intended behavior. Engine behavior can change between server artifacts and game builds; confirm on the artifact and build you deploy.
2. `resmon` shows script cost only. It does not include streamed asset cost, NUI browser cost, GPU cost or network cost.
3. Micro-optimization advice (local aliasing, `#t` vs `ipairs`, string building) is workload dependent. Do not apply it without a profile that shows the path is hot.
4. Community benchmarks are anecdotes. Treat them as hypotheses to reproduce, not as facts.
5. Numeric thresholds in this repository (for example the 0.05 ms idle target) are illustrative budgets, not platform requirements.
6. Behavior of third-party resources must be read from their source in the installed version before relying on it.

## When sources disagree

Prefer, in order: the installed version's source code, official Cfx.re documentation, framework documentation, then community material. Record the conflict and what you verified in the report.
