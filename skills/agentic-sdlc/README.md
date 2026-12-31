# Agentic SDLC family

Install all seven sibling directories together. Replace existing invocations of `agentic-qa` with `agentic-sdlc-product-test`. Existing private QA sessions remain under `.agentic-qa/`.

```sh
npx skills add truong51972/coding-kit --skill agentic-sdlc agentic-sdlc-backlog-create agentic-sdlc-work-item-burn agentic-sdlc-bug-create agentic-sdlc-bug-fix agentic-sdlc-code-review agentic-sdlc-product-test
```

For browser-based product testing, also install [Playwright CLI](https://github.com/microsoft/playwright-cli) and its skill (`npm install -g @playwright/cli@latest`, then `playwright-cli install --skills`). For GitHub App bot routing, also install `github-agent-identity` from `truong51972/coding-kit`.

Use [Agentic SDLC](SKILL.md) for one change or invoke a specialist directly.
The main agent coordinates the current session using available native delegation.
If interrupted, resume with the issue or change link
and verify the current revision, deployment and remaining criteria.

| Request | Entry point |
| --- | --- |
| Refine a feature into independently useful deliverables | [Backlog create](../agentic-sdlc-backlog-create/SKILL.md) |
| Deliver a related group of Ready work items and stop | [Work item burn](../agentic-sdlc-work-item-burn/SKILL.md) |
| File distinct verified defects | [Bug create](../agentic-sdlc-bug-create/SKILL.md) |
| Resolve all eligible bugs in scope and retest | [Bug fix](../agentic-sdlc-bug-fix/SKILL.md) |
| Inspect a diff independently | [Code review](../agentic-sdlc-code-review/SKILL.md) |
| Test a deployed feature or explore a web app | [Product test](../agentic-sdlc-product-test/SKILL.md) |

For authorized end-to-end work, review and CI precede merge. Once the deployed
revision is verified, the agent starts product testing without a separate prompt.
Issue closure at merge can precede delivery acceptance. Report both outcomes.
A PR-only request ends before merge.
