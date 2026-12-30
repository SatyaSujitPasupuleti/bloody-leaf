# Custom libraries in Leaf

Use **My Libraries → Add Library…** or **⌘L** and choose a folder. Leaf opens that library and remembers your selection when you quit. Add another folder to keep separate shelves for work, study or leisure.

- Choose a folder in the sidebar to limit Search, Reading Now, Books, PDFs and collections to that folder. Choose **All Libraries** to see all folders together with iCloud Books and individually added books.
- Use **•••** beside a folder to rename its display label, refresh it or disconnect it. Disconnecting leaves the files, bookmarks and progress in place. A book can still appear through another folder, an individual import, or iCloud.
- Leaf reads EPUBs and PDFs in subfolders. It skips hidden files, symbolic links and the contents of other app packages. An EPUB folder counts as one book.
- After adding files in Finder, use **Refresh library**. If you move a folder, add its new location and disconnect the old one. Reading progress is keyed to file paths and does not automatically transfer when files move.
- **Add Books** imports individual files by reference. Choose **All Libraries** to see an imported file outside the selected folder.

No book files are copied into the library. Leaf caches small cover images on this Mac. Folder labels, bookmarks and reading progress are local to Leaf.

## Reopening Leaf

Closing the last window keeps it available for 90 seconds. Clicking Leaf in the Dock during that interval reopens the same window, including an open book. Use **⌘Q** to exit immediately.

On a new launch, the native shelf uses the saved list while it checks the library folders. Leaf starts preparing a hidden reader 180 ms after shelf setup. Opening a book sooner starts the reader immediately.

## Reading positions

Leaf saves progress locally by default. In the book’s ••• menu, choose **Save position to iCloud Drive** for a snapshot, or enable **Automatically back up this book’s position** for ongoing backups. Leaf writes position data to iCloud Drive → Leaf → Positions. The book itself stays where it is.

To pick up on another Mac, wait for iCloud Drive to finish syncing, then choose **Restore position from iCloud Drive…** on the same edition in Leaf before reading further. Restore is manual. A local save can succeed while cloud upload is pending. Apple Books maintains its own reading positions separately.

## Faster EPUB opening

Once the reader is ready, pausing over a cover for 120 ms lets Leaf prepare the saved chapter in the background. This works for locally available, single-file EPUBs up to 16 MiB. You can click immediately. Leaf reuses preparation already in progress. Hovering alone does not open a book or change reading progress. Leaf keeps one unselected book ready and replaces it when another eligible cover is prepared.

## Memory use

Leaf keeps the warmed reader available while you browse. When you close the shelf or macOS reports memory pressure, Leaf can release an idle reader. Moving over another cover or opening a book starts it again. An active book stays open through these checks. When macOS signals normal pressure again, Leaf prepares the reader again if the shelf is idle and open.
