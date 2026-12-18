# EnderPenWriter

Windows desktop utility for converting text into G-code for a pen mounted on a Creality Ender-3 V3 KE.

## Build
GitHub Actions builds a single-file Windows executable. Download the `EnderPenWriter-Windows` artifact from the latest successful workflow run.

## Important limitations
- The current text rendering uses font outlines, not single-stroke handwriting.
- The Ender-3 V3 KE travel area is approximately 220 × 220 mm. Full A4 cannot be written in one pass; use A5 or a custom page no larger than 220 × 220 mm.
- Calibrate pen-up and pen-down Z heights carefully before running any generated G-code.


## Interface
The desktop interface has a dark studio layout with a live page preview and grouped controls.
