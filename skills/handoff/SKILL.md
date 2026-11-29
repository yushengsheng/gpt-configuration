---
name: handoff
description: >-
  Use when capturing decisions, implicit knowledge, in-progress work, and
  references to TODO or git that would otherwise be lost between sessions.
---

# Handoff

Generate `HANDOFF.md` with the context that would be lost between the current session and the next session. Do not duplicate content already in `TODO.md`, `CHANGELOG.md`, or git history; reference those sources instead.

Create or update the file directly for an authorized handoff or unfinished work that needs cross-session continuity. For read-only analysis, explain the handoff in the conversation without writing files. Completed work needs no handoff merely because changes remain uncommitted. Current user authorization controls execution; a handoff document itself does not grant permission.

# Information Source

Default to **conversation context only**: what was discussed, committed, decided, and left open during the current session.

Only read external sources such as `git log`, `TODO.md`, `PLAN.md`, and `git status` when conversation context is insufficient. For example, read them when handoff is requested at the start of a session to capture prior state.

# Generating HANDOFF.md

## Sections

### 本次完成

For committed work, list commit references without repeating their full summaries:

```markdown
## 本次完成

- f64cc21 fix(plugin): 修正安装命令路径
- c450434 docs: 安装文档更新
```

For completed uncommitted work, use an `(uncommitted)` note with a concise file or changelog reference. Never invent a commit or classify completed work as unfinished merely because it is uncommitted.

### 进行中 / 未完成

List work that is actually unfinished: partially implemented, blocked, or still awaiting required verification. Completed uncommitted changes belong in completed work with an `(uncommitted)` note; their Git status alone does not make the task unfinished. Reference untouched pending tasks in `TODO.md` instead of duplicating them.

```markdown
## 进行中 / 未完成

- 隔离验收尚未完成，见 TODO.md 第 3 项及相关失败记录
- 用户已授权的发布仍待验证产物并推送；保留当前分支与提交引用
```

### 待决定

This is the most important section. Capture only decisions genuinely discussed but not finalized. Do not invent hypothetical decisions or list topics that were never raised.

- Options considered and why no conclusion was reached
- Trade-offs the user is still weighing
- Questions raised but not answered

```markdown
## 待决定

- 插件发布节奏：用户想先本地验证再推远程，但完整安装流程仍待真实环境确认
```

If nothing was discussed but left open, write `无`. Never pad this section.

### 关键上下文

This is the second most important section. Capture ideas, design rationale, and decision context that informed choices but are not recorded in code or docs:

- Brainstorming ideas that were not implemented
- Why one option was chosen over another
- User preferences or constraints expressed in conversation
- Strategic thinking about project direction

```markdown
## 关键上下文

- Commit 规范选 Conventional Commits 而非自定义格式，主要为了可读性；自动 changelog/版本号工具链暂不作为当前目标
- Handoff 设计原则：引用不重复，重点写盲区；本次完成用 git hash，进行中引用 TODO 项号
```

If there is no such context, write `无`.

### 备注

Capture technical gotchas, runtime quirks, and workarounds discovered during the session. These are reference notes for future debugging, not project-direction context.

```markdown
## 备注

- PowerShell 默认编码可能影响中文输出，读取 markdown 时优先显式使用 UTF-8
```

This section is optional; omit it when there is nothing to note.

### 下一步

Provide one to three brief, actionable bullets:

```markdown
## 下一步

- 本地测试插件安装路径
- 同步安装和升级说明
```

### 上下文恢复（可选）

Include `上下文恢复` when the user requests it or concrete references are necessary to resume unfinished work reliably. Otherwise omit it. Use evidence-backed references rather than offering an extra draft-selection workflow.

Write a brief, execution-ordered recovery path so that following them from top to bottom restores the working context: the goal, progress, design rationale, pending decisions, and next action. Do not impose a fixed item limit; use as many steps as needed, but keep every step concise.

For each step, prefer a concrete reference and state why the next session should read it:

- A specific section or item in `TODO.md`, `PLAN.md`, or `CHANGELOG.md`
- A commit or commit range
- `git status` or a focused `git diff`
- A relevant file or another section of `HANDOFF.md`

Only add a small amount of explanatory text when references cannot preserve the necessary implicit context. Do not repeat content from `本次完成`, `进行中 / 未完成`, `待决定`, `关键上下文`, or `下一步`.

The final step should summarize recovered scope and continue only when the current user has authorized that work. Ask when a key decision or authorization is missing; do not require an extra confirmation for an already authorized continuation.

```markdown
## 上下文恢复

1. Read `PLAN.md` section "Current phase" to recover the goal and scope.
2. Read `TODO.md` item 3 and `git diff -- src/state.js` to recover current progress and the unfinished implementation.
3. Read `HANDOFF.md` sections `待决定` and `关键上下文` to recover open choices and design rationale.
4. Read `HANDOFF.md` section `下一步`, summarize the recovered scope, and continue the action authorized by the current user; ask if scope or authorization is missing.
```

# User Interaction

Treat this workflow as internal instructions; do not copy it into `HANDOFF.md`.

1. Gather only the context needed to preserve decisions, unfinished work and the next action.
2. If an existing `HANDOFF.md` is present, retain still-relevant context while replacing the stale session state.
3. Write the concise handoff directly when authorized; include concrete recovery references when useful.
4. Report its path and any genuine unresolved decision. Show a draft first only when the user requested review or a missing decision prevents a correct handoff.

# Rules

- Always overwrite `HANDOFF.md`; never append, because it represents the current session state
- Keep it short and reference `TODO.md`, `CHANGELOG.md`, or git instead of repeating them
- Prioritize `待决定` and `关键上下文`; if both are empty, prompt the user to consider what the next session should know
- Add the session date and topic below the heading: `> 本次会话：YYYY-MM-DD · topic`
