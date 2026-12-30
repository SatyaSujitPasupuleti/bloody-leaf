# Blood in Leaf

The [reader policy package](Source/Core) is entirely Blood. Its manifest declares no dependencies, no FFI and an empty host capability list. It can be tested on its own without the Leaf app bundle, native adapters, user library or iCloud. The native executable and reader controls use Blood with macOS runtime bindings.

## Verify the core

Run from the folder containing this file with Blood 0.0.25 on PATH. The build helper also accepts an absolute executable path in `BLOOD_BIN`.

```sh
bash build.sh --core
```

The underlying workspace command is `blood test leafcore` from [Source](Source). For a standalone check, copy only [Source/Core](Source/Core) into a directory outside any Blood workspace. Run `blood check` and `blood test` there with a fresh compiler database. The core has thirteen tests. A separate test in the desktop package exercises the archive buffers.

## Builds 29 and 30

The desktop package includes [Core](Source/Core) and [Pages](Source/Pages) as native dependencies. All shipping application logic is Blood. The static [template](Source/index.html) supplies markup and CSS. The build no longer compiles a WebAssembly module or embeds JavaScript. [The project map](STRUCTURE.md) lists the files for each operation.

Build 30 leaves application delegate methods available before the event loop. It installs book, window and reader handlers at launch notification time. File-open requests arriving earlier wait in the model until the library is ready. The reader uses private browsing preferences.

### Native boundary

[macos.blood](Source/macos.blood) initializes AppKit. [views.blood](Source/views.blood) uses direct callback addresses to register methods with the Objective-C runtime. Keep the registration signature and method encoding aligned. AppKit owns the view hierarchy. Dictionaries retain model objects. Explicitly balance allocations, retain across asynchronous work and clear callbacks during teardown.

[web.blood](Source/web.blood) loads WebKit on demand. The legacy WebView is deprecated and operates in process. Its DOM API exposes layout to Blood with page scripts disabled. The first frame loads the bundled template. [typography.blood](Source/typography.blood) parses publisher XML with external entities disabled, copies allowed nodes, and filters styles using a detached document. Never load an untrusted document as the main frame. Keep [the reader probe](Eval/check_reader.py) separate from the production package.

[layout.blood](Source/layout.blood) maps text to columns with temporary markers. Its offsets use UTF-16, matching Foundation search. [turns.blood](Source/turns.blood) drives the fold with a timer and releases temporary layers on completion or interruption. The [page policy](Source/Pages/pages.blood) controls snapping, spread bounds and chapter changes. [controls.blood](Source/controls.blood) handles toolbar events and keyboard commands.

### Verification

Run `bash Eval/check.sh` and `bash Eval/check-reader.sh` from the project directory. After a live comparison, review `Eval/Latest.md` separately. The system launch signal may precede the first delegate callback. Compare the shelf and first chapter measurements as separate events.

## Migration history

The following notes describe earlier revisions. Links point to the corresponding current modules where available.

## Build 17 verification

The bundled codec handles stored and deflated entries in the in-memory opening path. The compressed size limit is 4 MiB. The decoded total must be below 8 MiB. A per-entry regression test verifies that the second entry contains none of the first. The benchmark records `memory_epub` for each trial. The file-backed indexer and fallback decoder still use libarchive.

The offscreen native test exercised menu routing, folder addition, search, EPUB and PDF opening, an out-of-range PDF jump, backward and forward turns, the saved final page, return to the shelf, folder detachment and idle reader release using an isolated defaults suite. The WebKit suite separately checked pagination and gesture behavior. A simulated critical warning preserved the active book. After returning to the shelf, a simulated warning released the reader and a normal event restored it. These checks do not cover physical trackpad input or cross-device iCloud synchronization.

## Build 18 verification

Blood constructs the shelf and sidebar, selects and sorts library entries and assigns reusable cover views. The host owns the AppKit objects across calls. The isolated offscreen test opened an EPUB and PDF, checked search and PDF progress and detached the temporary library. The WebKit gesture and layout suite passed. See the [comparison procedure](Eval/README.md) for launch, shelf creation and first EPUB layout. The launch signal precedes the delegate's shelf construction, so the timing change cannot be attributed to the shelf migration alone.

## Build 19 verification

The native event monitor passes accumulated horizontal travel in points, monotonic time in seconds, view width and the prior sample to `leaf_curl`. Reset the prior sample to zero when the horizontal axis locks. The returned structure contains six doubles (x, stamp, speed, span, distance, velocity) and two signed 64-bit integers (direction, commit). WebKit checks chapter boundaries, draws each frame and settles the page on release. The earlier renderer test produces synthetic input using the earlier gesture equations. The Blood unit tests separately exercise the production calculation.

The offscreen integration run checked the native structure layout, invalid record rejection, removal of stale anchors, completion toggling, preference isolation, library search, EPUB loading and PDF progress. Synthetic records stayed in memory. This run did not verify an upload or another device.

Build 19 had two comparison runs. The baseline comparison and 145 ms launch gate are separate checks. Use `agent_eval.py` for the combined verdict.

## Build 20 verification

Build 20 resolved the EPUB manifest and navigation documents through two borrowed native callbacks. `leaf_entry_path` confines filenames to the active archive and `leaf_book_xml` loads XML with external entities disabled. The test host compared the complete result dictionary against Build 19 for NCX, XHTML navigation, an empty archive and the eight-chapter fixture on disk and in memory. This comparison used a temporary instrumented build.

The [renderer package](Source/Pages) produces an import-free WebAssembly module. The build embeds the bytes in the app's HTML. The reader instantiates it once, after the shelf loads. [Renderer tests](Source/Pages/pages_tests.blood) exercise fractional columns, anchors and page turns. The offscreen WebKit suite exercised the packaged module with single pages, spreads, previews and gesture reversals. No live iCloud write was part of the test.

Build 20 used Objective-C for the application delegate, views and drawing, filesystem coordination, XML loading, archive fallback and message routing. JavaScript still measures and modifies the DOM, filters book markup, presents menus and handles interaction and animation frames. These paths remain necessary in this build.

## Build 21 verification

The native drawing entry points borrow the book, artwork and attributed-string keys only for the duration of each AppKit drawing callback. Four offscreen PNGs of the EPUB and PDF tiles, with captions and hover toggled together, matched Build 20 byte for byte.

Build 21 allocated one aligned 112-byte frame per reader. The field order in `Fold` must match the destructuring order in [index.html](Source/index.html). The release module matched the previous calculations at 2,424 frames and 31,512 sampled crease points across both directions, both layouts, three widths and two heights.

Build 21 used Objective-C for the native application delegate, view overrides, cover cache, XML and file access, message dispatch and event handling. JavaScript remains responsible for DOM traversal and styling, interactive menus, WebKit communication and scheduling animation frames. Live iCloud synchronization was outside these tests.

## Build 22 verification

The [event adapter](Source/events.blood) reads NSEvent properties and passes them to [the portable input logic](Source/Core/input.blood). The local AppKit monitor holds the 64-byte state between calls. It forwards unconsumed scroll events, dispatches discrete PDF or EPUB turns, and sends phased motion to the curl renderer. The native integration test passed a synthetic wheel event directly to the adapter without posting input to the desktop.

[The catalog](Source/catalog.blood) now restores saved shelf paths and upgrades older records. The old-schema path creates one mutable copy per record and reuses it for the restored shelf. [The shelf](Source/shelf.blood) manages the image cache and lazy loading. The native host retains the cache. Four offscreen cover samples matched Build 21 exactly. The isolated test exercised stale paths, duplicates, saved progress, search, EPUB opening, PDF navigation and library removal. It did not write to iCloud.

[The markup module](Source/Pages/markup.blood) handles element names, CSS selector checks, style keywords and publisher class hints. WebKit supplies ASCII tokens in a reusable buffer. Long class names are scanned in overlapping segments. A separate comparison against the earlier JavaScript rules matched 847 tag, selector and style cases. The renderer suite verified dropped elements, fallback spans, heading styles, typography and gestures.

Build 22 used Objective-C for the delegate and view overrides, archive fallback, filesystem and XML access, file coordination and message routing. JavaScript is still used for the DOM, styles, interaction, WebKit messaging and animation frames. The standalone core is Blood-only.

## Build 23 verification

[The EPUB loader](Source/manifest.blood) now calls Foundation directly from Blood. Disk paths resolve symbolic links before the root check. In-memory paths stay under `/LeafArchive/`. XML loading disables external entities. The reader can fall back to UTF-8 when a document fails XML parsing. The two former XML and resource path callbacks are gone.

The temporary integration host compared chapter HTML and CSS against the previous host. It checked an inline image, a linked stylesheet, malformed HTML and the eight-chapter fixture. It also tested out-of-root paths, the 80-result limit, a preview starting at an emoji, case-insensitive matches, single bookmarks, weighted progress and stale chapter updates. The native host still owns the search queue, cancellation token, autorelease pools and message dispatch.

[The WebAssembly lookup](Source/Pages/anchors.blood) receives a sorted table of UTF-16 offsets. The active chapter owns the table. Loading a preview does not replace it. The WebKit suite forces memory growth and checks that the reader refreshes its typed arrays and releases the table on return to the shelf.

At this stage the desktop bundle used Objective-C for the app delegate, views, library and file coordination, streaming archive fallback and message handling. JavaScript still drives DOM traversal, menus, selection, styling, animation and WebKit communication. Live iCloud synchronization was not tested.

## Build 24 verification

[Catalog discovery](Source/catalog.blood) lists the configured cloud roots in order, checks saved imports and traverses custom folders. The host supplies the two resource keys in symbolic-link then directory order. It retains the directory enumerator and its partial-read callback. Blood drains a temporary pool per entry, skips symbolic links and treats EPUB directories as single books. Metadata indexing and publication still run through the host.

[Page navigation](Source/Pages/pages.blood) shares a signed turn decision between swipes and discrete navigation. The reader still uses JavaScript for DOM measurement, drawing and animation scheduling. The native release checks and WebAssembly tests passed. The offscreen integration run opened EPUB and PDF fixtures, checked navigation and saved progress, and produced four shelf captures byte-identical to Build 23. These tests do not exercise live iCloud synchronization.

## Build 25

[Library edits](Source/catalog.blood) use the resolved path to detect duplicate connections and the stored UUID to rename or disconnect a row. The host initiates scans and updates the selection. A disconnected directory stays on disk. Offscreen checks covered duplicate connections, trimmed names, blank input, persistence, removal and opening both book formats.

[Fold](Source/Pages/fold.blood) now returns 53 doubles in a 424-byte aligned buffer. After the 14 frame values, 13 triples describe the front x, reverse x and shared y in CSS pixels. The earlier offscreen reader test compares 5,252 triples with the previous formula after WebAssembly memory growth. The JavaScript bridge formats the CSS polygons and schedules animation frames.

Build 25 delayed registering the shared gesture monitor until the first book request. The macOS launch measurement can finish before delegate entry.

## Build 26

The executable links the Blood static library with AppKit, ImageIO and libarchive. The linker keeps the named callbacks in [views.blood](Source/views.blood) and [lifecycle.blood](Source/lifecycle.blood). The build verifies their presence in the executable before signing. The macOS runtime dispatches to Blood through the registered method implementations. AppKit owns the view hierarchy. Each reusable cover button retains its record, artwork and tracking area using associated objects.

The offscreen integration checks covered custom folder edits, both contextual click routes, pointer entry and exit, pressure during reading and while idle, EPUB and PDF navigation, and the window close timer. Four tile captures matched Build 25 byte for byte. Archive fixtures exercised the in-memory and disk paths, an empty entry, a path outside the extraction root, malformed input and a missing book.

## Build 27

[launch.blood](Source/launch.blood) registers the delegate with direct callback addresses. Most handlers register after AppKit dispatches the launch notification. [lifecycle.blood](Source/lifecycle.blood) manages reader lifetime. [messages.blood](Source/messages.blood) receives reader events. [backup.blood](Source/backup.blood) coordinates backup reads and writes. The native package no longer compiles Objective-C sources. The comparison tools in Eval remain independent of the shipping executable.
