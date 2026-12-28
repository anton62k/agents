# Figma-first design

Apply this workflow to UI/UX design in Figma through MCP together with a frontend
repository, for a new file and for putting an existing one in order. Design the
interface in Figma before writing code: agree on the file structure with the user,
discuss each task on a Review page, move only accepted states to Product, and plan and
implement only from Product.

New screens, new states, and changes to behavior or layout go through Figma. Small
fixes, such as a typo, a shifted margin, or a defect against the accepted design, are
made directly in code. Terminal interfaces are not covered.

Start with links to the Figma file and the frontend repository, or establish that they
do not exist yet. Section names, captions, notes, and product text are written in the
product's language; names such as `Orders: Empty` below are examples.

## Purpose

Organize UI/UX design in Figma so that the design is easy to explore, discuss, develop,
and carry into code. This requires editable mockups, a clear component library,
meaningful tokens, a tidy file structure, and a description of that structure in the
frontend repository.

Choose the palette, fonts, platform, and set of screens and components for the specific
product. Do not automatically carry over other projects' decisions, names, node IDs,
colors, or user scenarios.

The user determines the scope of actions and permissions. Agreement on the structure
does not mean permission to change application code, publish a library, or move on to
implementation.

## 1. Project context and initialization

### 1.1. Gather context

Before any work in Figma, obtain:

- a link to the Figma file or files, and whether the account has edit access;
- the frontend repository: path or URL, stack, UI library, and where the theme, CSS
  variables, and components live;
- the document on the Figma structure in the repository (usually
  `docs/design/figma.md`), if it already exists;
- the platform and required screen sizes: web, mobile app, Telegram Mini App, and so on;
- user roles and the product's main modules;
- product requirements and UX documents, if they exist;
- the current task: which scenario is being designed and what stage the work is at.

First find everything that can be learned from the repository and the file itself. Ask
the user only for what is missing and essential, in a single list.

### 1.2. Determine the starting state

- **The repository has a document.** It sets the conventions. Read it, compare it with
  the file in one economical audit (section 2), and work by it. Show discrepancies to
  the user; do not silently fix either the document or the file.
- **There is a Figma file but no document.** Audit the file: pages, Sections, naming,
  collections and modes, styles, components and their properties, quality metrics
  (section 10). Keep good compatible conventions; propose changes with an explanation
  and a migration plan.
- **There is neither a file nor a document.** Propose the standard structure from these
  instructions, adapted to the product.

### 1.3. Agree on the structure with the user

Before making changes in Figma or the repository, send the user a proposal in brief
points and wait for confirmation:

```text
Starting state: document found / file without a document / from scratch
Pages: list and order
Product pages: division by roles or modules, first scenarios (Sections)
Screens: sizes; which screens are drawn in all sizes, which only in the primary one
Naming: Sections, screens, layers, components, variables
Variables: collections, modes, connection to code
Components: set for the first scenario and property model
Changes to an existing file: what is moved, renamed, deleted, kept
Discussion: the Review page for the task and the states put up for discussion
Document in the repository: path and contents
Questions: only what blocks the start
```

After confirmation, create or update the document in the repository, then work in Figma.
Take the user's corrections into account and do not ask again about what is decided.

## 2. Economical use of Figma MCP

The number of Figma MCP calls is limited by the plan and the type of seat in the team;
failed calls also use up the limit. Each call should yield as much needed information as
possible.

- **Access.** MCP works only with files the account can edit. On an access error, check
  the account and its seats once, then ask the user to grant edit access or copy the
  file to their drafts. Do not repeat calls to an inaccessible file.
- **Local first.** Before making calls, read the document in the repository and the
  saved results of past audits. Do not reread the file if the needed information is
  already available.
- **Plan before calls.** Determine which data is needed and collect it in the minimum
  number of calls.
- **Session.** If the tools require a session, create it once per task and reuse it.
- **Reading.**
  - The list of pages is one call.
  - Structure is one `use_figma` script per page that returns a compact JSON summary:
    top level, Sections, counts and shares, frequent components. Do not dump the full
    tree.
  - Go through pages in parallel: several calls in one message.
  - Collect variables, styles, and metrics in one script.
  - Limit output size by slicing lists, so that the response is not truncated and the
    call does not have to be repeated.
  - Do not call `get_metadata` for a whole large page.
  - Take a screenshot inside the same script with `node.screenshot()`, and only where a
    visual check is needed.
  - Use `get_design_context` to implement a specific node, not to survey the file.
  - Read file comments with the MCP comment tool if the connected server has one, and
    through the REST API otherwise (section 8).
- **Writing.**
  - Think the whole change through before the first call.
  - Combine related operations into scripts that are safe to repeat: a whole variable
    collection, a component with all its variants, a Section with its screens.
  - Each script returns the IDs and counts of what it created and changed; this is the
    structural check, with no separate read.
  - Take one screenshot after assembly and one after a visual fix. Do not recheck what
    has not changed.
- **Errors.** Read the message and remove the cause. Do not blindly repeat the same call
  or split the operation up around the same error.
- **Saving.** Save the audit summary and the IDs of key nodes outside the chat: in the
  repository document or in the task notes.
- **Reporting.** At the end, state roughly how many calls were spent and on what.

Before using Figma tools, load the agent's available skills or instructions for them, if
the agent supports these: `figma-use` for working with a file, `figma-generate-design`
for screens, `figma-generate-library` for foundations and components, and
`figma-design-to-code` for carrying the design into code.

## 3. File structure

### 3.1. Pages

| Page | Purpose |
|---|---|
| `00 · Start` | Purpose of the file, navigation, status of work areas, link to the document in the repository |
| `--------` | Group separator |
| `Product · <Area>` | Selected screens and scenarios; one page per area; what counts as an area (role, module, section) is decided in each project |
| `Review · <Task>` | Discussion of a task: states with text notes and the difference from Product; after the move to Product it goes to `Archive · Review` |
| `Archive · Review` | Completed discussions: each former Review page is a Section with its original name; not updated, deleted by the user's decision; as it grows, it is split the same way as Product |
| `--------` | |
| `Foundations` | Palette and themes, typography, scales, effects |
| `Components` | All master components |
| `Assets` | Illustrations, images, logos, if there are any |
| `--------` | |
| `Explorations` | Comparison of options and explorations |
| `Prototypes` | Interactive paths |
| `Archive` | Outdated solutions kept deliberately |

- Dividing product pages by role suits a product with several user roles. For a product
  with one role, divide by module or use a single `Product` page.
- A project starts with a coarse division and splits pages as it grows: `Product` →
  `Product · <Module>` → `Product · <Module> · <Section>`. Split a page when it has more
  than 15–20 Sections or when different people work on its parts. When splitting,
  Sections move with their existing names, and the `Start` navigation and the repository
  document are updated in the same step; the current scheme is recorded in the document.
- Non-interface materials (email templates, illustrations for user documentation) get
  their own pages only if such materials exist.
- Do not create empty pages: part of the list is enough for a small project.
- `Archive` holds solutions that need to be kept, with a date and a reason. Junk is
  deleted within the agreed request; there is no separate "trash".
- Explorations are separate from the selected design. If the task is exploratory only,
  do not present the result as approved Product screens.
- A task is discussed on a `Review` page; only what is accepted goes to Product
  (section 8).

### 3.2. Product page

- One scenario or state is one Section. Screens lie inside it, not under a header strip,
  so that the Section can be moved and linked together with its screens.
- Inside a Section, screens go in a row by size, for example `Laptop | Tablet | Mobile`,
  with constant spacing. The platform determines the set of sizes; one size is enough
  for a mobile product.
- Key screens are drawn in all sizes. States, modals, dropdowns, and notifications are
  drawn in the primary size; other sizes are added only if the layout changes.
- Sections go from top to bottom in the order of the user's path.
- On Product pages, `Annotation/Spec` lies at the top of each Section, above its
  screens, and one `Annotation/Caption` lies above each screen (section 8). The reader
  learns what the screen is before looking at it. Without them, the meaning of a state
  is lost along with the Review page.
- A Section name is `Section: Subsection: State` in the product's language:
  `Orders: Empty`, `Orders: Filter with no results`, `Order: Details`.
- A screen name is `<Scenario> / <Size>`, for example `Orders: Empty / Mobile`, so that
  the layer list and links do not contain hundreds of identical `Mobile` entries.
- A modal is a separate state screen with a scrim that uses a color variable.

### 3.3. Large screen

A screen with many parts, such as a data table with a header, filters, columns, and
cells, does not fit into one Section. Present it as a tree on its Review and Product
pages:

- **From large to small.** First the whole page in its main states, then its parts, then
  the parts of those parts. Each part has its own Section.
- **States inside the parent's states.** Show a part inside the page first, including the
  page states that affect it, such as a collapsed menu or read-only mode. Its own states
  go below.
- **Map.** The page starts with a map made of pictures, not a table of words. Each card is
  a reduced screen and a link to its Section.
- **Numbers.** Sections are numbered, and their numbers and order match the map:
  the card `4. Filters` leads to the Section `4. Filters`. When a Section is added or
  moved, update both places.
- **Way back.** Each Section has a link back to the map at the top, next to its
  description.
- **Screen sizes.** Whole pages of different widths stand side by side in the page's
  Section. A narrow window or phone view of one part stands next to that part.
- **Separated states.** The Section background is grey, and each state lies on its own
  white card.

### 3.4. Screen layers

```text
Orders: List / Mobile
├── Header        component instance
├── Content
│   ├── Filters
│   └── List
└── Overlay       if needed
```

- Related elements use Auto Layout with suitable fixed/hug/fill. Use absolute
  positioning only where it belongs: an overlay, a badge on top of an avatar, the
  arrangement of screens on the canvas.
- All containers are named by meaning. Names such as `Frame 1066`, `Group 5`, and
  `Rectangle 12` are not allowed at container level; vectors inside icons need not be
  renamed.
- The interface is built from editable text, vectors, and component instances. An
  interface screenshot is acceptable as a temporary reference but not as a final screen.
  Raster photos and illustrations are acceptable content assets.

### 3.5. Foundations

- A palette for each theme.
- Typography for each screen size and a font specimen with the characters the product
  actually uses: alphabets, currencies, `№`, quotation marks.
- Scales for spacing, sizes, and corner radii.
- Effect styles for focus and shadows, if needed.

Foundations show variables and styles; they do not duplicate their values by hand.

### 3.6. Components

- All master components live only on the `Components` page. Product pages contain only
  instances; there are no duplicate sets (for example, two different `Header` sets).
- Components are grouped into Sections: `Actions`, `Inputs`, `Navigation`, `Feedback`,
  `Data display`, domain-specific ones, and `Annotations` for the service components
  used in discussion.
- Every component and variant set has a description: purpose, when to use it, and
  significant limitations.

## 4. Naming

- Technical names of variables, styles, components, and their properties are in English.
  Sections, captions, explanations, and product text are in the product's language.
- Use `/` for hierarchy, with a single case and style within one system.
- Primitives: `gray/100`, `blue/600`, `space/16`, `radius/8`.
- Semantics: `color/background/surface`, `color/text/secondary`, `color/border/default`,
  `color/action/primary/background/pressed`, `color/feedback/error/text`,
  `color/focus/ring`.
- Text styles: `Text/Body/Medium`, `Text/Label/Small`, `Text/Heading/Large`, if the
  product needs such a scale.
- Components: general ones are `Button`, `TextField`, `Dialog`; domain-specific ones are
  `<Area>/<Component>`, for example `Orders/StatusFlow`.
- A name explains the purpose: not `green-button`, `new-gray`, `color-12`, `primary-2`.
  A semantic token does not contain the current color value in its name.
- Check for typos and mixed alphabets, for example a Latin `C` in a Russian word.

These are examples of form, not a mandatory list. Do not mix conventions in one library
without a reason; keep a good existing convention.

## 5. Variables and styles

### 5.1. Levels

1. **Primitives** — the palette and scales.
2. **Semantics** — the purpose in the interface: background, text, border, action, focus,
   feedback. Components and screens are bound to semantics, not directly to primitives.
3. **Component tokens** — only if the general roles are not enough. Do not create a full
   copy of the semantics for each component.

### 5.2. Collections and modes

| Collection | Modes | Contents |
|---|---|---|
| `Primitives` | one | Palette, base scales |
| `Color` | `Light`, `Dark`, if there are several themes | Semantic colors, aliases to primitives |
| `Typography` | screen sizes, if the scale changes | Families, sizes, line heights, weights, letter spacing |
| `Metrics` | screen sizes, if the values change | Spacing, corner radii, container widths, screen margins |
| `Mock data` | one | Optional: repeated test values — IDs, amounts, names |

- For one purpose in different themes, use one token with different values in modes, not
  separate `light/...` and `dark/...` trees.
- Modes serve screen sizes as well as themes: the frame of each screen explicitly sets
  the mode of the `Typography` and `Metrics` collections for its size, and text and
  spacing adjust by themselves.
- Do not multiply themes, sizes, and states into one huge matrix. The real task
  determines the number of modes.
- Collections are not created for individual screens.

### 5.3. Binding

- Text styles are bound to `Typography` variables; all text in mockups uses styles.
  Nearly identical styles are not created for individual labels.
- Colors, spacing, gaps, and corner radii in components and screens are bound to
  variables. The spacing and radius scale is small and consistent; random numbers from a
  mockup do not become tokens. Exceptions, such as icon geometry, are deliberate.
- Every variable has scopes set: fills, text, borders, gap, padding, radius.
  `ALL_SCOPES` is not left as the default.
- Ambiguous roles get a description.
- If there is code, set code syntax or another mapping to CSS variables and the theme. Do
  not claim that the mapping is set up until it has been verified.
- Focus and shadows are set with reusable effect styles, not by hand on each element.

**Expected capability:** changing the accent or theme and switching the screen size
through variables changes components and screens consistently, without manual edits to
instances. Check this on live examples.

## 6. Components and properties

Property model:

- `Tone` — role: `Primary`, `Neutral`, `Destructive`;
- `Emphasis` — visual weight: `Solid`, `Soft`, `Outline`, `Ghost`;
- `Size` — real values (`52`, `44`, `40`, `36`) or the scale used in code;
- `State` — `Default`, `Hover`, `Focus`, `Pressed`, `Disabled`, `Loading` where
  applicable to the platform; not every mobile element needs hover;
- data states — separate properties: `Filled=true|false` for fields, `Current`,
  `Selected`;
- optional parts — flags: `Show Label`, `Show Hint`, `Show Left Icon`;
- texts — text properties: `Label`, `Hint`, `Placeholder`, `Value`;
- swappable icons — instance swap, not a variant for each icon;
- responsive parts (header, navigation) — a `Device` variant or an Auto Layout layout.

Rules:

- Role and visual weight are different properties; do not merge them into a single
  `Type=Primary Outline`.
- Create only combinations that are used or clearly needed, not every possible one in
  advance.
- Whatever repeats, such as a menu, header, row, or cell, is one component with one
  original, and screens contain only its instances, so that a change to the original
  shows everywhere. A decorative rectangle does not become a library object.
- Reuse does not require detaching instances. If a component breaks when its width or
  text changes, fix its structure and properties.
- After cloning and changing properties, check that text, visibility, and variable
  bindings are intact.
- Icons come from one library and are inserted as instances.
- The product's domain processes can be made into components with variants in the
  product's language, for example order status steps.

## 7. Explorations and comparisons

- Each option or scenario is in a separate Section, whose name serves as the group
  heading. Inside are state screens in logical order with lower-level captions.
- Captions, explanations, and screens do not overlap; spacing is even and the order is
  stable.
- Options are compared with the same content and scale when the difference is in styling
  or composition. Do not mask a difference with shorter text or a different state.
- Color explorations are kept separate from composition options, so that rejecting one UX
  option does not lose the palette exploration.
- Outdated options are archived or deleted only within the agreed request; do not delete
  materials based on a vague name match. Variants rejected on a Review page follow
  section 8.

## 8. Discussion and the move to Product

A new task or a change to existing screens is first discussed on a `Review · <Task>`
page; only what is accepted goes to `Product · …`. The conversation happens in one place,
and the result that code is written from lies in another.

- **Discussion Section.** Each state is a Section with screens, as on a product page, and
  a block of notes under the screens, an instance of `Annotation/Note`:
  - **Idea** — why this state exists and which user task it solves;
  - **Behavior** — rules and transitions with links to requirement numbers from the
    documentation repository; the note refers to requirements, it does not replace them;
  - **Changes** — what is added, changed, or removed relative to the current screen in
    Product; for a new screen, "new";
  - **Open questions**, if there are any;
  - **User notes** — an empty editable field for remarks, if Figma comments are not
    available to the agent.
- **Change marks.** When an existing screen is edited, changed elements are marked with
  instances of `Annotation/Change` with the variant `Added`, `Changed`, or `Removed`.
  What was removed is shown muted next to the screen or listed in the note, so that the
  difference from the old version is visible without comparing files.
- **Section status** — `In discussion`, `Accepted`, or `In product`. The agent changes
  the status by the user's decision, not by its own conclusion.
- **Rejected variants.** Once the user has chosen, remove the rejected variants from the
  Review page so that it shows only the current solution. Save a named version of the
  file first, so that they can be recovered.
- **Comments.** The user leaves remarks as Figma comments directly on screens and notes.
  The agent reads them with the Figma MCP comment tool, such as `get_comments`. If the
  connected server has no such tool, it uses the REST API:
  `GET https://api.figma.com/v1/files/<fileKey>/comments` with the `X-Figma-Token` header.
  Thread replies and ✅ reactions go through the REST API unless MCP offers them.
  - The token is the user's personal Figma token with the `File comments: Read` and
    `File comments: Write` permissions, in the file `$HOME/.config/figma/token` with mode
    `600`. The user creates the file themselves in their own terminal, not through the
    agent chat. The agent reads the token into a variable and never prints it anywhere.
  - In the REST API, a comment has `client_meta.node_id` and a `node_offset`. In one
    `use_figma` script, the agent finds the Section and the element under the point and
    groups comments by Section; replies to a comment are linked through `parent_id`.
  - The agent replies with a summary in the chat and in the thread of each comment: what
    was changed, what was rejected and why, and what remains a question. A thread reply is
    `POST /v1/files/<fileKey>/comments` with `message` and the `comment_id` of the root
    comment; it is published in the name of the token owner. The agent carries decisions
    into notes and requirements and does not ask again about what is decided.
  - The agent marks a processed comment with a ✅ reaction:
    `POST /v1/files/<fileKey>/comments/<id>/reactions` with
    `emoji: ":white_check_mark:"`. On the next read, it responds only to root comments
    without ✅ and to new thread replies that came after its own.
  - The user closes (resolves) a thread in Figma. The agent closes one only at the user's
    request and through MCP, because the REST API cannot do it. A comment can be deleted
    (`DELETE …/comments/<id>`), but only by its author, that is, the token owner; the
    agent deletes only at the user's request, because deletion erases the discussion
    history.
- **User notes.** If comments are not available to the agent, remarks are written in the
  "User notes" field. The agent reads them in one script per page and responds the same
  way as to comments.
- **The move to Product is a mandatory step before the implementation plan.** When the
  discussion is finished and the user has accepted the states, the agent itself moves
  them to Product, before the implementation plan and before code. If the user goes on to
  the plan and the move has not been done, the agent first proposes the move. The plan
  and code are built only from Product.
  - Screens are copied into Sections of the Product page for their area (the division
    scheme is in the project document) in the order of the menu and the user's path:
    Section and screen names stay the same, and a page appears together with the first
    screens of its area.
  - Accepted changes to shared components are made in the master components, for example
    new menu items in `Sidebar`. On Product screens, detached copies are replaced with
    component instances, and the state is set through instance properties and overrides.
  - Product screens contain no `Annotation/Note`, `Annotation/Change`, or discussion
    text. Open tooltips, dropdowns, and dialogs stay: they are interface states.
  - **The state description stays.** The behavior from the note is condensed into an
    `Annotation/Spec` instance at the top of the Section, above its screens:
    - **When** — the display condition: what happened and what state the user is in;
    - **What the user sees and can do** — 2–4 lines of behavior;
    - **Source** — where the decision comes from: a requirement, an issue, or a Section in
      `Archive · Review` if there are no separate requirements.

    Spec links to the source and does not retell it. The idea, changes, and open questions
    stay in Review.
  - Above each screen is one `Annotation/Caption`: one line on how this step differs from
    the neighboring one. A person and an agent understand why the screen is drawn without
    the Review page. Do not repeat it under the screen.
  - Links inside the copy, such as map cards and links back to the map, are redirected to
    the Sections of the copy. Otherwise they lead to the archived discussion.
  - In Review, the Section gets the status `In product`, and the "Changes" field gets the
    date of the move. After all Sections have been moved, the Review page moves to
    `Archive · Review` as a Section with its former name; the archive is deleted only by
    the user's decision.
  - The Start page and the repository document are updated in the same cycle: new Product
    pages, Review state, components.
- **Service components.** `Annotation/*` live in the `Annotations` Section on the
  `Components` page and are not carried into code. `Annotation/Note` and
  `Annotation/Change` are used only in Review; `Annotation/Spec` and `Annotation/Caption`
  only in Product.

## 9. Scenarios and states

- Design the user's path and transitions, not only static screens.
- Show the applicable states: loading, empty, filter with no results, nothing selected,
  input, submission, waiting, result, a domain error, and a technical error with recovery.
- For a mobile product, account for the keyboard, safe areas, short screens, long texts,
  and scrolling; show key states with and without the keyboard. For other platforms, work
  through their constraints and input methods.
- Every list, menu, window, and name is drawn with many items and with long names, not
  only with a short, neat example. Show what happens: scrolling, truncation, wrapping, or
  search.
- Dragging and other transitions are shown step by step: all stages stand side by side
  within one state.
- Check that the primary action stays reachable when the height and amount of content
  change. The composition reflects the priorities of actions; it does not fill empty
  space with random information.
- Explanations of design decisions stay outside the interface. Only what helps the user
  remains in the product.
- In a prototype, link specific states and check the direction of transitions. State the
  limits of the demonstration: what is interactive, what is simulated, what is not
  implemented. Arrows between frames are not a test of a working application.

## 10. Quality check

**Visually** after assembly: clipped text, overlaps, wrong widths, random fonts, empty
assets, wrong variants, unreadable captions. Check normal and long content, the minimum
width, and a short screen.

**Structurally** — metrics, one script per page:

- share of frames on Auto Layout;
- share of text layers with a style;
- share of colors, spacing, gaps, and corner radii bound to variables;
- number of containers with default names;
- variables with `ALL_SCOPES` and ambiguous variables without a description;
- master components outside `Components` and duplicate sets;
- components without a description;
- screens without an explicit size mode;
- `Annotation/Note` and `Annotation/Change` instances on Product pages; Product Sections
  without `Annotation/Spec` and screens without `Annotation/Caption`; Sections without a
  status on Review pages;
- on a large screen, map cards whose number, order, or link does not match a Section, and
  links on Product pages that lead to Review or its archive;
- typos and mixed alphabets in names.

Target for finished screens: all text on styles, almost all colors and spacing on
variables, Auto Layout almost everywhere, no containers with default names. Show the
numbers, not only the conclusion.

**By meaning:**

- primitives, semantics, modes, and aliases are linked consistently;
- component properties work without detaching instances and without breaking the layout;
- when the theme or accent changes, text, surfaces, borders, focus, errors, and disabled
  states are readable; interactive elements have suitable contrast and touch targets;
- screens are editable; a raster image of the interface does not replace the layer tree.

If only the structure or only a screenshot was checked, state that limit. Do not report
that clicks, the keyboard, or a real API were checked if they were not. Check the agreed
scope, not the whole library endlessly.

## 11. Document in the frontend repository

The Figma structure is described in the frontend repository, usually in
`docs/design/figma.md`. If the project's rules assign UX documents to a separate
repository, the document goes there and the frontend links to it.

- The document is the source of conventions. It is edited through a PR in the same cycle
  as the change to the file's organization.
- Before working in Figma, the agent reads the document and does not explore the file
  again without need.
- A discrepancy between the document and the file is noted and discussed, not silently
  fixed.
- The frontend README has one line with a link to the document.
- A link does not make the file open: access is governed by Figma permissions. Public
  access by link is not enabled.

Template:

```markdown
# Figma

- File: <link>, fileKey `<key>`
- Pages: Start <link>, Foundations <link>, Components <link>, Product · … <link>
- Platform and screen sizes: …
- Last checked against the file: <date>

## Pages
| Page | Purpose |
|---|---|

## Product pages
Division by roles or modules, rules for Sections and screen names, which screens are drawn in all sizes, `Annotation/Spec` and `Annotation/Caption`.

## Discussion
Review pages, the note block, comments and how the agent reads them, change marks, Section statuses, the procedure for moving to Product, and the Review archive.

## Naming
Rules and examples.

## Variables and styles
| Collection | Modes | Purpose | In code |
|---|---|---|---|

Text styles, effects.

## Components
| Figma | Code | Note |
|---|---|---|

## Discrepancies and open questions
```

## 12. Stages and result

Work in stages: **context → brief points for agreement → document in the repository →
foundations → needed components → key scenario and states in Review → user comments and
edits → `Accepted` → move to Product → check → preparation for code**. The implementation
plan and code start only after the move to Product (section 8). Each stage gives a
concrete, reviewable result; do not expand a narrow task into a full library.

In the result, provide:

- navigation: where the foundations, components, explorations, discussion, selected
  scenario, and prototype are;
- what is under discussion, what is accepted, and what has been moved to Product;
- what was built and what was checked, and how;
- open decisions and discrepancies with the document;
- what was changed in the repository document;
- roughly how many MCP calls were spent.

For implementation, take screens from Product, not from Review. Specify the selected
screens, components, tokens, responsive behavior, and states, and map them to what the
code can do. Move an exploratory option to Product or to code only by the user's current
choice.
