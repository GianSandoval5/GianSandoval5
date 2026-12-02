# GIAN OS / Architecture Lab

Three small engineering missions. Think through each scenario before opening its solution.

[Return to GIAN OS](../README.md)

## Mission 01 — Offline payments

A mobile banking app loses connectivity immediately after submitting a transfer. The user taps Retry. How do you avoid duplicate transfers while keeping the experience understandable?

<details>
<summary>Reveal the architecture</summary>

Use a stable idempotency key for the logical transfer, enforced by the server with atomic transaction semantics. Keep an explicit pending state, reconcile using a status endpoint, and avoid interpreting a timeout as a failed payment. Require confirmation before creating a new logical transfer. Never persist sensitive payment secrets in plain text.

**Trade-off:** eventual reconciliation makes the UX more complex, but protects correctness when delivery is uncertain.

</details>

## Mission 02 — Independent microapps

Two teams release features on different schedules. How do you prevent one feature from breaking another through shared internal state?

<details>
<summary>Reveal the architecture</summary>

Define a stable shell contract for navigation, authentication, observability and design tokens. Keep feature state private, use versioned interfaces and explicit dependency injection, and enforce boundaries with contract tests. Treat cross-feature events as documented contracts rather than shared mutable objects.

**Trade-off:** versioning and integration testing add cost but reduce coupling.

</details>

## Mission 03 — Realtime under pressure

A realtime map receives hundreds of location events per second, but the screen only needs to display the latest position of each vehicle. How do you prevent the UI from becoming overloaded?

<details>
<summary>Reveal the architecture</summary>

Separate ingestion from rendering. Coalesce events by vehicle ID, apply bounded buffering and sample updates at a UI-appropriate cadence. Preserve durable events separately if the product requires an audit trail. Detect stale data and reconnect with backoff; test burst traffic and memory pressure.

**Trade-off:** coalescing reduces visual latency and work, but intermediate positions may not reach the UI.

</details>

> Easter egg: the first letters of **Design, Build, Contribute** form the system's operating principle: DBC. Every mission starts with a clear decision, not a framework.

