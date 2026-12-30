# Contributing to Leaf

Start in the folder containing `build.sh`. Use the [path guide](STRUCTURE.md) to trace the behavior you want to change.

See the [contributor notes](CONTRIBUTOR_NOTES.md) for architecture, performance decisions and the Apple Books comparison.

## Build on macOS

Use a local Blood compiler, Python 3 and Apple's command line tools with a macOS SDK. Check that your shell can find the tools.

```sh
xcrun --find clang
xcrun --show-sdk-path
python3 --version
command -v blood
```

If Blood is outside your shell's search path, export `BLOOD_BIN` with the absolute path to the compiler executable. Run the following from the project root.

```sh
bash build.sh --core
bash build.sh --test
bash build.sh
bash Eval/check.sh
```

Use `--core` for the portable policy package. The `--test` mode tests the entire Blood workspace. Run `bash build.sh --package` for a review archive. Verify the app with `codesign --verify Leaf.app`. Local signing does not provide Apple notarization.

## Decide where the change belongs

Keep portable decisions in `Source/Core/policy.blood` and their tests in `Source/Core/policy_tests.blood`. Keep `leafcore` free of native services. For example, a change to which books appear in Reading Now belongs in `matches`. Add cases for unread, started and completed books there. Keep the shelf responsible for presenting those results. See [Blood conventions](Blood.md) for the current native boundary.

When changing an exported callback, check the selector, encoding, native parameter widths, ownership and symbol allowlist. Follow `.clang-format` for Objective-C evaluation probes. Trace reader events from `controls.blood` through `messages.blood`. Rebuild before testing packaged resources.

Use generated books or fixtures you have permission to share. Keep personal libraries, identifiable reading histories and iCloud files out of patches and logs. A local save does not prove a successful upload. The live position diagnostic writes to iCloud Drive and is separate from ordinary checks.

## Verify the behavior

| Change | Evidence to include |
|---|---|
| Blood logic | A focused test for the changed case plus a boundary case |
| Rendering or gestures | Run `bash Eval/check-reader.sh` on macOS and record a manual check of the affected layout or input device when possible |
| Library or native window behavior | Use a temporary folder with an EPUB and a PDF. Check selection, search, reopening and folder removal. Verify the original files remain in place. |
| Launch, memory or book opening | Run `python3 -B Eval/run.py` when fresh hidden app launches are appropriate. Record build number, sample count, launch and shelf medians, book-opening median and footprint including helpers. |

For offline review, `python3 -B Eval/agent_eval.py Eval/latest.json` checks an existing recording. Compare its build number with the app being reviewed. A recording from an earlier build cannot validate current performance. See [test instructions](Eval/TESTS.md) and [benchmark interpretation](Eval/README.md).

## Prepare a review

Describe the user-visible change and how to reproduce it. Include the commands you ran, results and anything still untested. Mention changes to persistent data, file access, memory or startup work. For visual changes, include a screenshot using sample content. Keep generated bundles and local caches out of source changes. Preserve the original benchmark baseline and save historical measurements with their raw JSON if you need a lasting comparison.

### Editing the WebKit renderer

Keep pure calculations in [Source/Pages](Source/Pages). Keep document operations in [dom.blood](Source/dom.blood) and [typography.blood](Source/typography.blood). The static reader template contains no scripts. Preserve that boundary and the chapter allowlist. Run `bash Eval/check-reader.sh` for a temporary test build with no library roots, isolated defaults and a hidden window.

## Reproduce a reader issue without personal books

From the project root, create a temporary 24-chapter EPUB with the same generator used by the benchmark.

```sh
sample_dir=$(mktemp -d)
python3 -B -c 'import sys; sys.path.insert(0, "Eval"); from fixture import make_book; make_book(sys.argv[1])' "$sample_dir/Harbor.epub"
printf '%s\n' "$sample_dir/Harbor.epub"
```

Use the printed path in Leaf’s Open dialog for manual testing. Record the chapter, layout, font size and steps needed to reproduce the issue. A specific failing input belongs in a reproducible test or fixture generator.

## What belongs in Git

Keep source, manifests, documentation, evaluation scripts, the ZIP license and the original [benchmark baseline](Eval/baseline.json). The [ignore rules](.gitignore) exclude app bundles, release archives, compiler caches, local screenshots, sample books and generated timings. Attach a relevant screenshot to the review separately. If you add a required asset, narrow the relevant ignore rule and verify the asset appears in a clean checkout.

`Eval/latest.json` is created by a live comparison. Fresh checkouts can run offline tests without it. For a performance review, record the build and commands alongside the results. Preserve local historical runs under `Eval/history/` if useful.
