# Portable reader policy

`leafcore` accepts values and returns decisions. Its [manifest](package.blood) declares no host capabilities. Keep AppKit objects, file access and clock reads in the desktop package.

| Module | Responsibility | Edge cases |
|---|---|---|
| [policy.blood](policy.blood) | Navigation bounds, progress, library filters and memory pressure | Empty books, zero total weight, simultaneous warning and recovery |
| [input.blood](input.blood) | Interpret wheel and swipe samples | Vertical scrolling, momentum and interruptions |
| [curl.blood](curl.blood) | Track distance, direction, velocity and release | A reversal, a pause before release and cancellation |
| [layout.blood](layout.blood) | Shelf geometry | Narrow windows, partial rows and scrolling |

For example, a change to Reading Now belongs in `matches`. Exercise an unopened book, a started book and a finished book in [policy_tests.blood](policy_tests.blood). The desktop [catalog](../catalog.blood) applies those decisions to actual records.

From the project root run `bash build.sh --core` for this package and `bash Eval/check.sh` for all offline checks. For a gesture change also follow the [reader checks](../Pages/README.md).
