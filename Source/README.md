# Leaf source guide

Start in the directory containing [build.sh](../build.sh). The [workspace manifest](workspace.blood) joins the desktop package, two portable Blood packages and the vendored ZIP library. The desktop [package manifest](package.blood) declares native dependencies and permitted symbols.

## Trace a change

| User action | Follow this path | Check |
|---|---|---|
| Launch Leaf | [Entry point](macos.blood) → [delegate setup](launch.blood) → [shelf](shelf.blood) | Compare the macOS launch signal, first shelf and chapter layout separately. |
| Connect a folder | [Dialogs](dialogs.blood) → [indexing](indexing.blood) → [catalog](catalog.blood) | Connect, rename and disconnect a temporary library. Its files should remain intact. |
| Open an EPUB | [Book requests](books.blood) → [archive handling](stream.blood) → [manifest](manifest.blood) → [reader](dom.blood) | Try a missing chapter, an image-only cover and a chapter with styled text. |
| Turn a page | [Native events](events.blood) → [Core](Core/README.md) → [turn animation](turns.blood) → [Pages](Pages/README.md) | Drag, reverse, cancel and commit at a chapter boundary. |
| Resume reading | [Layout](layout.blood) → [messages](messages.blood) → [positions](positions.blood) → [optional backup](backup.blood) | Reopen after changing type size. Verify that an older backup cannot replace newer progress. |
| Read a PDF | [Book requests](books.blood) → [PDFKit bindings](pdf.blood) | Check page navigation and saved position independently of EPUB layout. |

## Boundaries

- Keep production behavior in Blood. The [reader template](index.html) contains static markup and CSS. Use [typography.blood](typography.blood) to filter publisher content before inserting it into the document. Keep scripts disabled.
- AppKit owns the view hierarchy. Check the selector encoding and argument widths in [views.blood](views.blood) when changing callbacks. Balance retains and releases across asynchronous work. Cancel timers and detach listeners during teardown.
- Keep third-party code under [Vendor/zip](Vendor/zip/README.md) separate from Leaf policy. Preserve its license when packaging.

For a complete file inventory see [STRUCTURE.md](../STRUCTURE.md). Use [the contributor checklist](../CONTRIBUTING.md) before review.
