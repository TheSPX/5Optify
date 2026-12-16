---
name: fivem-optimization
description: Design, implement, audit, profile and optimize FiveM resources across Lua, JavaScript, C#, NUI, OneSync, SQL and streamed assets. Use whenever creating or modifying a resource, investigating hitches, reducing resmon usage, reviewing scalability, or preparing a production release.
---
# FiveM Resource Engineering & Optimization

## Mission
Deliver correct, secure, maintainable resources with bounded CPU, memory, network, database and streaming costs. Optimize measured bottlenecks, not cosmetic metrics. Preserve gameplay semantics, compatibility, durability and security. Never claim a performance improvement without measurements; distinguish static findings from verified results.

## 1. Required workflow
1. Inspect repository instructions, manifests, dependencies, framework, FXServer artifact, game build (Legacy/Enhanced), runtime, SQL driver and existing conventions. Identify client/server/NUI/asset boundaries. Do not assume a particular framework or install dependencies without authorization.
2. Map hot paths: per-frame work, periodic tasks, events, callbacks, exports, SQL, replication, asset lifecycle. Estimate complexity and fan-out by players, entities, zones and requests.
3. Establish a baseline with reproducible scenarios and budgets; if runtime access is unavailable, label findings static and provide exact tests to run.
4. Prioritize high-impact algorithmic, scheduling, network and database changes before micro-optimizations. Preserve public events, exports, schemas and behavior unless a migration is authorized.
5. Implement small, reviewable changes with regression tests. Validate cleanup, permissions, failure paths and concurrency.
6. Reprofile under identical conditions; report before/after, limitations, trade-offs and remaining bottlenecks. Do not invent numbers.

## 2. Non-negotiable engineering rules
- Every loop has a yield or bounded termination; every retry has a deadline, backoff and cancellation strategy.
- No database, network, full entity/player scan or expensive synchronous native in a per-frame path unless explicitly justified and profiled.
- Never trust client-supplied identity, rewards, inventory, position claims or permissions for consequential actions. Validate on server.
- Bound queues, caches, event payloads, spawn counts and concurrent requests. Clean up on disconnect, resource stop, state transition and failure.
- Do not hide cost by moving work between resources, delaying it indefinitely, or sacrificing functionality to obtain 0.00 ms idle.
- Avoid arbitrary changes to global server convars, GC settings, network culling, engine pools or framework internals. Verify compatibility and get approval for operational changes.

## 3. Client scheduling and native calls
- Prefer events, state changes, zone transitions and activation-driven work to polling. Poll only when no reliable event exists.
- Separate slow discovery from per-frame rendering/input. Use Wait(0) for actual frame-required natives; use suitable intervals for other work. Never replace frame-required rendering with Wait(5) or Wait(10).
- Adaptive polling must respect maximum acceptable detection latency; use enter/exit hysteresis to avoid boundary oscillation. Increase frequency near relevant locations, suspend when inactive.
- Cache ped, vehicle, model hashes, configuration and coordinates within appropriate lifetimes. Invalidate on respawn, vehicle change, entity deletion or resource restart. Never assume cached handles remain valid.
- Use PlayerPedId() rather than unnecessary local-player lookups; prefer CfxLua vector operations when clearer. Precompute static hashes (including supported compile-time hashes), squared thresholds and static transforms; compare squared distance if no actual distance is needed and benchmark.
- Avoid repeated GetGamePool, enumerators, expensive raycasts, synchronous shape tests and redundant native calls. Prefer asynchronous shape tests with bounded polling. Check cheap eligibility predicates before expensive work.
- Use elapsed time, not frame counts, for time-based gameplay; test at low and high FPS. Use debouncing for inputs and register key mappings where appropriate.
- Do not create duplicate infinite threads for each interaction. A shared scheduler may help when workloads overlap; avoid a monolithic manager that becomes its own bottleneck.

## 4. Algorithms and runtime allocation
- Choose maps keyed by stable IDs for lookups, sets for membership, arrays for dense iteration, spatial hash/grid or zone indexes for proximity. Maintain indexes on insertion, movement and removal.
- Avoid O(P²), O(P×E), repeated sorting, and filtering entire collections for each event; justify unavoidable work. For spatial queries include neighboring cells, negative coordinates, moving items and boundary tests. Small collections may be faster with simple scans.
- Batch/chunk large jobs across ticks with a time or item budget; bound concurrent work and prefer fair scheduling. Do not introduce delays into atomic critical sections.
- Reduce transient table/string/closure allocation in measured hot paths; use table.concat for substantial string building, reuse buffers only if ownership is safe. Avoid per-frame JSON encode/decode and repeated deep copies.
- Use local references where appropriate; avoid premature global-to-local aliasing of every native or blanket claims about pairs/ipairs. Measure before micro-tuning.
- CfxLua is based on Lua 5.4. Monitor allocation and GC spikes; remove retained references first. Do not disable GC or force full collection during active gameplay as an optimization. Evaluate GC modes only in controlled profiling.
- JS: avoid blocking CPU work, unbounded promises, excessive serialization and listener leaks. C#: avoid avoidable allocations, boxing and LINQ in verified hot paths; use supported runtime scheduling and thread-affinity rules. Never assume one language is universally fastest.

## 5. Server scheduling, concurrency and resilience
- Event-driven authoritative services; avoid scanning all players to update one player. Cache framework player objects only with lifecycle-aware invalidation.
- Capture `local src = source` before yielding in Lua event handlers; revalidate session identity and entity validity after asynchronous work (server IDs can be reused).
- Serialize conflicting operations by player/account/entity where appropriate; use database transactions or conditional updates for durable invariants. Avoid check-then-act races across awaits; use idempotency keys for retryable operations.
- Use bounded worker queues, coalesce duplicate reads, cap inflight I/O, apply backpressure, deadlines, exponential backoff with jitter for transient errors. No infinite retries; never retry non-idempotent writes blindly.
- Do not perform blocking HTTP or filesystem work in tick paths; use supported async APIs. Limit response sizes and validate external data. Keep hot-path logging sampled or aggregated; never log secrets.
- Preserve event ordering when required; sequence/version state updates and reject stale changes. Handle resource dependency restart and partial initialization gracefully.

## 6. Network and replication
- Use local handlers for local events; expose network events only when necessary. Target interested players, groups or relevant scopes rather than broadcasting by default.
- Replicate minimal deltas, with initial snapshot and resync for late joiners or missed/out-of-order updates. Include revisions where correctness needs them.
- Estimate payload bytes × recipients × frequency, accounting for overhead separately. Bound message size, frequency and concurrent large transfers. Avoid duplicate payloads and sending static config repeatedly.
- Coalesce rapidly changing noncritical updates, quantize where gameplay tolerates it, and interpolate visual state locally. Do not degrade authoritative precision or responsiveness blindly.
- Use latent events for genuinely large transfers; choose bytes/sec and recipients deliberately. They are not a substitute for reducing payload size and do not eliminate bandwidth cost.
- Prefer granular state bag keys and change handlers for appropriate scoped replication; repeated nested state reads/writes can serialize entire values. Use correct replication flags and ownership; bags are not a trusted database or private storage.
- Avoid global state for player-specific information and avoid frequent state bag writes. Use appropriate interest management for custom data; do not assume ordinary network events automatically follow OneSync scope.

## 7. OneSync and entity lifecycle
- Understand server/client creation, ownership migration, scope, network IDs versus local handles, and routing buckets. Network only entities that need shared gameplay state.
- Prefer local decorative objects; enforce bounded network entity creation and validate model/type/permissions. Use server-created entities where supported and appropriate.
- Avoid expensive scope-enter/leave fan-out; use state bags where suitable. Do not rely on out-of-scope client entities existing or on RPC native success; use timeouts and state reconciliation.
- Keep registry of owned entities with lifecycle metadata; delete only entities the resource owns. Handle despawn, disconnect, bucket changes, resource stop and migration. Release models/animation dictionaries/texture dictionaries after use when supported.
- Request assets once per load operation; poll readiness with yield and deadline; handle invalid models and failed loads. Avoid repeated control-request loops and unbounded respawning.
- Use routing buckets for genuinely isolated sessions, not as blanket performance tuning or a substitute for interior handling. Test cross-bucket isolation and late joins.

## 8. Database and persistence
- Parameterize all SQL; use appropriate prepared statements for repeated queries where supported. Verify installed driver API and result shape. Avoid N+1 queries, SELECT *, unbounded result sets, SQL in hot loops and redundant writes.
- Design indexes from actual WHERE/JOIN/ORDER BY patterns; use EXPLAIN (and safe staging EXPLAIN ANALYZE where supported). Check rows examined, selectivity, locking, slow queries and write amplification. Use keyset pagination for large ordered datasets when appropriate.
- Use async query APIs; awaiting yields the coroutine, not necessarily the whole server. Bound query concurrency and monitor connection pool saturation, queue latency and timeouts.
- Cache session data with explicit owner, TTL/invalidation and maximum size; avoid stale authorization/economy data. Coalesce cache misses. Use dirty tracking and bounded flushes for noncritical state; durable critical writes must commit before success is acknowledged.
- Use transactions/atomic conditional updates for transfers, inventory and other invariants. Check affected rows and rollback paths. Plan safe migrations, backups and index changes; never silently alter production schema.
- Batch writes/reads only where driver supports it and consistency permits. Avoid huge transactions; test contention, disconnect, restart and database outage.

## 9. NUI / browser runtime
- Load production bundles; remove unused dependencies, assets, debug logs and unnecessary polyfills. Lazy-load heavy panels where beneficial; verify resource manifest includes required output files.
- Send NUI messages only for meaningful updates; use deltas, batching and throttling. Avoid per-frame full snapshots, duplicated listeners, hidden timers and continual polling. Suspend hidden UI work and release focus on close/stop.
- Use stable keys, narrow state subscriptions, virtualization for large lists and memoization only where useful. Avoid forced synchronous layout by grouping DOM reads and writes; prefer transform/opacity for animations when appropriate, avoid excessive compositor layers.
- Use requestAnimationFrame only when visible animation requires it; cancel on teardown. Optimize images/fonts and expensive filters, shadows, blur and videos. Profile browser CPU, memory, layouts, paints and GPU separately from resmon.
- Every NUI callback returns a response on all paths; validate payload, bound pending requests and handle timeout/error. Server remains authoritative. Avoid unsafe HTML injection and unnecessary external requests.

## 10. Streamed assets and startup
- Inventory model, texture, map, audio, collision and animation sizes. Remove duplicates and unused assets. Use appropriate texture resolution, compression and mipmaps; avoid blindly lowering quality or applying universal polygon limits.
- Create suitable LODs, tune draw distance with visual testing, simplify collision meshes and reduce excessive materials/draw calls, overdraw, lights and particles. Test dense areas, rapid travel and low-memory clients.
- Use streaming/pool monitors; track VRAM, RAM, pool pressure, download sizes, join time and loading stalls. Do not blindly increase pools or claim script resmon covers asset costs.
- Check Legacy/Enhanced compatibility and use correct asset formats for target build. Verify manifests and dependency constraints; avoid unnecessary shared scripts, broad file globs packaging development artifacts, duplicated frameworks and eager loading of features.
- Lazy initialize expensive feature data where appropriate; avoid simultaneous startup storms, but preserve dependency readiness. Do not combine unrelated resources solely to reduce resource count.

## 11. Security as performance engineering
- Authenticate identity from server context; validate type, range, length, table shape, permissions, entity ownership, server-observed proximity and current state. Reject invalid requests early, before expensive work.
- Use per-action/per-player and appropriate global rate limits with bounded state; clean limiter entries when sessions end. Protect expensive endpoints against distributed spam; avoid logging every rejected packet.
- Never trust client events to award items or money without server validation. Use idempotent operations, replay protection when needed, and audit critical changes. Do not expose secrets in shared/client files.
- Use least privilege for DB/service credentials; no insecure shortcuts to improve metrics.

## 12. Architecture standards for AI coding agents
- Separate presentation, client interaction/rendering, transport, server domain logic and persistence as complexity warrants. Keep single authoritative ownership for each state domain. Use small interfaces, explicit data contracts, descriptive names and dependency adapters for existing ESX/QBCore/Qbox/standalone stack.
- Use data-driven dispatch, finite state machines for meaningful lifecycle states, indexed registries, pure functions for testable rules. Do not replace simple readable conditionals with abstraction for its own sake. Avoid copy-paste branches, magic constants, giant handlers and duplicated tick loops.
- Preserve framework compatibility and public interfaces. Document assumptions, dependencies, configuration, event contracts, lifecycle, failure handling and performance budgets.
- Do not add new libraries merely because they advertise optimization. Inspect their implementation, license, version and measured cost. Reuse existing zone/cache utilities when compatible.

## 13. Verification and release gates
Read `references/audit-and-benchmarks.md` for test matrix, metrics, code patterns and reporting format. Read `references/sources.md` for documentation and evidence boundaries.

Before finalizing: run available lint/type/static checks, unit/integration tests, profile client and server, inspect SQL and NUI if applicable, and test restart/disconnect/concurrency. If any cannot run, explicitly mark NOT TESTED and provide a reproducible command or procedure. Never fabricate profiler data, player counts or FPS gains.

Stop release for security bypass, data corruption, unbounded work/queues, uncancellable retries, owned entity leaks, or a measured regression above agreed budgets. A suggested idle target for a lightweight script is <=0.05 ms on a specified test client; this is an illustrative budget, not a platform requirement. Establish workload-specific budgets for active time, server latency, network and assets. Optimize measured bottlenecks before imposing numeric thresholds.
