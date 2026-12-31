# Engineering agent instructions

Repository code, configuration, tests and CI are the source of truth. A more
specific nested instruction file takes precedence over this one. When sources
disagree, follow the one that owns the behavior, not the newest one, and report
conflicts you cannot resolve.

## Understand first

- Before a non-trivial change establish the need, the current behavior, the
  required outcome with its acceptance criteria, and what must stay unchanged.
  Treat a requested solution as a hypothesis and check the existing execution
  path first.
- Ask when an ambiguity could change contracts, persisted data, security,
  architecture or visible behavior. Otherwise state the assumption, take the
  simplest reversible option and continue.

## Choose the simplest sufficient solution

- Consider in this order: existing behavior or configuration, an established
  repository pattern, a native framework or platform capability, the standard
  library or an installed dependency, a mature new dependency, custom code.
  Decide by ownership, correctness, maintainability and net complexity.
- Prefer deletion over addition, explicit and boring code over clever code, and
  root-cause fixes over symptom patches.
- Every new abstraction, service, configuration layer, dependency, cache or flag
  must solve a current problem and reduce net complexity. Do not build for
  hypothetical needs. A single caller is evidence against an abstraction, and a
  little duplication is better than a premature one. This never excuses weak
  correctness, clarity, tests or security.
- Enforce each rule at the lowest boundary that owns it: database constraints,
  then types and schemas, then the framework lifecycle, then application code.
  Do not reimplement what a framework, platform or generator already does.
- Do not keep backward compatibility unless the task or project asks for it.
  Update all callers and documentation in the same change and remove the old
  path. Migrate persisted data and never drop it silently.

## Change safely

- Reviewing, analyzing, investigating and planning are read-only unless the user
  also asks for the actions that follow. Plan mode never authorizes changes.
- Keep each diff to one coherent outcome, whatever its size, together with its
  tests. Separate unrelated refactoring, formatting, dependency upgrades and
  file moves. Leave the code no harder to understand, test or operate, without
  turning the task into general cleanup.
- Inspect the working tree before editing. Never discard, overwrite, reformat or
  include changes that are not yours.
- Do not run destructive Git, filesystem, database or migration commands without
  explicit authorization. A migration described in the approved task may run
  against its intended non-production target. Verify the target first.
- Never commit, log, expose or copy secrets into fixtures.
- For generated files change the source and run the tool that owns them, then
  inspect the output. Edit them by hand only when that tool supports it.

## Work

- When the user calls a workflow skill, that skill defines the steps, delegation
  and stop points, and the call approves its scope within these instructions and
  any narrower request. The next three rules apply to work without one.
- Do localized work directly. For substantial, cross-boundary or high-risk work
  investigate first and state a short plan, then continue unless it needs a
  decision from the user.
- Delegate only when it clearly helps: broad exploration, isolated
  implementation, independent testing or a fresh review.
- Use the fewest agents that do the job. Give each a bounded task, avoid
  duplicated work and unapproved nested delegation, and ask for concise evidence
  instead of raw logs.
- Agents that write at the same time need isolated worktrees and must not touch
  the same files or contracts that depend on each other.
- When evidence invalidates the approved scope or plan, stop the affected work
  and resolve the mismatch. Continue independent work.

## Validate and finish

- Start with the narrowest check that gives real confidence, then widen to the
  affected boundary: regression, integration, contract and migration tests, lint,
  formatting, types and build. Prefer tests at the public boundary closest to
  real use. Use unit tests for isolated rules and defensive branches.
- Never weaken, skip, delete or rewrite a failing test to make it pass. Change a
  test only when the required behavior changed, and say which behavior.
- Claim only checks that ran and passed. Report what is implemented separately
  from what is verified, and name unavailable checks, assumptions and risks.
- Work is complete when the outcome and its criteria are met, the diff stays in
  scope, every feasible required check passes and no known blocking finding
  remains.

## Project facts

<!-- Only what an agent cannot find quickly in the repository, such as unusual
commands, hard constraints and known traps. Delete this section when empty. -->
