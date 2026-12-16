# Audit and Benchmarks

Companion to `SKILL.md` section 13. Use it to plan measurements, audit a resource and report results honestly.

Rule zero: every number in a report comes from a real run. If a scenario was not run, write `NOT TESTED` and give the command or procedure to run it.

## 1. Evidence labels

Tag every finding with one label.

| Label | Meaning |
| --- | --- |
| `MEASURED` | Reproduced with a tool; before/after values and conditions are recorded. |
| `STATIC` | Found by reading code or config; not yet confirmed at runtime. |
| `INFERRED` | Follows from documented engine behavior; not observed here. |
| `NOT TESTED` | Could not be run in this environment; a procedure is provided. |

## 2. Test matrix

Run each applicable row before and after a change, under identical conditions.

| Scenario | Client | Server | Notes |
| --- | --- | --- | --- |
| Idle (no interaction, resource started) | resmon | resmon | Baseline for the idle budget. |
| Active (feature in use) | resmon, FPS | resmon, tick time | Record player count and entity count. |
| Dense (many players or entities in scope) | FPS, frame time | tick time, network | Stress scope enter/leave fan-out. |
| Join / late join | load time | snapshot size | Check resync of replicated state. |
| Disconnect mid-operation | - | leaks, cleanup | Registries, queues, limiter entries. |
| Resource restart (self and dependencies) | handles, UI focus | state rebuild | `restart <resource>` while players are online. |
| Database outage / slow query | - | retries, queue depth | Bounded retries, no stuck players. |
| Hostile client | - | rejects, CPU | Spam, bad payloads, forged identity. |
| Low-end client | FPS | - | Frame-rate-independent timing. |

## 3. Metrics and where to read them

- Script cost: the `resmon` console command (F8 on the client; server console `resmon` is not the same view). Report ms per resource and the test conditions.
- Script profiling: the built-in `profiler` command (`profiler record <frames>`, then `profiler view`), on client and server. Prefer it over guessing from resmon.
- Frame time and FPS: in-game performance overlay or an external frame-time tool. Record GPU and CPU separately.
- Streaming and memory: the streaming and pool views of the game's debug tooling. Track VRAM and RAM pressure, not only script ms.
- SQL: the driver's slow-query logging, `EXPLAIN` on each hot query, rows examined, and connection pool saturation.
- Network: bytes per second per player and per resource, estimated as payload bytes x recipients x frequency, plus measured values where tooling exists.
- NUI: the browser devtools Performance and Memory panels, profiled separately from resmon.

## 4. Budgets

Budgets are agreed per project. The skill's only default is illustrative: an idle lightweight script at or below 0.05 ms on a specified test client. Define workload-specific budgets for:

- active client ms and server ms
- server event latency (p50 / p95)
- network bytes per second per player
- streamed asset size and join time
- SQL query count and p95 latency per action

## 5. Common patterns

Each pattern below is a shape to look for, with the preferred fix.

### 5.1 Per-frame distance check against many points

Before: one thread at `Wait(0)` loops all points every frame.
After: a slow discovery loop picks nearby candidates (with enter/exit hysteresis); only the nearby set runs at `Wait(0)` for drawing or input.

### 5.2 Polling for a state that raises an event

Before: a loop reads a native every few ms to detect a change.
After: subscribe to the event, state bag change handler or zone transition; poll only when no reliable signal exists.

### 5.3 Check-then-act race on the server

Before: read balance, `await`, then write balance.
After: one atomic conditional update (`UPDATE ... WHERE balance >= ?`), check affected rows, and use an idempotency key for retryable requests.

### 5.4 Broadcast to everyone

Before: `TriggerClientEvent(name, -1, data)` for state few players care about.
After: send to the interested set (scope, group or bucket), send deltas after an initial snapshot, and include a revision for resync.

### 5.5 Unbounded retry

Before: `while not ok do retry() end`.
After: a deadline, exponential backoff with jitter, cancellation on disconnect or stop, and no blind retry of non-idempotent writes.

### 5.6 Entity leak

Before: entities created per action and never tracked.
After: an owned-entity registry with lifecycle metadata, cleanup on despawn, disconnect, bucket change and `onResourceStop`; only delete what the resource owns.

### 5.7 Missing `src` capture

Before: handler yields, then reads `source` (it may have changed or been reused).
After: `local src = source` at the top, and revalidate the session after every await.

### 5.8 NUI message flood

Before: full state snapshot posted every frame.
After: post on meaningful change, batch and throttle, pause hidden UI work.

## 6. Audit checklist

Resource-level:

- [ ] Manifest lists only needed files; no dev artifacts in globs.
- [ ] Dependencies and `fx_version` / game build match the target.
- [ ] No unbounded loops, queues, caches or retries.
- [ ] Client events that grant anything are validated on the server.
- [ ] Rate limits exist for expensive endpoints, with bounded limiter state.
- [ ] SQL is parameterized, indexed for its access pattern, and not in a hot loop.
- [ ] Cleanup exists for disconnect, restart and state transitions.
- [ ] NUI callbacks respond on every path.

## 7. Report format

```
# Optimization report: <resource>

Environment: artifact <build>, game build <build>, framework <name>, <n> players, <n> entities
Scenario: <what was run, how, how long>

## Findings
| ID | Severity | Label | Location | Issue | Fix |
| --- | --- | --- | --- | --- | --- |
| F1 | High | STATIC | client/main.lua:42 | ... | ... |

## Results
| Metric | Before | After | Label |
| --- | --- | --- | --- |
| client idle ms | <measured> | <measured> | MEASURED |

## Trade-offs
## Remaining bottlenecks
## NOT TESTED
- <item>: run <command or procedure>
```

Leave a cell as `NOT TESTED` rather than filling it with an estimate.
