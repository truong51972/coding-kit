# Agentic SDLC family

Install all eight sibling directories together. Replace existing invocations of `agentic-qa` with `agentic-sdlc-product-test`. Existing private QA sessions remain under `.agentic-qa/`.

```sh
npx skills add truong51972/coding-kit --skill agentic-sdlc agentic-sdlc-backlog-create agentic-sdlc-work-item-burn agentic-sdlc-bug-create agentic-sdlc-bug-fix agentic-sdlc-code-review agentic-sdlc-product-test agentic-sdlc-release
```

For browser-based product testing, also install [Playwright CLI](https://github.com/microsoft/playwright-cli) and its skill (`npm install -g @playwright/cli@latest`, then `playwright-cli install --skills`). For GitHub App bot routing, also install `github-agent-identity` from `truong51972/coding-kit`.

## Workflows

Call a skill to run its workflow to the stop point.

| Skill | Runs | Stops when |
| --- | --- | --- |
| [Backlog create](../agentic-sdlc-backlog-create/SKILL.md) | Idea to items with criteria | Items are in Backlog |
| [Work item burn](../agentic-sdlc-work-item-burn/SKILL.md) | Confirmed bugs and Ready items, one after another | Nothing eligible is left, or you are needed |
| [Agentic SDLC](SKILL.md) | One named item or change | The item is In review |
| [Bug create](../agentic-sdlc-bug-create/SKILL.md) | A defect report | The bug is linked |
| [Bug fix](../agentic-sdlc-bug-fix/SKILL.md) | One bug or all confirmed bugs | Bugs are retested |
| [Code review](../agentic-sdlc-code-review/SKILL.md) | One change | The review is reported |
| [Product test](../agentic-sdlc-product-test/SKILL.md) | The running product | Results and linked bugs are reported |
| [Release](../agentic-sdlc-release/SKILL.md) | One product version | The approved version is published |

If interrupted, call the skill again with the item or change link. The agent verifies the current revision, deployment and remaining criteria first.

## Flow

1. The agent delivers a whole item in one change where possible, with tests, code review and passing checks. Problems found here are fixed in the same change.
2. It merges to the default branch and tests the deployed result. Problems found here become bugs linked to the item and are fixed forward.
3. The item moves to In review when its criteria are verified. You accept it and set Done. The agent does not wait for that.

Changes reference items without closing them, so one item can have several changes. The item holds one summary per test round and links to its bugs.

## Setup per project

None is required. Nothing has to be added to `AGENTS.md`. The agent finds these itself and asks once when it cannot:

| It needs to know | It looks at |
| --- | --- |
| What a merge triggers | Pipeline configuration, deployment records, documentation |
| Where to test and which commit runs there | The same, plus a version endpoint or image tag |
| Whether it may merge | Branch protection, required approvals, who approved recent changes |

It merges when a merge deploys nothing or deploys outside production. It stops at the change request when a merge would reach production or publish a package, when the effect is unclear, when the change alters the pipeline itself or when other people normally approve changes there. To stop earlier, say so when calling the skill, for example "burn, stop at the PR".

Production always needs approval of the exact version. Project rules such as compatibility stay in the project's own instructions.
