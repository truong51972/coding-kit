# <ID> — <type> — <severity for Bug only> — <observable impact>

Use one entry per independently fixable symptom. For example, a missing
start action and an obstructed editor after starting can be fixed separately.

- Goal, environment, build, role, client or surface (viewport for UI) and relevant starting state
- Minimal user steps and actual outcome, including the first failure and recovery
- Expected outcome and basis, user impact and any workaround
- Evidence — sanitized observation or capture, occurrences / attempts, measured
  wait when relevant. Mark unknown measurements explicitly. Never invent numbers.

Include only applicable fields below. Leave priority and sequencing to the team.

| Type | Decision and extra fields |
| --- | --- |
| Bug | Observable failure of expected behavior, including unintended clipping or overlap that obscures content. Give severity. |
| Enhancement | Concrete friction or design preference tied to the goal. Suggest a change and an observable success criterion. |
| Needs verification | Name the missing check and perform it now if safe and feasible. Use for unexplained 5xx responses or incidental console errors without visible impact. |
| Environment | Cite independent infrastructure evidence explaining the failure. A status code alone is insufficient. |

Separate a proven UI defect such as an obscured error message from uncertainty
about the underlying service failure. Record tooling limitations separately.

**Bug severity** applies only to the observed impact.

- Critical — confirmed loss of previously persisted data, exposure or widespread outage.
- High — a core task fails with no practical workaround, including a save that does not persist.
- Medium — substantial disruption with a workable recovery.
- Low — localized defect with little effect on task completion.
