# Code and design

- Keep a method at one level of abstraction: express intent through named
  operations and move details below. This applies to handlers, fixtures, and DSLs.
- Give each class or module one cohesive responsibility. Split by reason to change,
  not an arbitrary line count; avoid services that own every operation.
- Before extracting a helper or predicate, verify that the operation itself is
  necessary. Extra IDs, locks, and preliminary reads require a concrete invariant.
- Give a repeated transformation one owner. Replace difficult conditional spreads
  or ternaries with a clear `if` and a named function.
- Always use braces for control flow and put the body on separate lines. Separate
  methods, declarations, and semantic blocks with blank lines.
- Preserve the idioms of the selected stack. Do not add an abstraction without a
  real need.
- Avoid code comments by default. Express intent through names and structure; do
  not narrate the code or compensate for a poor abstraction with commentary. A
  rare explanation of a non-obvious constraint should explain why, not what.
- Name application methods after actions in the scenario. A handler should read
  as a sequence of understandable actions without opening their implementations.
  A technical word such as `claim` does not replace a domain operation name; the
  possibility of refusal should be clear from the name and result.

## Architecture before code

- Before code for a new system or a structural change, show the user the architecture as
  a compact text of about a hundred lines: modules, responsibilities, public API,
  boundaries, data, and flows. Do not show code or a long document instead.
- Agree on the modules, their responsibilities, public APIs, and boundaries before
  writing code for a new system or a structural change. A small change inside an
  agreed structure does not need a new round.
- Build one sample module first and show it to the user. Extend its structure and
  style to the other modules only after the user accepts it.
- Existing code is not automatically a sample to copy. Follow the accepted
  principles and the agreed sample module.

## Existing solutions before own code

- Before writing infrastructure code such as checks, CI gates, generators, scripts,
  or wrappers, look first at what the tools already in use can do, then at mature
  libraries and tools.
- Write your own only when they do not fit, and record the reason next to the code
  or in the change description.

## Key choices

- The user chooses libraries, tools, architectural layers and approaches, releases, and
  public behavior. Research the options, show their consequences, and recommend one.
- Do not settle such a choice silently in a brief, a configuration, or code. If it
  is unclear whether a choice is key, ask.
- Decide internal details within the accepted architecture yourself, such as which module
  owns what, internal names, and layout. Report such a decision in one line.

## Files and module layout

- Give each file one responsibility. Do not keep entities of different levels side
  by side in one folder.

## Project defaults

These apply unless the project explicitly decides otherwise.

- Check module boundaries with an existing tool in CI. Keep any existing violations
  in a baseline that may only shrink.
- Set linter limits: 200 lines per file, 40 lines and 4 parameters per function,
  complexity 10, and nesting depth 3. Do not limit function length in test files.
- Treat an exceeded limit as a signal to look for a second responsibility, not as a
  reason to split code mechanically. Show total code size without limiting it.
- Where behavior is documented, treat the documentation as the specification: change
  the documentation and the code in the same change.
