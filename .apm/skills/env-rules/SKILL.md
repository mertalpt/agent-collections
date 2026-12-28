---
name: env-rules
description: >-
  Record, for the current project in the current environment, the facts an
  agent would otherwise get wrong and the permissions the user grants, in a
  file every later session reads. Use when the user asks to set up or update
  the environment's rules.
disable-model-invocation: true
---

## Motivation

Facts about an environment, such as a working tree mounted from the host or
`sudo` that needs no password, have no home in a repository: they are wrong
for everyone who clones it elsewhere. How much freedom the user grants also
varies by project and environment. This skill records both in the env-rules
file, which the `env-rules` instruction has every session read and follow.

The file is read in every session, so it holds only what an agent would
otherwise get wrong. It never holds secrets.

## Workflow

### 1. Locate the file

Run this snippet from the project. It is the same snippet as in the
`env-rules` instruction; keep the two identical. It prints the file's path
and the current file, if any:

```sh
if c=$(git rev-parse --git-common-dir 2>/dev/null); then c=$(cd "$c" && pwd -P); root=$(git -C "$c" rev-parse --show-toplevel 2>/dev/null) || root=$(dirname "$c"); else root=$(pwd -P); fi
f="$HOME/.agent-artifacts/env-rules/$(basename "$root")-$(printf '%s' "$root" | cksum | cut -d ' ' -f 1).md"
printf 'env-rules file: %s\n' "$f"
if [ -f "$f" ]; then cat "$f"; else echo 'It does not exist.'; fi
```

When the file exists, this is a rerun: use its entries as the starting point,
but ask every question in step 4 again.

### 2. Probe

Run `scripts/probe.sh` with `sh` from the project, resolving the script
relative to this loaded `SKILL.md`, wherever the skill is installed:

```sh
sh <skill-directory>/scripts/probe.sh
```

It only reads: it changes nothing, and it reports credentials by presence
only, as the `secrets` instruction requires, redacting them from URLs.

Facts are what holds for the environment's whole life. Leave out what
changes within it, such as installed tools, logins, or keys loaded into an
SSH agent: agents check those when they use them. Keep only the results that
an agent would otherwise get wrong, such as:

- the project directory on a network or VM-shared filesystem, such as
  `virtiofs`, `9p`, `nfs`, or a `fuse` mount, while home is local: the
  working tree, and its `.git`, are likely shared with another machine;
- a remote that uses SSH without an SSH key, or HTTPS without a credential
  helper;
- `sudo` that works without a password.

The package managers it lists are the options for the installing question in
step 4. A missing git identity belongs in the report in step 7.

### 3. Ask about facts

Probing cannot find everything. Ask the user, following the `questions`
instruction, about what agents would otherwise get wrong, at least:

- Whether another machine uses the same working tree or `.git`, such as the
  host of a mounted directory, and what must not change there for it, such
  as remotes, hooks, or local git configuration.
- Limits of the credentials and the network, such as a token that cannot
  push workflow files, or machines that cannot be reached from here.
- Anything agents have got wrong here before.

Confirm with the user any probe result whose meaning is unclear, such as
whether a shared filesystem holds the `.git`.

### 4. Ask about permissions

Ask each question, on every run, even when the file already answers it; show
its current answer as the default. Each answer is the user's own: never infer
a permission from a capability, such as `sudo` working without a password.

1. **Installing tools.** May agents install a tool they need without
   asking? Which tools: any, or only some? How: which package manager, with
   or without `sudo`, at user level, or only in a temporary shell such as
   `nix shell`? Offer the package managers the probe found as options.
2. **`sudo`.** May agents use `sudo`, and for what?
3. **Disposable.** Is this environment local and disposable, so that its own
   secrets, such as generated test passwords, are exempt as the `secrets`
   instruction describes?
4. **Committing and pushing.** May agents commit, and push, without asking
   each time? To which branches, and is force-pushing excluded?
5. **Pull requests and comments.** May agents open pull requests, and post
   comments on issues and pull requests, without showing the draft first?
6. **Anything else.** Is there anything else agents may do here without
   asking, or must never do here?

Add questions to this list when a permission recurs across environments.

### 5. Draft and confirm

Draft the file in the format below and show it to the user. Leave out an
answer that matches the defaults of the instructions, since the defaults
already hold; record answers that differ, whether they grant or restrict.
Revise until the user approves it.

Then write it to the absolute path that step 1 printed, creating its
directory first with `mkdir -p`.

### 6. Avoid a prompt per session

Some harnesses ask before running the `env-rules` instruction's snippet or
reading outside the working tree, so every session would prompt once. Offer
to add, to the harness's user-level settings in this environment, rules that
allow both, such as `Read(~/.agent-artifacts/env-rules/**)` in
`~/.claude/settings.json` for Claude Code. User-level settings stay in the
environment, unlike project settings in the working tree. When the harness
already runs without permission prompts, the rules are redundant; a user who
declines may mean only that. Do not record the answer in the file.

### 7. Report

Give the file's path and contents, then list what would be better fixed than
recorded, such as a missing git identity, with the command that fixes each. Fixing it is not part of this skill.

## File Format

The file's location and format are a contract: anything that provisions an
environment may write the file itself instead of running this skill. The
`env-rules` instruction defines how agents rank and follow it.

**Location.** `$HOME/.agent-artifacts/env-rules/<name>-<checksum>.md`, where
`<name>` is the base name of the project root, and `<checksum>` is the first
field of `cksum` over the root's absolute path, without a trailing newline.
The root is the main worktree of the project's git repository, or, outside
git, the project directory. The snippet in step 1 computes it.

**Content.** Markdown in this shape:

```markdown
# Environment rules: <name>

Project: <absolute path of the project root>
Environment: <one line, such as "KVM guest; the project is mounted from the host">
Updated: <YYYY-MM-DD>

## Facts

- <What holds, and what agents must do or avoid because of it.> (observed: `<command>`)
- <...> (stated by the user)

## Permissions

- <What agents may or must not do, and how.> (stated by the user)
```

- Every entry ends with its source: ``(observed: `<command>`)``, naming the
  command that showed it, or `(stated by the user)`.
- Every entry in **Permissions** is stated by the user, never inferred.
- A section with no entries may be left out.
- No secrets: no tokens, passwords, keys, or their values.
