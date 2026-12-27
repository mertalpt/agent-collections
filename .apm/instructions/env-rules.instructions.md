---
description: "Read and follow the env-rules file that records the current environment's facts and the user's standing permissions for this project."
applyTo: "**"
---

# Environment Rules

A repository cannot know the environment it is checked out in, such as a
VM whose working tree is mounted from the host, nor what the user permits
there. The env-rules file records both, for one project in one environment.
It lives in the environment's home directory, outside the working tree,
because a mounted working tree is shared with the host, where the file would
be wrong. It is what other instructions mean by the environment's rules.

## Reading the File

At the start of every session, before acting on the first request, run this
snippet once from the project. It works in `sh`, `bash`, and `zsh`, prints
the file's path, and then prints the file or says it does not exist:

```sh
if c=$(git rev-parse --git-common-dir 2>/dev/null); then c=$(cd "$c" && pwd -P); root=$(git -C "$c" rev-parse --show-toplevel 2>/dev/null) || root=$(dirname "$c"); else root=$(pwd -P); fi
f="$HOME/.agent-artifacts/env-rules/$(basename "$root")-$(printf '%s' "$root" | cksum | cut -d ' ' -f 1).md"
printf 'env-rules file: %s\n' "$f"
if [ -f "$f" ]; then cat "$f"; else echo 'It does not exist.'; fi
```

The project root is the main worktree of the git repository, so every
subdirectory and linked worktree finds the same file, while a submodule has
its own. Outside a git repository, the root is the current directory.

When the file does not exist, tell the user once in the session that the
`env-rules` skill can create it, then continue with the defaults without
waiting for an answer.

## Following the File

* Follow every entry without being asked, such as installing a missing tool
the way the file states.
* An entry in **Permissions** is the user's standing, explicit permission.
Act on it without asking again.
* Precedence, from highest: the user's prompt, the file, repository
instructions, then the defaults of every other instruction, none exempt. A
repository written for every clone cannot know this environment; the user
stated the file for it.
* Anything the file does not cover falls back to those defaults.
* An entry in **Facts** describes the environment as it was recorded. When
you observe otherwise, such as a tool the file lists as missing being
installed, the observation wins: tell the user the file may be stale and
that rerunning the `env-rules` skill updates it.
* Do not edit the file yourself. It changes only through the `env-rules`
skill or the provisioning that wrote it.
