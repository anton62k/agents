# Worktree Sandbox

`worktree-sandbox` manages one Docker Sandbox per Git worktree without adding
files to the repository. It detects the Node.js and npm or pnpm versions, reads an
optional local project profile, generates runtime state under
`$HOME/.worktree/.sandbox`, and mounts that state beside the worktree.

```bash
worktree-sandbox plan /path/to/worktree
worktree-sandbox create /path/to/worktree
worktree-sandbox up /path/to/worktree
worktree-sandbox exec /path/to/worktree -- pnpm test
worktree-sandbox verify /path/to/worktree
worktree-sandbox status /path/to/worktree
worktree-sandbox restart /path/to/worktree
worktree-sandbox stop /path/to/worktree
worktree-sandbox remove /path/to/worktree
```

Local profiles live at `$HOME/.worktree/.profiles/<project>/<repo>/sandbox.toml`
and are not versioned. Generated env, Compose, logs, and lifecycle state live at
`$HOME/.worktree/.sandbox/<project>/<repo>/<task>`. For a worktree at
`$HOME/.worktree/<project>/<group>/<repo>/<task>`, `<repo>` in these paths and in
the registry includes the group: `<project>/<group>/<repo>`.

The profile can define resources, PostgreSQL and Redis, setup/migration/build/
start/verify commands, application port and readiness, and safe environment
values. Without a profile the tool derives what it can from `.nvmrc`,
`package.json`, and the lockfile. The default Node.js version is 24.

```toml
[runtime]
node = "24.11.1"        # overrides .nvmrc
pnpm = "11.5.2"         # or npm; selects the manager and overrides packageManager

[services.postgres]
enabled = true
image = "postgres:17-alpine"
locale = "C"            # initialises the cluster in UTF-8 with this locale

[application]
readinessTimeout = 180  # seconds, 60 by default
```

The PostgreSQL locale applies only when the database volume is first created.

Git stays on the host. Source edits are visible immediately inside the sandbox
through the worktree mount. If the worktree has a record under
`$HOME/.worktree/.registry`, lifecycle commands update its sandbox state
atomically.

`up` creates or resumes the sandbox, starts services, installs dependencies,
migrates, builds, launches the application, and waits for readiness. `stop`
preserves VM and database state. `restart` starts the services and application
again without installing, migrating, or building. `remove` deletes runtime state while retaining
the Git worktree.
