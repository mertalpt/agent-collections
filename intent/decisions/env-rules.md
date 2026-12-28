# Environment rules

Facing environment facts and per-project permissions that no repository can
know, we keep them in one file per project and environment in the
environment's home directory, read by an instruction and ranked above
repository instructions, rather than in the working tree or in harness
permission settings, to have every session follow them in any harness,
accepting a shell command at the start of every session and, in some
harnesses, a permission prompt for it.

## Governs

- `.apm/instructions/env-rules.instructions.md`
- `.apm/skills/env-rules/**`
- `.apm/instructions/working-agreement.instructions.md`
- `.apm/instructions/secrets.instructions.md`

## Context

- A working tree mounted into a VM or container is shared with the host. A
  file inside it describes the wrong environment on the other side, and
  configuration written into its `.git`, such as a hook or a remote, breaks
  git there.
- Instructions reach only the targets APM deploys instructions to. The
  `agent-skills` target deploys skills but not instructions, so the skill
  would write a file that nothing reads there.
- Some harnesses ask before running a command or reading a file outside the
  working tree. Claude Code does in its default permission mode.
- The snippets run in environments the skill has not seen, where tools such
  as `python3` may be missing.

## Decision

- **Location:** `$HOME/.agent-artifacts/env-rules/<name>-<checksum>.md`.
  `<name>` is the base name of the project root; `<checksum>` is the first
  field of POSIX `cksum` over the root's absolute path. The root is the main
  worktree of the git repository, so subdirectories and linked worktrees
  share the file and a submodule has its own; outside git it is the current
  directory.
- **Reading:** the `env-rules` instruction has every session run a POSIX
  shell snippet that prints the file. The `env-rules` skill has an
  identical copy; `scripts/tests/test_env_rules.py` checks that they match
  and resolve the same file.
- **Precedence**, from highest: the user's prompt, the file, repository
  instructions, then the defaults of every other instruction, none exempt.
  A permission in the file is standing, explicit permission. Anything the
  file does not cover falls back to the defaults.
- **Content:** facts that hold for the environment's whole life, and
  permissions the user states. What changes within it, such as installed
  tools or logins, agents check when they use it.
- **Contract:** the location, the format in the skill's "File Format"
  section, and the precedence let a provisioned environment write the file
  without the skill.

## Consequences

- An environment that shares its home directory and project path with
  another, such as a container that mounts the host's home at the same path,
  shares the file. This is unsupported.
- Projects outside git resolve a different file from each subdirectory.
- Changing the location or the snippet orphans every existing file.

## Alternatives

- **A file in the working tree, such as `AGENTS.md` or
  `.claude/settings.local.json`:** shared with the host through a mounted
  tree, and wrong for every other clone.
- **Harness permission settings enforcing the permissions:** specific to one
  harness; project settings live in the working tree, and user settings
  apply to every project.
- **`~/.agent-artifacts/<directory name>/`, as the `to-file` skill uses:**
  two projects with the same directory name share it.
- **The path with `/` replaced by `-`:** `/a/b-c` and `/a/b/c` collide and
  one project silently follows the other's permissions.
- **The path percent-encoded, or mirrored as directories:** hard to read or
  past the file name limit, and one directory per path segment.
- **Recording the installed tools, logins, or loaded SSH keys:** they
  change within the environment's life, so the file goes stale, and agents
  check a tool before relying on it anyway. The file records whether and how
  agents may install a tool instead.
- **`git rev-parse --show-toplevel` as the root:** each linked worktree,
  where agents often work, misses the file.
- **The file below repository instructions:** a repository is written for
  every clone and cannot know this environment; the user stated the file for
  it.

## Revisit when

- APM can deploy an instruction to a target that receives only skills, such
  as `agent-skills`.
- A harness offers per-project settings that live outside the working tree.
- Environments that share the home directory and project path need
  different rules.
