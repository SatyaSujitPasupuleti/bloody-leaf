# Leaf and Apple Books

BASELINE · 5 alternating pairs · macOS 27.0.1 · 2026-12-27

| Median | Leaf | Books | Leaf vs Books | Previous Leaf baseline |
|---|---:|---:|---:|---:|
| Launch (ms) | 145.3 | 467.6 | -68.9% | — |
| Main footprint (MiB) | 57.9 | 221.7 | -73.9% | — |
| With helpers (MiB) | 163.0 | 228.8 | -28.8% | — |
| Peak main (MiB) | 67.8 | 234.0 | -71.0% | — |
| Main CPU (ms) | 368.8 | 4317.3 | -91.5% | — |
| Main RSS (MiB) | 105.8 | 291.9 | -63.8% | — |

Flags: none

The timer ends at the macOS finished-launching signal for a new background process. It excludes time to a readable page. Memory is sampled three seconds later. CPU is cumulative main-process CPU time through that sample. Peak covers the main process up to the sample. Helper attribution is approximate.

The readers use their own libraries. Existing sessions, library contents, system load and disk caches can affect results. See README.md for details.
