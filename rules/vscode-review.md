# Human code review in VS Code

The user can review code in a browser VS Code (code-server) reachable only from
their tailnet. They comment on lines with the Review Relay extension; agents read
the comments and answer in the same threads through `vscode-review`, which runs
the extension's own `review-relay` CLI against the folder's open window.

Use this when the user asks to open code for review in VS Code, or to fetch or
answer their comments there. It does not replace Crit when the user names Crit,
and it is not a reason to review code yourself.

## Offer the code

- Any local folder can be opened. Use the checkout where the work already is: an
  ordinary repository or an existing worktree. Do not create a worktree only for
  a review.
- Check that the folder holds the code the user means: report its branch and
  commit, and whether it is behind the remote default branch. Do not update,
  switch, or reset a checkout merely to show it.
- Run `vscode-review -C <folder> link` and give the user the full link. Do not
  switch their open window to another folder unless they ask.
- Say what to look at: the key files, and whether the changes are uncommitted
  (Source Control shows them) or committed (Source Control, Graph).
- Comments need the folder out of Restricted Mode. If a window shows Restricted
  Mode, ask the user to trust the folder. For their own repositories they may
  disable workspace trust (`security.workspace.trust.enabled: false`) so links
  open without the prompt; a folder without trust checks can run its own tasks
  and recommended extensions.
- Open code from other authors, such as a pull request from an outside
  contributor, only while workspace trust is enabled, and do not ask the user to
  trust that folder; otherwise do not open it with this tool.

## Fetch and answer comments

- Fetch when the user says they are done. Comments are readable only while the
  review window is open, and appear to be stored in that browser, so ask the user
  to keep the tab open until they are fetched.
- Run `vscode-review -C <folder> relay comments list --unresolved`. It prints
  JSON: `comments` with `id`, `parentId` (the thread root), `uri`, `range`,
  `body`, `author`, `source`, and `createdAt`. Group comments by `parentId` (a
  root has none) in `createdAt` order; a thread whose last comment has `source: human` is
  waiting for an answer. Lines are zero-based: editor line 12 is 11.
- Read the code around each comment before acting. Answer questions in the
  thread. Make requested changes under the usual development rules; when a
  comment is ambiguous, ask in its thread instead of guessing.
- For every waiting thread, after the change is made and checked, run
  `vscode-review -C <folder> relay comments reply <id> --uri <uri> --line <N>
  [--end-line <N>] --body "<text>" --author <agent>` with the root's `id`, and
  state what changed or why nothing did. The reply moves the whole thread to the
  given location, so pass the lines the commented code has now.
- Leave resolving and deleting threads to the user.
- Finish in the chat with a short summary: what changed, what was answered, and
  what still needs the user's decision.

## When it does not work

- "No review window is open": the folder is not open or its tab was closed.
  Give the link again. If the window shows Restricted Mode, handle it as above.
- Use the running code-server. Do not start another instance, change its
  authentication, or publish it on another address or port to work around a
  problem.
