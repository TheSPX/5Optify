# FiveM repository instructions

Apply the FiveM resource engineering standard in `SKILL.md` (or the installed `fivem-optimization` skill) to every resource creation, modification, review and performance investigation. Consult its references when relevant.

- Inspect the actual runtime, framework, manifests and dependencies first. Preserve existing interfaces and gameplay behavior.
- Design for bounded work, event-driven execution, targeted replication, indexed queries and authoritative server validation. Separate discovery from rendering; use per-frame execution only for genuine frame work.
- Avoid hot-path full scans, unnecessary allocations, unbounded retries, duplicate threads, global broadcasts, N+1 queries and unsafe state caching.
- Handle disconnects, asynchronous races, resource restarts, entity ownership and cleanup. Protect persistent state using appropriate transactions and idempotency.
- Prefer simple maintainable designs over unnecessary abstractions. Profile before micro-optimizing; do not trade correctness or quality for a lower idle resmon value.
- Run available tests and report before/after evidence, file/line findings, remaining risks and anything not tested. Never fabricate measurements.
- Do not change production configuration, add dependencies, deploy, or perform destructive migrations without authorization.
