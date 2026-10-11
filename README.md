# DotMatrix Mirror

Webcam turned into a dot-matrix LED display. Web-only.

## Web component

`web/DotMatrixMirror.tsx` is the canonical implementation — a dependency-free
(except `lucide-react` for the camera icon) React canvas component:

- `mode="interactive"` — full mirror with camera start/stop, density / dot
  size / brightness / contrast / threshold controls, circle/square/ring glyphs,
  invert toggle, PNG snapshot. Demo pattern when the camera is off.
- `mode="ambient"` — landing-page variant: idle renders nothing; the camera
  button reveals a circular live preview with center-cropped sampling (a
  centered sitter lands centered). Calls `onMirrorChange(active)` so the host
  page can move content aside. Permission remembered via `localStorage`.

```tsx
import { DotMatrixMirror } from "./web/DotMatrixMirror";

<DotMatrixMirror mode="interactive" />;
```

Styling is Tailwind classes plus `font-mono`/`text-primary`-style theme tokens
where used; the dots render pure white in dark mode, near-black in light mode
(read from `document.documentElement.classList`).

Consumed live by the intro-website repo (`src/app/fun/dotmatrix`, landing
hero) — that repo vendors its own copy of this file.

Video never leaves the browser: frames are sampled to a tiny grid and drawn
as dots locally. No uploads, no recording.

## Prototype (frozen)

`dotmatrix_mirror.py` is the original Python + OpenCV + tkinter desktop
prototype. Kept for reference, not maintained.

```bash
pip install opencv-python pillow numpy
python dotmatrix_mirror.py
```
