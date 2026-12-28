# Maintaining the shared agent configuration

This repository may be the live checkout at `$HOME/.agents`. Treat its default
branch as deployed configuration.

## Development workflow

- Never edit a live default-branch checkout directly. Create a task branch in a
  separate Git worktree, validate it, and deliver it through a pull request.
- Base every task worktree on the freshly fetched remote default branch. Keep the
  live checkout stable until the pull request is merged.
- Ask the user before opening a pull request. Explain what it changes and why the
  change belongs in this repository; open it only after explicit approval.
- Never merge a pull request unless the user explicitly asks to merge that pull
  request.
- After merge, update the live checkout only by fast-forwarding its default branch,
  then run `bin/agents install` and `bin/agents doctor`.
- Keep all repository content, user-facing output, comments, commit messages, and
  pull request text in English.

## Installation safety

- Never delete, replace, reset, or initialize an existing `$HOME/.agents` directory
  merely to install this repository.
- Use `bin/agents plan-adopt PATH` to inspect an existing installation. Prepare a
  concrete migration and backup before any cutover.
- The installer may create a missing managed symlink or accept an already-correct
  one. It must stop before making changes when a target is a regular file, directory,
  or different symlink. Do not add a force-overwrite option.
- Preserve provider authentication, sessions, trust state, caches, and unrelated
  configuration. Manage only paths declared in `install/links.toml` and documented
  MCP entries.
- Do not run installation through `sudo`. Install for the current account under its
  actual home directory.

## Repository boundaries

- Keep portable behavior, rules, guidelines, skills, and tools in Git. Keep
  credentials, prompts, sessions, indexes, registries, sandbox profiles, backups,
  and machine state outside the repository.
- Do not add content tied to one project: profiles, launchers, fixtures, scripts,
  rules, or examples. Keep it in the project repository or in local state such as
  `$HOME/.worktree/.profiles`. `bin/agents check` rejects a `projects/` directory.
- Do not name private projects, their repositories, or their commits in files, commit
  messages, or pull request text. This repository is public.
- Put unaccepted generalizations under `guidelines/proposals/`, never as uncommitted
  files in the live checkout. Promote them only after user acceptance and keep
  project-specific decisions in the project repo.
- Keep `behavior.md` small and route to detailed files only when their topic applies.
- Use `$HOME` in prose and code for user-specific paths. Do not commit a concrete
  home directory.

## Validation

- Run `bin/agents check` before commit.
- Run `python3 -m unittest discover -s tests -v` after changing any tool.
- Run `tests/integration_sandbox.sh` in CI or a disposable container after changing the
  installer. The `check` workflow runs all three on every pull request.
- Inspect the final diff for secrets, generated state, broken links, and accidental
  non-English content.
