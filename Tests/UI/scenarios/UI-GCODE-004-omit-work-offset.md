# UI-GCODE-004: Omit work offset

## Steps and assertions

1. Select `NCProgram18`, then open G-code Options.
2. Enable `Omit work offset (G54-G59)` with every selected setup at the default work offset.
   Process to a unique file and confirm no warning is shown, the header has
   `(Work offset omitted: runs in the active WCS)`, and the file has no `G54`-`G59` words outside comments.
3. Set one selected setup's WCS offset to `2`, process, and confirm a warning lists each selected setup with its offset (`G54`, `G55`).
4. Press Cancel and confirm no file is written.
5. Disable the option, close and reopen the dialog, and confirm it stays disabled for the document.

## Artifact boundary

Which words are removed from each line is covered by host tests. This scenario validates the checkbox, the warning, and persistence.
