---
name: agentic-sdlc-release
description: Prepare, test and publish a product version. Use to cut a release, continue a release candidate or ship a hotfix version.
---

# Release a version

Apply the [shared agreement](../agentic-sdlc/references/shared.md). The owner selects the version and starts the release. Keep one `[RELEASE]` item per version across all its candidates. Reuse it on retry, or [record it](../agentic-sdlc/references/record-item.md) when it does not exist. Never let a change close it.

Versions come from the default branch and move forward. Fixes, including hotfixes, are merged there first and ship in the next candidate or version. Use a release branch only when repository policy defines one.

1. **Choose the candidate.** Take the newest default-branch revision whose checks and environment tests passed, or the one the owner names. Compare it with the previous stable version and list the included items with their state, open bugs, migrations and breaking changes. Resolve these before continuing: a critical or high bug without a verified fix in the candidate, and an item still In progress whose unfinished behavior users could reach. A bug waiting for the owner's acceptance is resolved when its verified fix is in the candidate.
2. **Build once.** Check existing tags, builds and runs, then allocate the next candidate, for example `v1.0.1-rc.1`. Resume an interrupted attempt and never overwrite a candidate. Record artifact digests. If artifacts embed their version, agree on the promotion method before the first candidate.
3. **Test it.** Deploy to an environment that later merges do not change. If the project has none, report that and agree on an alternative with the owner. Verify the deployed revision before and after testing. Run the applicable installation, upgrade, migration, integration and regression suites, and [product test](../agentic-sdlc-product-test/SKILL.md) in Targeted mode for the changed journeys.
4. **Record evidence** for each candidate in one comment on the release item: revision, digests, environment, results per criterion, gaps and bug links. Missing or stale evidence prevents acceptance. Distinguish environment failures from product defects.
5. **Fix forward.** File confirmed defects through [bug create](../agentic-sdlc-bug-create/SKILL.md) and resolve release-blocking ones through [bug fix](../agentic-sdlc-bug-fix/SKILL.md). If the candidate needs a changed revision, return to step 1 with a later one, list everything it adds and repeat every step. Otherwise continue to approval once all required evidence passes. Stop after repeated failure without progress and report the needed decision.
6. **Ask for approval.** Move the release item to In review with the included items, known bugs, migrations and breaking changes. Approval covers exactly one candidate and its artifacts. A new candidate needs fresh tests and approval.
7. **Publish** the approved artifacts unchanged once the owner authorizes it. Verify the stable version, revision and digests in production. Reconcile partial publication without duplicating a release. Add the result to the release item. The owner sets Done.
