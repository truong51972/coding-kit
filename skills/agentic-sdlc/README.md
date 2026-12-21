# Agentic SDLC

[Agentic SDLC](SKILL.md) guides coding agents from backlog planning through release on GitHub, GitLab and Azure DevOps. The flows below use GitHub terms. You can assign work directly or enable the [T3 dispatcher](https://github.com/truong51972/coding-kit/blob/main/t3-workflow/work-item-dispatcher/README.md) for automatic scheduling.

## 1. Plan an Epic

The [backlog workflow](references/manage-backlog.md) turns an outcome into testable tasks. With Epic dispatch enabled, the owner can select the whole Epic while its children stay in Backlog.

```mermaid
sequenceDiagram
    actor Owner
    participant Agent
    participant Board
    Owner->>Agent: Define the outcome and constraints
    Agent->>Board: Check existing work and dependencies
    Agent-->>Owner: Propose tasks, criteria and optional estimates
    Owner->>Agent: Approve backlog changes
    Agent->>Board: Create or update the Epic and its children
    Agent->>Board: Link prerequisites and verify the plan
    Owner->>Board: Move the Epic to Ready when approved
```

## 2. Dispatch eligible work with T3

The optional [coordinator](references/coordinator.md) checks scope, prerequisites, priority and capacity. In this example, B depends on A. They can share a PR only if they have the same approved delivery group, fit the point limit and can ship together.

```mermaid
sequenceDiagram
    participant Board
    participant T3
    participant Agent
    T3->>Board: Read Ready and active Epics
    Board-->>T3: A (2 points), B (3 points), B blocked by A
    alt Epic prerequisite open or no capacity
        T3->>T3: Defer this Epic and check other work
    else A and B can ship together
        T3->>Board: Claim A and B as In Progress
        T3->>Agent: Start one thread for A then B
    else A must merge first
        T3->>Board: Claim A only
        T3->>Agent: Start A and leave B queued
    end
    opt First successful launch
        T3->>Board: Move the Epic to In Progress
    end
```

## 3. Deliver a task or group

The [implementation workflow](references/implement-work-item.md) uses one PR for the assigned work. [Review](references/review-work.md) is read-only by default. [Delivery](references/deliver-change.md) requires merge authorization and verified completion.

```mermaid
sequenceDiagram
    participant Board
    participant Agent
    participant PR as PR and CI
    actor Owner
    Agent->>Board: Verify scope, ownership and blockers
    opt A new blocker appears
        Agent->>Board: Record the blocker and mark work Blocked
        Agent->>Board: Verify resolution and restore In Progress
    end
    Agent->>PR: Open or reuse the PR and link every issue
    loop Until required checks pass
        Agent->>PR: Implement, test and push
        PR-->>Agent: Report checks for this revision
    end
    Agent->>Board: Move linked items to In Review
    opt Owner requests changes
        Owner->>Agent: Provide actionable feedback
        Agent->>Board: Return to In Progress
        Agent->>PR: Update the same PR and revalidate
        Agent->>Board: Restore In Review after checks pass
    end
    Owner->>PR: Approve and merge
    Agent->>Board: Verify each linked issue reached Done
```

## 4. Release a version

The owner selects the version. One [release task](references/release-task.md) holds evidence across all candidates. The project supplies the build, deployment and acceptance workflows.

```mermaid
sequenceDiagram
    actor Owner
    participant Task as Release task
    participant Agent
    participant CI as Project CI/CD
    Owner->>Task: Select v1.0.1 and move it to Ready
    Agent->>Task: Confirm scope and mark In Progress
    loop Each candidate, starting with v1.0.1-rc.1
        Agent->>CI: Build approved revision and test in isolation
        CI-->>Agent: Return artifact digests and test results
        Agent->>Task: Record candidate evidence
        alt Blocking defect
            Agent->>Task: Link approved fixes and mark Blocked
            Agent->>Task: Resume In Progress after verified fixes
        else Acceptance passed
            Agent->>Task: Move to In Review
        end
    end
    Owner->>Agent: Approve exact candidate and digests
    Agent->>CI: Promote the approved artifacts unchanged
    CI-->>Agent: Confirm stable version and digests
    Agent->>Task: Verify publication and mark Done
```

Stop for owner review if attempts repeat without progress or reach the project limit.
