# Testing Leaf

Run commands from the project directory containing `build.sh`. Use the local Blood compiler configured for the build and Python 3.8 or newer. All Python checks use the standard library.

## Reader integration

Run `bash Eval/check-reader.sh` with Blood on PATH. The probe compiles a temporary test copy, exercises the actual reader in an unshown window, and fails if JavaScript is enabled. For release review, keep physical trackpad testing separate from these synthetic events.

## Offline checks for every change

```sh
bash Eval/check.sh
```

The runner stops on failure. It invokes `bash build.sh --test` for the Blood workspace, then runs the Python tests. No apps launch, desktop changes, cloud writes or personal library scans occur. The Python tests use a temporary generated EPUB and synthetic timing records.

| Area | Coverage | How to isolate |
|---|---|---|
| Blood core | Page bounds, flicks, holds, reversals, resizing, progress, shelf filters, visible grid, axis locking and idle memory policy and recovery after pressure | `bash build.sh --core` |
| Production boundary | Native Blood packages, scripts disabled and no executable markup | `(cd Eval && python3 -B -m unittest -v test_eval.ProductionBoundaryTests)` |
| EPUB decoder | Independent buffers for stored and deflated entries | `bash build.sh --test` |
| Benchmark unit tests | Separate app medians, threshold boundaries, missing metrics, EPUB container and chapter structure | `(cd Eval && python3 -B -m unittest -v test_eval.UnitTests)` |
| Regression and agent tests | Slow launch, failed warmup, page-count drift, memory regressions, malformed trials, exit codes and JSON | `(cd Eval && python3 -B -m unittest -v test_eval.RegressionTests)` |

## Evaluate a recorded run

Use this section only when you have a recording. The [live comparison](README.md) generates `Eval/latest.json` locally. For a supplied recording, substitute its path in the commands below.

```sh
python3 -B Eval/agent_eval.py Eval/latest.json
```

This prints one JSON object and leaves the recording unchanged. Read `recorded_build` before reporting results. To require a match with a built app, run the following on macOS.

```sh
version=$(plutil -extract CFBundleVersion raw Leaf.app/Contents/Info.plist)
python3 -B Eval/agent_eval.py Eval/latest.json --build "$version"
```

| Exit | JSON status | Meaning |
|---|---|---|
| 0 | PASS | The recorded trials met the checks. |
| 1 | REGRESSION | Read `issues` for failures. Keep the recording for diagnosis. |
| 2 | INCOMPLETE | Check `error` for missing data, a mismatched version or invalid measurements. |

The evaluator reads the raw alternating pairs from a standard `run.py` comparison. It recomputes the medians and uses the limits in `run.py` against `baseline.json`. By default it additionally requires a median launch under 145 ms, preloading on every Leaf trial and a consistent first-chapter page count. Add `--every-launch` to require all trials under 145 ms. The output lists missed pair numbers and the slowest launch. It rejects hover-assisted trials. Book opening and shelf timing are reported separately. The standard harness's historical regression policy can pass even when these stricter checks fail.

A recording describes the build and environment at measurement time. A replay cannot establish current startup speed, visual correctness or iCloud sync. Include the build, sample count, measured medians and failures in an agent report. Never replace a baseline just to clear a failure.

## Separate integration checks

See [the evaluation guide](README.md) for the offscreen WebKit tests, live Apple Books comparison and standalone cloud diagnostic. Run these separately when the task calls for them. The live benchmark overwrites the latest report. The cloud diagnostic writes a synthetic file to iCloud Drive.

For the per-launch gate, run the following from the project directory.

```sh
python3 -B Eval/agent_eval.py Eval/latest.json --build "$(plutil -extract CFBundleVersion raw Leaf.app/Contents/Info.plist)" --every-launch
```

The local extraction comparison uses a fresh temporary directory containing the extracted app and the same benchmark scripts, fixture generator and baseline. Verify the signature and compare the app contents before launching. Keep both recordings. First launches can include extra work, and sequential comparisons cannot isolate the cause of a timing difference.
