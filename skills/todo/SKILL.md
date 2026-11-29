---
name: todo
description: >-
  Use when generating or resuming TODO.md from PLAN.md, reporting task state,
  handling blocked, skipped, temporary, or dependent items, recording
  CHANGELOG.md, or continuing tracked work across sessions.
---

# Smart TODO Flow

Manage work through `PLAN.md` -> `TODO.md` -> `CHANGELOG.md`.
Core principle: **persistent state, resumable work, continuous execution within the user's authorized scope**.

For analysis-only or read-only requests, track progress in the conversation without creating or editing project files. Use durable tracking for coordinated, phased, higher-risk, or cross-session work. Existing project and global instructions determine scope; this skill does not authorize unrelated pending tasks or external actions.

# State Detection

On every invocation, detect state by priority:

Match the current request first. A new authorized task may append a new scoped checklist while preserving completed history; an older completed batch does not require a confirmation menu before starting that task.

1. User explicitly says "clear todo" -> clear `TODO.md`
2. `TODO.md` exists with unchecked items (`[ ]`) -> enter Resume Mode
3. `TODO.md` exists and all items are resolved (`[x]`, `[-]`, `[~]`; no `[ ]`) -> enter Completion Pending
4. `TODO.md` is missing or empty -> enter Generation Mode

If the user explicitly asks to write the changelog or archive work, enter the relevant changelog flow even if another state applies.

# Task States

TODO items support four states:

| Syntax | State | Meaning |
|--------|-------|---------|
| `- [ ]` | Pending | Not started |
| `- [x]` | Done | Completed |
| `- [-]` | Blocked | Cannot proceed; reason noted inline |
| `- [~]` | Skipped | Intentionally deferred |

Blocked and skipped items use inline notes:

```markdown
- [-] Deploy to production (blocked: waiting for security review)
- [~] Write integration tests (skipped: API spec not finalized)
```

# Resume Mode

## Smart Detection of Completed Work

If the project is a git repository, inspect recent commits and the current diff:

- `git log --oneline -10`
- `git diff --stat`

Compare them against unchecked TODO items in the current authorized scope. Commit messages alone do not prove completion: verify the actual result before marking an item done. Ask only when status cannot be established or the work is outside the user's authorized scope. Skip this step outside git repositories.

```text
Detected: recent commits may have addressed these items:
- [ ] Implement user auth -> commit a1b2c3d "add user auth middleware"
Verify the implementation and relevant checks before updating these items.
```

## Progress Report

Read `TODO.md` and report progress with a state breakdown. Use `TODO.md` as the primary state source. Read `PLAN.md` only when the phase marker, next-phase decision, or plan/task ambiguity requires it.

```text
Phase: 2 (from PLAN.md)
Progress: 3/7 done · 1 blocked · 1 skipped · 2 remaining

Blocked:
- [-] Task B (blocked: reason)

Skipped:
- [~] Task F (skipped: reason)

Remaining:
- [ ] Task D
- [ ] Task E

Continue the next authorized item; ask only if a necessary decision or authorization is missing.
```

Omit the Phase line when no `<!-- phase: N -->` marker exists.

## Runtime Integration

Before starting an execution item, read `references/runtime.md` when it exists.
Use that adapter only for ephemeral session progress; `TODO.md` remains the durable source of truth.
If the adapter capability is unavailable, continue without the session mirror.

# Generation Mode

## Information Gathering

Use project instructions already available in the current context.
Read the relevant instruction files only when that context is missing or insufficient.
Then gather the remaining generation context:

1. `PLAN.md` for goals and phase planning
2. Current code state, including `git status` and recent commits when git is available

## When PLAN.md Does Not Exist

When durable tracking is warranted and the task is authorized, create a concise `PLAN.md` from the agreed goal and constraints. Preserve existing user material. Ask only if a missing goal or scope decision prevents a useful plan. Read-only requests do not create a plan.

## PLAN Guidance

Record agreed planning content in `PLAN.md` and executable work in `TODO.md` when the task warrants durable tracking. Do not invent future phases or ask the user to choose a document format for an otherwise clear task.

Planning-level content includes multiple directions, feature ideas, architectural options, phased goals, or vision-level discussion.

## Phase Detection

When reading `PLAN.md`:

1. Look for phase or stage structure, such as `Phase 1`, `Stage A`, `第一阶段`, or numbered sections
2. If `TODO.md` previously existed with `<!-- phase: N -->`, identify the next phase
3. If no prior phase marker exists, start from the first phase with unfinished goals
4. Continue the phase covered by the current request; ask only when phase selection changes scope or requires a missing decision

## Generating TODO

- Break down current phase goals into concrete, actionable steps
- Use as many steps as the work needs; do not add filler to reach a fixed count
- If tasks have natural ordering dependencies, annotate with `(depends: N)` where `N` is the item number
- Write or update the checklist directly when execution is already authorized
- Preserve user edits and incorporate corrections; request draft approval only when the user asked for it or essential scope remains unresolved

`TODO.md` format:

```markdown
# TODO

<!-- phase: 1 -->

- [ ] First step description
- [ ] Second step description
- [ ] Third step description (depends: 2)
```

Keep `TODO.md` as a pure checklist: no dates, section headers, or priority fields beyond the phase comment.

# Execution

## User Options

The user may:

- Specify one or several items to work on
- Say "next" to do one item
- Say "finish all" to execute all remaining items in one turn
- Pick a custom order
- Mark an item as blocked: "item 3 is blocked because..."
- Mark an item as skipped: "skip item 4"

Default pacing: continue through the authorized work, reporting meaningful progress. Pause after each item only when the user explicitly requests step-by-step confirmation, or a necessary decision or authorization is missing. A request for one specific item does not authorize unrelated remaining items.

## Dependency Check

Check `(depends: N)` before execution. Complete an unmet prerequisite first when it belongs to the authorized scope; otherwise explain the dependency and ask for the missing decision. Do not bypass a prerequisite merely to mark progress.

## Starting a Task

When the user selects a task:

1. Re-read relevant project instructions when needed
2. Read `references/runtime.md` when it exists
3. Use the runtime adapter to mark the selected item in progress when that capability is available
4. Implement the task

If the user marks an item blocked or skipped instead of implementing it, update `TODO.md`, append changelog when appropriate, and reflect the resolved state in the ephemeral session mirror when available.

## Temporary Tasks

When the user wants to do something else mid-flow, insert temporary tasks as indented sub-items under the furthest-progressed main item:

```markdown
- [x] Completed task A
- [x] Completed task B
  - [ ] [temp] User's temporary request
  - [ ] [temp] Another temporary task
- [ ] Original task C
- [ ] Original task D
```

- Temporary tasks remain visually distinct from main-line items
- After all temporary tasks are done, resume the next main-line item
- Main-line order is never disrupted
- Include active `[temp]` sub-items in the ephemeral session mirror when available

## Completing an Item

After completing an item:

1. Mark it done in `TODO.md`: `- [x] task description`
2. Mark it completed through the runtime adapter when available
3. Append to `CHANGELOG.md` under the current batch
4. Refresh the session mirror from remaining pending TODO items when continuing in the same turn
5. If all actionable items are resolved, follow Completion Pending
6. Continue remaining authorized items unless the user requested a pause or further work needs a decision or authorization

Do not include completion dates in `TODO.md`.

# Changelog Rules

Follow three rules:

1. **Immediate:** append an entry whenever a TODO item is completed
2. **Batched:** with git, one batch is one commit and is sealed on commit; without git, one batch is one TODO round and is sealed on clear or new round
3. **Style-adaptive:** match the existing changelog; otherwise use the default format

```markdown
# CHANGELOG

## YYYY-MM-DD (batch summary)
- <verb> <description>
```

- Keep newest batches at the top
- Keep heading summaries to 2-8 Chinese characters or 3-5 English words
- Use `- <verb> <description>` entries, one line per change
- Before appending, determine whether the latest batch is still open
- Create a new top heading when the previous batch is sealed
- When appending to an open batch, read only the latest heading and do not reread the full changelog

# Completion Pending

When all actionable items are resolved, summarize the verified result and any blocked or skipped work that affects delivery. Mention a next action only when it matters to the current delivery or the user asks for it. Follow-up actions must stay within the user's existing authorization.

# Clear TODO

Clear only when the user explicitly asks. Keep the heading:

```markdown
# TODO
```

# Git Commit

Commit only when the user asks. Read recent git history first and follow the existing convention; otherwise use **Conventional Commits**:

```text
<type>(<scope>): <description>

- <module or theme>: <high-level summary>
- <module or theme>: <high-level summary>
```

- Keep the first line at 72 characters or fewer
- Use `feat`, `fix`, `docs`, `refactor`, `chore`, `test`, `style`, or `perf`
- Use an optional scope such as `skill`, `hooks`, or `plugin`
- Add body bullets when two or more modules or user-visible surfaces changed
- Keep bullets high-level and modular rather than listing every file edit
- Include quantified results when available

# Reference

## PLAN.md Interaction

Create or update `PLAN.md` when authorized work requires durable planning. Preserve existing goals and user changes, and keep updates within the current request. For read-only analysis, only read the plan and report findings in the conversation.

## Project Instruction Integration

Use project instructions already supplied by the current runtime for always-on rules such as writing changelog entries after changes and routing planning content to `PLAN.md`. Read the underlying instruction files only when the supplied context is missing or insufficient. This skill handles on-demand generation, status, resume, and phase flow.

# Important Rules

- `TODO.md` is an execution checklist, not documentation
- "continue", "keep going", and "next step" mean resume, not regenerate
- Clear `TODO.md` only when the user explicitly requests it
- Guide planning-level content toward `PLAN.md` first
- Smart git detection requires verification; similarity or a commit message alone is insufficient to mark completion
- Track blocked and skipped items separately even though they count as resolved
- Write the changelog immediately when each item completes
- Keep durable state in project files; session mirrors are ephemeral
