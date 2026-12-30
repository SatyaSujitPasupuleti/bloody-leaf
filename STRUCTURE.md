# Where to change Leaf

Paths start in the directory containing `build.sh`. Begin with [contributor setup](CONTRIBUTING.md) and [the Blood boundary](Blood.md). The source and the built app both contain an HTML file. Edit `Source/index.html` and rebuild to update the app.

## Source and runtime

For a task-oriented walkthrough, see [the desktop source](Source/README.md), [Core](Source/Core/README.md) and [Pages](Source/Pages/README.md).

| Path | What lives here | When to look here |
|---|---|---|
| [Source/workspace.blood](Source/workspace.blood) | Workspace members for the desktop, Core, Pages and ZIP packages | Adding or renaming a package |
| [Source/Core/package.blood](Source/Core/package.blood) | Capability-free `leafcore` package | Reviewing core dependencies |
| [Source/Core/policy.blood](Source/Core/policy.blood) | Portable reader calculations, shelf filters, gesture and memory rules | Changing a decision independently of macOS |
| [Source/Core/policy_tests.blood](Source/Core/policy_tests.blood) | Core unit and boundary tests | Adding a reproducible example for a rule |
| [Source/package.blood](Source/package.blood) | Package, entry point, FFI symbol list, native dependencies and framework flags | Changing a native dependency or export |
| [Source/main.blood](Source/main.blood) | Forwarding exports and the C grid layout | Connecting a core rule to the native host |
| [Source/macos.blood](Source/macos.blood) | Blood entry point, AppKit lifecycle and window creation | Changing startup |
| [Source/shelf.blood](Source/shelf.blood) | Shelf controls, sidebar rows, visible cover layout and reuse | Changing shelf behavior |
| [Source/catalog.blood](Source/catalog.blood) | Library edits, folder traversal, iCloud directory listing, import discovery. Shelf restore, record upgrades, library and collection filters, search, sorting and deduplication | Changing shelf behavior |
| [Source/menu.blood](Source/menu.blood) | Application and Edit menus, action selectors, keyboard shortcuts | Changing menu commands |
| [Source/pdf.blood](Source/pdf.blood) | Lazy PDFKit loading, PDF view and document ownership, resume, navigation and progress | Changing PDF behavior |
| [Source/lifecycle.blood](Source/lifecycle.blood) | Reader startup, memory pressure, closing, reopen and cleanup | Changing reader lifetime |
| [Source/stream.blood](Source/stream.blood) | Archive selection, libarchive extraction and chapter weights | Changing disk fallback or progress calculation |
| [Source/web.blood](Source/web.blood) | Load WebKit on demand, disable scripts, release delegates and listeners | Startup and teardown |
| [Source/epub.blood](Source/epub.blood) | Bounded memory archive decoding and its test | Reading small EPUBs |
| [Source/Vendor/zip](Source/Vendor/zip) | ZIP implementation, submodules, manifest, documentation and license | Updating the bundled ZIP codec |
| [Source/Core/curl.blood](Source/Core/curl.blood) | Trackpad distance, filtered speed, release decision and fixed span | Tuning page turns |
| [Source/positions.blood](Source/positions.blood) | Position validation, snapshot fields, restore, completion and reader preferences | Changing the position schema or settings |
| [Source/Core/input.blood](Source/Core/input.blood) | Trackpad phase transitions, momentum suppression and wheel travel | Changing turn recognition |
| [Source/events.blood](Source/events.blood) | AppKit event decoding and dispatch to the portable input logic | Changing the native gesture bridge |
| [Source/Pages/markup.blood](Source/Pages/markup.blood) | Publisher tag, selector, style and class filtering | Changing EPUB typography |
| [Source/Pages/anchors.blood](Source/Pages/anchors.blood) | UTF-16 offset lookup and anchor percentages | Changing search and saved-location behavior |
| [Source/Pages/package.blood](Source/Pages/package.blood) | Native page policy package | Changing page policy dependencies |
| [Source/drawing.blood](Source/drawing.blood) | Cover sizing, artwork, shadows, grain, badges and captions | Editing shelf appearance |
| [Source/Pages/fold.blood](Source/Pages/fold.blood) | Fold geometry, front and reverse crease points, touch thresholds and bookmark visibility | Editing interactive page turns |
| [Source/Pages/pages.blood](Source/Pages/pages.blood) | Column geometry, swipe and discrete turn decisions, progress, page curl motion and tests | Editing reader calculations |
| [Source/Pages/pages_tests.blood](Source/Pages/pages_tests.blood) | Reader geometry and animation boundary tests | Extending renderer coverage |
| [Source/manifest.blood](Source/manifest.blood) | EPUB resource paths, chapter XML, images, CSS, table of contents and search | Changing EPUB structure handling |
| [Source/Core/layout.blood](Source/Core/layout.blood) | Swipe axis and shelf geometry | Changing visible tiles |
| [Source/launch.blood](Source/launch.blood) | AppKit delegate, source discovery and launch tracing | Investigating startup |
| [Source/blocks.blood](Source/blocks.blood) | Native block bindings | Changing callback lifetimes |
| [Source/controller.blood](Source/controller.blood) | Shelf actions and selection | Changing shelf interactions |
| [Source/indexing.blood](Source/indexing.blood) | Library scanning and indexing | Changing discovery |
| [Source/covers.blood](Source/covers.blood) | Cover loading and caching | Debugging missing artwork |
| [Source/dialogs.blood](Source/dialogs.blood) | Import and library dialogs | Changing folder controls |
| [Source/books.blood](Source/books.blood) | EPUB and PDF requests | Debugging book opening |
| [Source/messages.blood](Source/messages.blood) | Reader messages, search and progress | Changing reader events |
| [Source/views.blood](Source/views.blood) | AppKit view overrides, pointer tracking and the retained cache handle | Changing appearance or hover behavior |
| [Source/backup.blood](Source/backup.blood) | iCloud Drive file naming and coordinated reads and writes | Changing backup or restore |
| [Source/index.html](Source/index.html) | Static reader template and CSS | Paper, shadows, toolbar and typography |
| [Source/dom.blood](Source/dom.blood) | Direct native DOM binding and dispatch | Reader lifecycle and command delivery |
| [Source/typography.blood](Source/typography.blood) | Rebuild publisher markup and apply filtered CSS | Formatting, images and internal links |
| [Source/layout.blood](Source/layout.blood) | Measure columns and map UTF-16 text offsets | Page count, bookmarks and search highlights |
| [Source/controls.blood](Source/controls.blood) | Handle toolbar actions, keyboard events, menus and search | Changing interaction |
| [Source/turns.blood](Source/turns.blood) | Drive folds and chapter previews | Gesture feedback and animation cleanup |
| [Source/Info.plist](Source/Info.plist) | Bundle identity, build number and supported document types | Packaging a new version or changing file handling |

### Follow a request

- **Launch** — Blood `main` initializes NSApplication and installs the delegate. The delegate calls `leaf_menu` and `leaf_window` to construct its window. The native delegate installs the shelf, displays the cached book list, runs `scan` and schedules `warmReader`. The main frame load callback allows queued opens to continue.
- **Library changes** — `enumerate_folder` enumerates custom folders. `add:` indexes files, `show` calls `leaf_catalog` to filter, sort and deduplicate the list. `layoutBooks` calls `leaf_tiles` to reuse visible cover buttons.
- **EPUB selection** — `anticipate:` can start `prepareBook:` from hover. `openBook:` reuses prepared data or starts the same work. `leaf_expand` calls `leaf_decode` for in-memory archives and streams larger or unsupported archives to temporary storage. `parse` passes the root and optional in-memory archive to Blood through `leaf_manifest`. `payload:at:` supplies a chapter to the renderer, where `dispatch_reader`, `typeset` and `paginate` precede `pageReady`.
- **PDF selection** — `openBook:` loads PDFKit on demand. Blood creates the view and opens the document at the saved index. PDFKit sends page changes to `pdfMoved:`, which uses `leaf_pdf_position` and saves progress. Blood supplies the reader controls.
- **Turning and saving** — The event monitor feeds `turn_input`. The fold timer updates both clipping paths. A committed turn calls `render_page` and publishes the anchor to `record_progress`. A cancelled drag keeps the previous anchor.
- **Returning to the shelf** — `back` tells the host to release active in-memory book data and expose the shelf. The host calls `trimIdleReader` on window close or memory pressure. Blood checks for pending work and active books.

### Data outside the project

| Location | Purpose |
|---|---|
| macOS defaults domain `local.blood.Leaf` | Indexed paths, library definitions, preferences, tags, bookmarks and progress keyed by file path |
| User cache directory under `local.blood.Leaf/Covers` | Regenerable cover thumbnails |
| Per-user temporary directory | Expanded archives for the disk fallback and isolated evaluation files |
| Selected library folders, imported files, Apple Books documents and iCloud Drive/Books | Source books referenced in place |
| iCloud Drive/Leaf/Positions | Optional per-edition Leaf position snapshots, independent of Apple Books sync |

## Evaluation files

See [evaluation methods](Eval/README.md) and [agent checks](Eval/TESTS.md) before choosing a test.

| Path under `Eval/` | Role |
|---|---|
| `check.sh`, `test_eval.py`, `agent_eval.py` | Offline checks, test cases and validation of recorded benchmark data |
| `check-reader.sh`, `check_reader.py`, `reader.m` | Build an isolated offscreen native reader and exercise its DOM controls | Regression coverage |
| `fixture.py` | Generate a reproducible 24-section EPUB |
| `control.sh`, `Control/` | Minimal Blood and AppKit launch control, its package and bundle metadata |
| `run.py`, `launch.m` | Orchestrate paired app trials, measure the new processes and generate the comparison |
| `preload.py`, `cover.py`, `compare.py` | Compare warmed and cold readers, cover hover and direct clicks, or two app builds |
| `position.m` | Optional live iCloud diagnostic using a synthetic position |
| `Baseline.md`, `baseline.json` | Original reference report and data for regression thresholds |
| `Latest.md`, `latest.json` | Most recently recorded comparison and raw samples. Read the recorded build number before drawing conclusions. |
| `cold-reader.json` | Optional control for a matching app build |
| `Preload.md`, `Cover.md`, `Comparison.md` and lowercase JSON companions | Regenerated by the three focused comparisons |
| `history/` (local) | Archived report and data pairs for first run, numbered builds and focused comparisons |

## Build and review files

| Path | Role |
|---|---|
| `AGENTS.md` | Review and verification instructions for coding agents |
| `Leaf-source.zip`, `Leaf-core.zip` | Source review archive and isolated Blood package |
| `README.md`, `Libraries.md` | Project overview and user guide |
| `CONTRIBUTING.md`, `Blood.md`, `STRUCTURE.md` | Contributor workflow, language boundary and this path guide |
| `build.sh`, `.gitignore` | Build and packaging commands, generated-file exclusions |
| `.clang-format`, `.build/` | Native formatting rules and the ignored local compiler cache |
| `Leaf.app/Contents/MacOS/Leaf` | Compiled executable |
| `Leaf.app/Contents/Info.plist`, `Leaf.app/Contents/Resources/index.html` | Packaged metadata and static reader HTML and CSS. The Resources folder also includes the vendored ZIP license as `Blood-ZIP-LICENSE.txt` |
| `Leaf.app/Contents/_CodeSignature/` | Signature generated by the build |
| `Leaf.zip` | Optional archive created by the packaging command |
| `Reader.png`, `Single-page.png`, `Page-turn.png` | Visual references from earlier iterations. Verify the current build before treating these as expected output. |
