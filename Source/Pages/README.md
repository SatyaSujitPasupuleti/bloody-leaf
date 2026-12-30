# Page layout and turning

The desktop package calls this Blood package directly. It receives dimensions, text and gesture values. Native view access lives in the parent directory.

## Where to make changes

- [pages.blood](pages.blood) computes column count, snapping, progress, animation timing and the turn plan. Layout mode 1 selects one page, 2 selects a spread, and 0 switches automatically at 970 CSS pixels.
- [fold.blood](fold.blood) computes the front and reverse edges of the sheet. [turns.blood](../turns.blood) draws those paths and owns the animation timer. Preserve the 13 vertex samples for each edge.
- [anchors.blood](anchors.blood) contains anchor calculations. [layout.blood](../layout.blood) measures the document and maps native UTF-16 offsets to text nodes. Use a non-BMP character before a search hit to expose byte or scalar indexing mistakes.
- [markup.blood](markup.blood) defines allowed tags, selectors and style values, plus keyboard behavior. [typography.blood](../typography.blood) applies the rules. Publisher markup should never add executable content to the reader.

## Check a change

Run `bash build.sh --test` from the project root. Add geometry cases to [pages_tests.blood](pages_tests.blood) or a focused test next to the rule. Run `bash Eval/check-reader.sh` on macOS to exercise the integrated reader offscreen.

When checking a page turn, verify the saved anchor before and after cancellation. A preview must leave the active chapter unchanged. A committed two-page turn advances a spread, including when only one page remains. Check both directions with animation enabled and disabled. Synthetic tests cannot establish how a physical trackpad feels.
