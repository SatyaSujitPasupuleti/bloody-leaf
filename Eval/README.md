# Leaf evaluation guide

Run the commands below from `Eval/`. Start with the [offline tests](TESTS.md) when reviewing a patch or an existing recording. The [path guide](../STRUCTURE.md) describes which code each check exercises.

## Choose a check

| Command | Purpose | Side effects |
|---|---|---|
| `bash check.sh` | Run offline tests | No fresh app launches |
| `python3 -B run.py --self-test` | Check regression thresholds | No fresh app launches |
| `python3 -B agent_eval.py latest.json` | Validate a recorded result | Reads the supplied file |
| `bash check-reader.sh` | Exercise the native reader in a test build | Starts a hidden WebKit view |
| `python3 -B run.py` | Compare Leaf with Apple Books | Launches separate hidden processes and updates `Latest.md` and `latest.json` |
| `python3 -B run.py --cold-reader` | Disable reader warmup for a control | Launches Leaf and writes `cold-reader.json` |
| `python3 -B preload.py` | Alternate cold and warmed readers | Launches Leaf and writes `Preload.md` and `preload.json` |
| `python3 -B cover.py` | Compare an immediate click with a simulated 300 ms hover | Launches Leaf and writes `Cover.md` and `cover.json` |
| `python3 -B compare.py /path/to/previous/Leaf.app` | Compare two builds and check first-chapter page counts | Launches both versions and writes `Comparison.md` and `comparison.json` |

For live checks, use macOS with Xcode command line tools, Python 3 and the rebuilt sibling `Leaf.app`. Run `bash ../build.sh` after editing source. A passing archived test describes the build that produced it.

### Reader behavior

[The offscreen test](check_reader.py) builds a temporary copy of the Blood workspace with [a native probe](reader.m), isolated defaults, no scan roots and a hidden window. It tests publisher style filtering, UTF-16 anchors and selection, stale search results, chapter previews, drag cancellation, reversal, bookmarks, spread navigation, disabled animation and timer cleanup. Physical trackpad behavior and frame rate still need interactive verification.

### Launch and memory

The standard run alternates five pairs of fresh background launches. `--runs` accepts 3 to 20 pairs. Leave test processes alone until completion. The launcher rejects existing app instances and requests each new process to quit after measurement. If a test process remains inactive after two seconds, the launcher checks its identity and start time again before requesting SIGTERM. The 90-second window-reopening shortcut is excluded.

| Measurement | Interpretation |
|---|---|
| Launch | From the NSWorkspace request until macOS reports `finishedLaunching`, sampled about every 5 ms. This signal may arrive before the delegate callback. |
| Shelf | Creation and layout of the initial book tiles. Cover decoding, screen refresh and later folder scans may still be pending. |
| Main footprint, peak and RSS | Physical footprint, lifetime peak physical footprint and resident size of the main process, sampled three seconds after launch. The hidden shelf excludes visible cover textures. |
| With helpers | Main footprint plus measurable processes attributed to that PID. Shared services and reused renderers may be missing. |
| CPU | Cumulative main-process CPU time across all threads, which can exceed elapsed time. |
| EPUB opening | From the open request to first layout for a generated 24-section local EPUB. Selection occurs 3.5 seconds after shelf setup. Downloads and display refresh are excluded. Apple Books has no matching callback. |

The Leaf trace in `latest.json` records elapsed milliseconds from the launch request. In order, `main` marks Blood startup before NSApplication creation, `appkit` marks NSApplication creation, `delegate` marks the launch callback, `window` marks window construction and `shelf` marks initial shelf layout. Compare like milestones across builds.

Keep the same machine, power mode, libraries and existing app state when comparing runs. The two apps use their own libraries. System load and filesystem caches can affect both. A cold reader disables WebKit warmup while leaving OS caches intact. Refresh the control before the standard run. Only a matching build number qualifies it for inclusion in the report.

The cover test schedules preparation 180 ms before selection to model a 300 ms dwell with the usual 120 ms delay. This bypasses pointer event delivery. Memory sampling precedes the hover.

### Pass criteria and stored results

Read [Baseline.md](Baseline.md) alongside [baseline.json](baseline.json). The regression gate compares Leaf with its own stored medians. For each metric it permits the larger of the percentage change and the absolute allowance below.

| Metric | Relative allowance | Absolute allowance |
|---|---:|---:|
| Launch | 25% | 80 ms |
| Memory with helpers | 20% | 20 MiB |
| Main or peak footprint | 20% | 10 MiB |

The report checks both median and individual launches against 145 ms. Use `--every-launch` with `agent_eval.py` for the individual limit. Check both the goal and the regression status. CPU, RSS and opening latency are diagnostic. Missing first layout makes a run incomplete. The live runner exits with 0 on success, 1 for a regression and 2 for incomplete data. Repeat an unexpected result under comparable load before attributing it to a change.

Use `python3 -B run.py --baseline` in a separate clean evaluation directory for another machine, with the app in the corresponding sibling location. Preserve existing baseline data. The runner refuses to overwrite a baseline JSON file. Archive report and data together before replacing measurements you want to retain.

### Optional iCloud check

`position.m` writes a synthetic record in the actual iCloud Drive account, reads it back, polls upload status and attempts to remove it. This is a separate live diagnostic. A successful local round trip does not establish upload or cross-device restore. The diagnostic leaves Apple Books progress alone.

## Archived measurements

The following table indexes historical measurements by local filename. Generated reports, raw samples and `history/` stay out of Git. A clean checkout includes [the reference baseline](baseline.json). Run the offline checks without preparing any recordings.

| Report | Why keep it |
|---|---|
| First run (`history/First-run.md`), Build 4 (`history/Build4.md`) | Early regression and follow-up measurements |
| Build 5 (`history/Build5.md`) | Initial shelf timing measured WebKit DOM creation |
| Build 6 (`history/Build6.md`) | Native AppKit shelf with on-demand WebKit |
| Build 7 (`history/Build7.md`), preload trials (`history/Preload.md`) | Reader warmup scheduled 180 ms after shelf setup |
| Cover trials (`history/Cover.md`) | Build 8 hover preparation |
| Build comparison (`history/Comparison.md`) | Build 8 versus Build 9, which introduced the in-memory EPUB path |
| Build 10 (`history/Build10.md`) | Deferred backing-window allocation understated hidden-window RAM. Build 11 restored full window allocation. |
| Build 11 (`history/Build11.md`) | Full window allocation with Blood idle-reader policy, before the workspace split |
| Build 12 (`history/Build12.md`) | Standalone Blood core before the startup and archive changes |
| Build 13 (`history/Build13.md`) | First run with the Blood entry point, window, grid and ZIP path, before the optimized release build |
| First Build 14 comparison (`history/Build14-first.md`) | Five Apple Books pairs before the seven-pair repeat |
| Build 14 repeat (`history/Build14.md`) | Seven pairs with the optimized archive decoder |
| Build 15 (`history/Build15.md`) | Blood menus and PDFKit integration |
| Build 30 archive (`history/Archive30.md`) | Extracted ZIP measurements (`history/archive30.json`), taken separately from the workspace build |
| Build 29 (`history/Build29.md`) | First script-free build (`history/build29.json`) and separate startup control (`history/control29.json`) |
| Build 28 (`history/Build28.md`) | Keyboard and style rules (`history/build28.json`) |
| Build 27 (`history/Build27.md`) | Native Blood executable (`history/build27.json`) |
| Build 26 (`history/Build26.md`) | Shelf views and archive streaming (`history/build26.json`) |
| Build 25 (`history/Build25.md`) | Raw measurements (`history/build25.json`) before the view and archive port |
| Build 24 (`history/Build24.md`) | Raw measurements (`history/build24.json`) before the gesture monitor change |
| Build 23 repeat (`history/Build23.md`) | Raw measurements (`history/build23.json`) from the last run before Build 24 |
| Build 23 first comparison (`history/Build23-first.md`) | First five pairs with the AppKit event-loop checkpoint |
| Build 22 repeat (`history/Build22.md`) | Last comparison before Blood chapter preparation and search |
| Build 22 first comparison (`history/Build22-first.md`) | Five pairs under heavy load. The repeat is in Build 22 (`history/Build22.md`). |
| Build 21 (`history/Build21.md`) | Before the early clock, event routing and markup changes |
| Build 20 workspace (`history/Build20.md`) | Last comparison before the shelf drawing and fold port |
| Build 20 local extraction (`history/Build20-local.md`) | Five additional pairs using a byte-identical ZIP extraction in a temporary directory. The first launch includes any first-run costs. |
| Build 19 repeat (`history/Build19.md`) | Second set of five pairs before the manifest and renderer port |
| Build 19 first comparison (`history/Build19-first.md`) | First five pairs with Blood swipe physics. The baseline tolerance passed and the strict launch target failed. |
| Build 18 (`history/Build18.md`) | Before moving swipe physics and position validation into Blood |
| Build 17 (`history/Build17.md`) | Before the Blood shelf and catalog migration |
| Build 16 (`history/Build16.md`) | Blood WebKit lifecycle before pressure recovery |

## Reader warmup diagnostics

Build 17 adds `reader_warmup_ms`, `pressure_warnings` and `reader_exits` to Leaf trials. Warmup begins at the latest view creation and ends at its ready callback. The counters span launch through the first laid-out chapter. A warning during a trial is evidence of a pressure event, not proof of its effect. See `preloaded` to tell whether the reader was ready before selection. The cold-reader control suppresses automatic rewarming.

## Build 14 repeatability

The migration comparison (`Comparison.md`) used Build 12 as the previous app and Build 14 as the current app. It compares two Leaf releases, with one of each in each pair. The first Apple Books comparison (`history/Build14-first.md`) and the repeat (`history/Build14.md`) use different peer applications from that control. All three measure the same macOS launch signal and keep the book test separate. Compare the full sample distributions when investigating variation. A result measured beside another Leaf build cannot establish the latency beside Apple Books.

## Isolating AppKit startup

[The control](Control/main.blood) starts NSApplication and runs the event loop without a delegate, windows, library scan, or WebKit. Run `bash Eval/control.sh` with Blood on PATH to collect five alternating pairs of hidden launches. Use `--build-only` to compile without opening apps. This diagnostic uses the same timer as the standard benchmark and skips the book fixture. Keep every sample, including first launches. The control script builds in temporary storage, so file location and initial registration can vary.

Raw diagnostic samples (`history/control20.json`) from before the Build 21 changes recorded 149.3 ms for the minimal app and 156.1 ms for Leaf 20 at the median. Both missed 145 ms three times. In those five Leaf samples, macOS reported completion before the delegate began shelf creation. Those results show variability shared with a minimal application. They do not establish a fixed launch floor or distinguish scheduler contention from Launch Services and framework costs.

## Build 22 startup timing

The paired startup samples (`history/startup22.json`) compare Build 21 with an interim Build 22 using direct monotonic clock reads and Blood input handling. This diagnostic did not open the EPUB fixture. It preceded the final changes to shelf restoration, cover caching and markup handling. The median changed from 196.97 to 186.95 ms, and the early Build 22 missed four of five individual limits. Five samples per version under variable load do not establish a repeatable speedup.

The normal benchmark continues to time the entire request through the macOS finished-launching signal. Build 22 additionally records the elapsed interval from Blood entry to the return of sharedApplication, including pool creation, and measures main-thread CPU consumed during it. This interval excludes the launch request before entry and AppKit work after sharedApplication. The difference between elapsed and CPU time cannot identify a particular system service.

## Build 23 launch checkpoints

The new `run` checkpoint records when the delegate and initial autorelease pool work are complete, immediately before entering the AppKit event loop. The report splits the time from the launch request to the existing macOS signal into four intervals. The last interval includes the observer's polling delay. The separate first-shelf measurement still ends after tile construction.

The `startup_qos` field records the requested scheduling class before the event loop. A diagnostic launch already reported user-interactive priority (33). The packaged app makes no scheduling override.


The first five pairs (`history/Build23-first.md`) began after a single CPU sample showed 55.4% idle. The repeat (`history/Build23.md`) began after three consecutive one-second samples of 46.95%, 49.58% and 42.23% idle. These checks were before the runs only. Both comparisons used the same release app, EPUB fixture and launch timer. Neither guarantees sustained CPU availability during the trials.

## Build 24 launch diagnostics

Build 24 measurements (`history/Build24.md`) count misses at the first Blood timestamp and at the return from sharedApplication. The second count includes the first. A launch at exactly 145 ms misses the target. The delegate count shows whether shelf construction had even started when the observer saw the signal. These diagnostics use the existing measurements and do not exclude slow trials.

In Build 24 only pair 3 passed. In pairs 4 and 5 the request had already taken 187.1 and 245.0 ms by the time sharedApplication returned. The main thread was off CPU for 100.7 and 153.6 ms of initialization. In pairs 1 and 2 the remaining interval from event-loop entry to the observed signal consumed the rest of the budget. All four misses occurred before the delegate callback. Library indexing and reader preloading begin later. Changing them cannot directly recover the time already elapsed. These samples alone cannot separate scheduler delays from waits on system services. Use the minimal AppKit control and compare off-CPU intervals under quieter conditions before attributing an improvement to a code change.

## Build 25 startup control

The paired control samples (`history/control-before25.json`) compare the previous release, Build 24, with a minimal Blood executable that calls sharedApplication and run. The control has no delegate, window, menu, reader or library. Four of its five launches missed 145 ms. This shows that misses occur even without the Leaf UI. The two processes have different launch identities, so subtracting their medians does not isolate the cost of the UI. The release comparison (`history/Build25.md`) measures Build 25 against Apple Books separately.


## Script-free reader

From Build 29 onward there is no separate WebKit content process. Interpret the main footprint and helper totals together when comparing with earlier builds. The old reader exit counter remains zero for compatibility. A crash in the in-process renderer terminates the trial. The first-page measurement ends after Blood has computed the column count and applied the initial reading position. It does not time presentation on screen or the last image decode.
