# Testing

- Use TDD by default for new behavior and fixes: write a readable test, observe
  the expected failure for the right reason, implement the minimum, then refactor
  while tests are green.
- A test that is already red should use readable fixtures or a DSL. One scenario
  describes one behavior; multiple assertions are fine for one outcome.
- Keep a scenario at one level: conditions, action, and expected outcome. SQL,
  transport, processes, and synchronization belong in support code.
- Reuse the existing fixture or DSL first; extend it with a small vocabulary as
  needed. Avoid branching inside a test to select different scenarios.
- Test the behavior of our system. Do not test trivial framework delegation,
  generated code, or a library implementation merely for coverage.
  For a configured third-party tool, one or two smoke checks that our configuration
  takes effect are enough.
- A behavior-preserving refactor relies on existing green tests. Do not break code
  artificially to claim TDD. Explain an exception in the report.
- Use real dependencies for transactional and recovery invariants; inject failures
  narrowly. Synchronize races with barriers, not delays presented as proof.
- Run the project's defined gate after the final change. Report commands, red/green
  evidence, and limitations. Do not present another person's run as your own.
- When extending an existing chain DSL, preserve its sequential interface.
  Simplifying mocks and support code must not replace the agreed scenario language.

## Self-contained test launch

- Keep everything needed to launch a project's tests in its repository: launcher,
  fixtures, service configuration, and runtime versions. Ready-made tools arrive
  through the repository as a dependency, container image, or vendored configuration.
- The launch must work on any machine from a clean clone. Do not rely on
  `$HOME/.agents`, local profiles, or other state of one machine.

## Test placement

Unless the project explicitly decides otherwise:

- Keep unit tests next to the code they test.
- Keep behavior tests in `test/` and let them use only the public entry points, so
  that internals can change without changing these tests.
