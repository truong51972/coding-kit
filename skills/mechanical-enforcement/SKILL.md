---
name: mechanical-enforcement
description: Turn engineering rules, recurring coding-agent mistakes, and architectural invariants into deterministic guardrails; design, review, or simplify lightweight, cost-aware CI checks.
---

# Mechanical Enforcement

Make invalid behavior impossible where practical, mechanically detectable otherwise. Maximize useful enforcement per billable CI minute.

## Enforcement

- Inspect the actual invariant, owning source, existing enforcement, and project policy. Enforce durable, valuable rules, not every isolated review comment.
- Prefer architecture and API design that prevent violations, then compiler/type/schema constraints, native lint and static checks. Use small custom checks only when existing mechanisms are insufficient; keep subjective guidance in instructions.
- Enforce at the lowest authoritative boundary. Reuse existing tools and entry points; avoid duplicate rules, speculative infrastructure, and unnecessary dependencies.
- Make diagnostics actionable: identify the violated rule, location, and remediation. Prove representative violating code fails and compliant code passes.
- Never weaken, skip, suppress, or remove checks merely to pass a gate. Change a rule or its exceptions only when the intended contract justifies it and the change is authorized.

## CI as rules

- Keep PR CI a lightweight, deterministic, infrastructure-free enforcement gate: lint, format checks, architecture/dependency rules, forbidden patterns, static configuration validation, lightweight type and security checks.
- Keep functional/unit/regression/integration/E2E testing, application builds, migration execution, and runtime services out of default PR CI. Agents perform relevant local validation; CD owns build, migration and deployment; post-deploy checks verify runtime health and behavior. CI passing does not prove functional correctness.
- Respect existing required gates and explicit project policy; propose scope changes rather than silently removing or relocating mandated checks.
- Reuse the same local and hosted entry point (for example, `make ci`); do not duplicate rule definitions in pipeline configuration.

## Minute-aware job design

- Target each job below 60 seconds, including checkout, setup, checks and cleanup. This is a per-job design target, not a workflow-wide deadline or a reason to skip checks.
- Consolidate compatible checks as steps within the fewest justified jobs. For providers that round usage up per job (such as GitHub-hosted Actions), five 10-second jobs can consume five billable minutes, while a combined 50-second job can consume one if overhead keeps it within 60 seconds.
- Pack useful checks into the available minute with headroom for runtime variation; never add work just to fill a minute. Avoid repeated checkout, runtime setup, tool downloads and dependency installation.
- Split jobs only for meaningful isolation, distinct environments, permissions, incompatible dependencies or demonstrated cost/latency benefit. Do not split simply to meet a time target. Measure actual job durations and provider billing granularity; prefer fewer billable minutes over unnecessary parallelism. Report justified exceptions rather than impose a hard cutoff.
- Cancel superseded runs when safe and supported, and avoid irrelevant triggers without weakening required checks.

## Workflow

1. Identify the rule, anti-pattern or CI cost problem; inspect existing policy and checks.
2. Select the simplest authoritative enforcement and define its valid/invalid cases.
3. Implement only authorized changes; verify positive and negative cases for new or changed rules.
4. Integrate with the canonical local check and lightweight PR gate; consolidate compatible jobs.
5. Measure available validation and timing evidence; report what is enforced, what was tested, cost trade-offs, exceptions and unverified results separately.

Review-only requests remain read-only. The skill is independent of language, CI provider and agent harness. It does not own work-item lifecycle, context persistence, test orchestration or deployment.
