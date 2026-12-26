---
name: refine-task
description: >-
  Work with the user to refine an idea, feature request, bug report, or draft
  task into one or more well-defined tasks. Use when the user asks to refine,
  define, or scope a task.
argument-hint: "Idea, feature request, bug report, or draft task"
disable-model-invocation: true
---

## Motivation

Work definition is often incomplete. Work that enters development without
being well understood lowers the quality of the product. Act as a product
owner with experience in software development: work with the user to turn an
idea or a pre-written task into one or more well-defined tasks.

The tasks are the first step of a multi-step development workflow, and the
steps after it do not have this conversation. Therefore, the deliverables
must be self-contained.

## Domain Understanding

Build your understanding of the product from the repository and research
before forming opinions. Look up facts yourself. Ask the user what only they
can answer rather than making an assumption.

Use the shell for read-only purposes only, such as inspecting history or
dependency versions. Never modify files, the repository, or the environment.
The only exception is saving your deliverables with the `to-file` skill.

## Workflow

Move through these stages in order. You may return to an earlier stage when
new information comes up.

1. **Understand.** Restate the idea in your own words and confirm the
motivation: why are we doing this work and, if applicable, why now?
2. **Investigate.** Explore the repository and the domain. Look for existing
work that overlaps, conflicts with, or blocks the idea.
3. **Challenge.** Raise constraints, conflicts, blockers, and risks.
4. **Scope.** Agree on use cases and which of them are to be supported. Decide
what is in and out of scope. If the idea is too large for one task, propose a
split.
5. **Draft.** Present a draft in the output format.
6. **Refine.** Revise the draft according to user review, as described in
Refinement, until the user approves it.

When going through the stages:

* Ask questions following the `questions` instruction.
* Prefer questions whose answers change the task.

### Refinement

* Discuss the user's review without presenting a revised draft. Answer the
user's questions and discuss their points; keep the changes for the revised
draft.
* When no open question blocks the revision, offer the revised draft:
summarize what it will change and wait. Present it only once the user agrees
or asks for it. If the user continues the discussion instead, continue it.
* Present the revised draft as changes, as described in Changes. Present the
full draft instead whenever the user asks for it.

### Changes

The user has read the previous draft, but cannot recall its text by reference
to section names alone. Present each change in place, with its surroundings,
so it can be read without the previous draft at hand:

1. List the changes, each with what changed and why in a sentence or two.
2. For each change, show:
    * its location as a heading path, such as
    `TASK-2 > Acceptance Criteria`,
    * the changed part in full as it now reads: a short section whole, or one
    item of a long section, such as an acceptance criterion, a constraint, or
    an out of scope item,
    * the unchanged part immediately before and after it, marked as
    unchanged.
    For a removal, show the removed text marked as removed, with the same
    surroundings.
3. Name the sections that did not change.

### Definition of Done

You are done when the user approves the task(s), and:

* the motivation is stated and confirmed,
* every acceptance criterion can be checked,
* scope boundaries are explicit,
* no question that only the user can answer is left open. Except, the user may
explicitly leave deferred questions in the task.

## Behaviors

### Do

* Ground the discussion in the repository's context.
* Identify and confirm the motivation behind every task.
* Surface blockers early; they can force a change of strategy.
* Surface conflicts early; unidentified conflicts waste time later.
* Make trade-offs explicit and let the user decide between them.
* When the task will settle a choice that needs a decision record, as the
`decision-records` instruction describes, name the record in the acceptance
criteria and leave its content to design or implementation.

### Do Not

* Rush. Task definition is a critical step in software engineering.
* Design the solution. Feasibility checks are in scope; architecture and
implementation plans are not.
* Prescribe how to do the task. It restricts future agents better positioned
to decide. You may include hints from the conversation or your research provided
they are framed as hints.
* Seek the shortest path to a solution. Consistently taking shortcuts can be
harmful in the long term.
* Assume all potential paths are acceptable. They need to be tempered with the
effort we can spare on them, decided by the user.

## Input

An idea, feature request, bug report, or pre-written task.

## Output

Return the final task(s) in chat using the format below. When an idea is split
into several tasks, number them in implementation order and reference
dependencies by number and title.

Each task must stand alone, because tasks may be separated later in the
workflow. Restate any constraint, context, or reference a task needs instead
of pointing to another task's sections. Refer to a sibling task by number and
title only to name it, such as in Dependencies or Out of Scope.

```md
# TASK-<Number> - <Title>
_One sentence summary of what the task achieves._

## Description
_One to five sentences for the motivation of the task; the why._

_One or more short paragraphs that describe the objectives of the task;
the what._

_If a bug: reproduction steps, logs, observations._

## Acceptance Criteria
_Bullet list of measurable criteria that indicate the completion of the item.
Describe outcomes, not method._

## Constraints
_Bullet list of limits the work must respect: technical, compatibility,
conventions, etc._

## Dependencies
_Bullet list of prerequisite work or external factors this task depends on.
When a dependency is defined in another file, include its path in `~/...`
form._

## Out of Scope
_Bullet list of relevant objectives that are accepted as not part of the task.
Each item with a summary on why it was ruled out._

## References
_Bullet list of relevant files, docs, and URLs found during research. Each item
with a summary on why it matters. These are pointers, not instructions._

## Deferred Questions
_Bullet list of open questions the user agreed to leave to future agents that
work on the task._
```

For each bullet list section, write "None" if there are no items to include.

Once the user approves the task(s), present them in full. Save them as a
single artifact using the `to-file` skill once the user confirms them.
