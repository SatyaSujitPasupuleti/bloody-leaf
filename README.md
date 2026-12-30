# Bloody Leaf

**A macOS EPUB and PDF reader written in Blood.** Leaf is built for a short reading break. You should be able to find your book, pick up where you left off, and turn a page without waiting for the whole library to load.

## Why optimize for launch and memory?

Apple Books is our reference for the reading experience. For a local library, the first things a reader needs are the shelf and the current chapter. Leaf gives those two tasks priority and measures how much memory stays in use along the way.

- **Show the shelf first.** When a saved library is available, Leaf [displays the cached titles](Source/launch.blood) before scanning folders for changes. The [native shelf](Source/shelf.blood) reuses cover views as you scroll.
- **Prepare for the first click.** Leaf [warms the reader](Source/lifecycle.blood) after shelf setup. [Hovering over a book](Source/books.blood) can start preparing it before selection. Under memory pressure, Leaf can release an idle reader and suspend warmup.
- **Bound the cost of a large EPUB.** The [archive reader](Source/stream.blood) keeps small books in memory and streams larger archives to temporary storage. The [page renderer](Source/turns.blood) removes temporary fold layers once a turn finishes or is interrupted.

## Leaf vs. Apple Books

On one Mac running macOS 27.0.1, **Leaf used about 78% less memory including helpers** than Apple Books in both runs. Launch time varied more. Each row shows medians from five alternating pairs of fresh, hidden launches of Leaf build 30 and Apple Books build 6655 on December 29, 2026.

| Run | Leaf launch | Apple Books launch | Leaf memory | Apple Books memory |
|---|---:|---:|---:|---:|
| Workspace build | 127.3 ms | 321.9 ms | 49.7 MiB | 221.8 MiB |
| Same app extracted from ZIP | 145.7 ms | 332.4 ms | 50.3 MiB | 228.5 MiB |

**The 145 ms goal is still open.** Four of five workspace launches and two of five ZIP launches finished under that threshold. Launch timing ends at the macOS finished-launching signal. Memory includes attributable helper processes three seconds later. Each app used its own library. Helper attribution is approximate, and system load and caches can affect these results.

For the workspace build, Leaf created its first shelf in **236.7 ms** from launch and laid out the first EPUB chapter in **32.5 ms** from selection with the reader preloaded. These are separate measurements. The benchmark cannot observe equivalent milestones inside Apple Books.

**Rendering tradeoff.** Leaf uses the deprecated macOS WebView DOM API with scripts disabled. Rendering in the app process avoids a separate web content process and gives up its crash isolation. A rendering failure can bring down the whole app.

[Benchmark methodology](Eval/README.md) · [Regression checks](Eval/TESTS.md)

## Using Leaf

Open a book with **⌘O** or add a folder with **⌘L**. Choose one page or a two-page spread in Appearance. Swipe to turn a page or press Escape to return to the shelf.

## Start here

New contributors can follow [the setup guide](CONTRIBUTING.md) and [source walkthrough](Source/README.md). Coding agents should also read [AGENTS.md](AGENTS.md). The [Core guide](Source/Core/README.md) covers portable rules and the [Pages guide](Source/Pages/README.md) covers layout, gestures and typography.

## Project guides

- [Library guide](Libraries.md) covers custom folders, cached covers and reading positions. Leaf saves progress locally by default. Optional iCloud Drive backups use separate files from Apple Books.
- [Project map](STRUCTURE.md) follows launch, library indexing, opening, turning pages and saving progress through the source.
- [Blood review](Blood.md) explains which code runs in the portable core and which features depend on macOS.
- [Test guide](Eval/TESTS.md) explains the offline checks and machine-readable verdicts. [Evaluation guide](Eval/README.md) explains how to generate local benchmark reports.

## Build from source

Use macOS with the Apple command line tools and Blood. Development used Blood 0.0.25. Supply the compiler on PATH or set `BLOOD_BIN` to its absolute path. Python 3 runs the evaluation tools. From this directory run

```sh
bash build.sh --core
bash Eval/check.sh
bash build.sh --package
```

The first command tests the Blood-only package. The second runs the workspace and offline evaluation tests. The third enables Blood release mode, size optimization and thin link-time optimization. It builds and locally signs `Leaf.app` and writes `Leaf.zip`. This build is ad hoc signed and has no Apple notarization.

## Architecture

The production executable is built from Blood. [Core](Source/Core) handles library and reading policy. [Pages](Source/Pages) computes page geometry, gestures and typography rules. [The desktop package](Source) manages AppKit, PDFKit, WebKit, archives and coordinated storage. The app ships a static [HTML and CSS template](Source/index.html) with scripts disabled. Objective-C and Python probes live under Eval and stay outside the app.

## Verification limits

The offscreen checks exercise native controls and synthetic gestures. They do not assess the feel of a physical trackpad or validate a live iCloud transfer. The standalone position diagnostic is opt-in. The application is ad hoc signed for local use.
