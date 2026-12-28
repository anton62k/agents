# Default stack

Use this stack for new projects without asking. Anything not listed is a key choice for
the user. A deviation needs the user's decision and a recorded reason. Existing projects
keep their stack; moving one is a separate decision.

| Area | Default |
|---|---|
| Language | TypeScript, ES modules |
| Runtime | Node.js 24 or newer |
| Package manager | pnpm |
| Linter | Oxlint, type-aware |
| Formatter | Oxfmt |
| Tests | Vitest |
| Module boundaries | dependency-cruiser in CI |
| CI | GitHub Actions: lint, format check, type check, boundaries, tests |
| Backends and services | NestJS, Prisma on PostgreSQL |
| Libraries and command-line tools | No framework; functions, with classes only for state; no dependency injection |

Not established: frontend stack, terminal interface library, storage for small local tools.
