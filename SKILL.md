---
name: manim-animation-engine
description: >-
  Sets up and drives Manim Community (v0.18+) for mathematical and technical animation: installation
  with its system dependencies (FFmpeg, Cairo, Pango, optional LaTeX), scene patterns (Scene,
  MovingCameraScene, ThreeDScene), ValueTracker and always_redraw for live-updating diagrams,
  TransformMatchingTex equation morphs, theme and colour config, native 16:9 and 9:16 output, syncing
  animations to narration word timings (words.json) with a beat-sync helper, quality flags, caching
  and batch rendering. Use when the user says "Manim", "manim scene", "animate this equation",
  "3Blue1Brown-style animation", "math animation in Python", "LaTeX animation", "graph that updates",
  "render Manim vertical", or when a maths, algorithm or physics shot needs precise geometry and
  equation transforms rather than Canvas2D.
---

# Manim Animation Engine

Manim Community is a Python library that renders precise mathematical animation: geometry, graphs, equations that rearrange themselves, 3D surfaces. This skill installs it safely, sets it up for both aspects and the project's colour theme, gives proven scene patterns, and locks animations to the narration clock so a voiced explainer stays in sync.

## When to use

- Shots built from equations, plots, geometric constructions, vectors, matrices, graphs of algorithms.
- Any shot where an equation must transform part-by-part (TransformMatchingTex).
- Math or physics channels routed here by `math-channel-playbook` or `3blue1brown-style`.

## When not to use

- Editorial collage, maps, kinetic type, isometric diagrams: `deterministic-canvas-engine` is faster and renders in the browser.
- Lit, photoreal 3D: use the Three.js path in `deterministic-canvas-engine` or a 3D style skill.
- Assembly, captions and mixing: `video-assembly-render`.
- Visual style decisions (palette, pacing, storytelling for maths): `3blue1brown-style`.

## Inputs

- Shot rows from `storyboard/shots.json` for the Manim shots (start, end, visual, camera, text).
- `voice/words.json` for sync (approved narration), or a scratch track during blocking.
- Aspect(s) from `brief.md`; theme colours from the chosen style skill.
- Whether LaTeX is available (ask once; if not, use the `USE_LATEX=0` Text fallbacks or install a minimal TeX).

## Workflow

1. **Install in an isolated environment** (never system-wide):
   ```
   python3 -m venv .venv-manim && . .venv-manim/bin/activate
   pip install "manim>=0.18,<0.20"
   manim checkhealth
   ```
   System packages first. Debian/Ubuntu: `sudo apt install ffmpeg libcairo2-dev libpango1.0-dev pkg-config python3-dev`. macOS: `brew install ffmpeg cairo pango pkg-config`. Windows: `choco install ffmpeg` (wheels include Cairo/Pango). LaTeX (optional, for MathTex): Ubuntu `sudo apt install texlive texlive-latex-extra texlive-fonts-extra dvisvgm`, macOS `brew install --cask mactex-no-gui`, Windows MiKTeX. Ask before running any `sudo` or system install command. Alternative with no local install: the official Docker image `manimcommunity/manim`.
2. **Copy the templates** into `<project>/scenes/<shot-id>/`: `templates/starter_scene.py` and `templates/beat_sync.py`. Set the theme constants to the style skill's palette.
3. **Block with a low-quality preview**: `manim -pql scene.py SceneName` (480p15, seconds to render). Fix layout in both aspects: `ASPECT=9:16 manim -pql ...`.
4. **Sync to narration**: replace fixed `run_time`s on story beats with `beats.play_at(self, "phrase", ...)` / `play_during`. Watch for `[beat_sync] late by` warnings and shorten the preceding animation.
5. **Approval gate (sample)**: render one representative shot at `-qh --fps 30` in both aspects (10-20 s), put it in `out/`, ask "Is this the look and motion for the maths shots?" Record in `brief.md` `## Decisions`.
6. **Final renders**: `manim -qh --fps 30 scene.py A B C` (1080p, 30 fps to match the edit); vertical with `ASPECT=9:16`. Collect from `media/videos/<file>/1080p30/` into `scenes/<id>/out/<id>-16x9.mp4` and `-9x16.mp4`.
7. **Hand off** to `video-assembly-render`.

## Method

### 1. Scene patterns

| Pattern | Base class | Use for | Key calls |
|---|---|---|---|
| Live diagram | `Scene` | a quantity changes and everything depending on it follows | `ValueTracker`, `always_redraw`, `add_updater`, `DecimalNumber` |
| Equation story | `Scene` | algebra steps, derivations | `MathTex` split into parts, `TransformMatchingTex`, `Indicate`, `Circumscribe` |
| Camera that reveals | `MovingCameraScene` | zoom into a detail, follow a path | `self.camera.frame.animate.scale(0.3).move_to(obj)`, `save_state` / `Restore` |
| 3D | `ThreeDScene` | surfaces, vectors in space | `set_camera_orientation(phi, theta)`, `begin_ambient_camera_rotation`, `add_fixed_in_frame_mobjects` for titles |
| Graph / network | `Scene` | algorithms on graphs | `Graph(vertices, edges, layout=...)`, `animate` on vertex colours |

### 2. Aspect and layout

- `beat_sync.aspect_setup()` reads `ASPECT`: 16:9 = 1920x1080, frame 14.22 x 8 units; 9:16 = 1080x1920, frame 8 x 14.22 units (width kept at 8 so font sizes stay legible).
- Lay out from `config.frame_width` / `config.frame_height`; never hard-code `7.1` or `4`. Stack vertically in 9:16 (`VGroup(...).arrange(DOWN)`), side by side in 16:9.
- Safe area in units: keep text within 88 % of width and between 13 % from top and 11 % from bottom (9:16 bottom 12 %).
- Font sizes (Text/MathTex `font_size`): titles 44-56, body 32-40, labels 24-30. Equations at 40-48 in 16:9, 36-42 in 9:16; split long equations onto two lines in 9:16.

### 3. Theme

Dark default (works with `3blue1brown-style`): background `#0E1116`, ink `#E9EDF2`, muted `#8C96A5`, primary `#58C4DD`, focus `#FFD166`, contrast `#EF6F6C`, result `#7BD389`. Rule: one colour per concept, kept for the whole video (if x is blue in scene 1 it is blue in scene 9). Set `config.background_color` and `Text.set_default(font=...)` once in the template.

### 4. Timing rules

- Default `run_time` 1.0-1.5 s for construction, 0.6-0.9 s for highlights, 1.2-2.0 s for equation morphs.
- One new idea per animation; `LaggedStart(..., lag_ratio=0.05-0.15)` for groups.
- Start motion 0.1-0.2 s before the word it illustrates (`lead=0.15` in `play_at`).
- After a key result, hold 0.8-1.5 s of stillness with a subtle `Indicate`; in this style stillness at the payoff is intended.
- `rate_func=smooth` (default) for most moves; `linear` only for constant-speed processes (a dot travelling a path at constant speed); `there_and_back` for pulses.

### 5. Voice sync (`templates/beat_sync.py`)

- `Beats.load(words_json, offset=..., scene_start=...)`: render each shot as its own Scene, rebased to the shot's start in the final timeline (`scene_start = shot.start`).
- `play_at(scene, "phrase", anim, run_time=...)` waits until the phrase starts; `play_during(scene, "phrase", anim)` stretches an animation over the phrase; `wait_until(scene, t)` and `hold_to_end(scene, shot_end)` keep the clip exactly as long as the shot.
- The helper warns when an animation overruns its cue (the scene is late); fix by shortening earlier `run_time`s, never by speeding the voice.

### 6. Quality, caching, speed

| Flag | Output | Use |
|---|---|---|
| `-ql` | 854x480 15 fps | blocking |
| `-qm` | 1280x720 30 fps | review |
| `-qh --fps 30` | 1920x1080 30 fps | final (matches edit fps) |
| `-qk` | 3840x2160 60 fps | only if the project delivers 4K |

- Manim caches each `play` as a partial movie by hash; unchanged animations re-render instantly. `--disable_caching` when updaters use external data that changed; `manim cfg write` or `--flush_cache` to clear.
- `-a` renders all scenes in a file; `-n 3,5` renders a range of animations for quick checks; `-s` saves the last frame as PNG (use it for gate stills).
- `--renderer=opengl` is faster for previews of 3D scenes but less stable for final export; finals with the default Cairo renderer.

## Quality checklist

- [ ] Every Manim shot rendered in each required aspect at 1080p 30 fps; clip duration equals shot length (`hold_to_end`).
- [ ] No `[beat_sync] late` warnings in the final render log.
- [ ] Colour-per-concept consistent across scenes.
- [ ] Text and equations inside the safe area in both aspects (check `-s` stills).
- [ ] Equations correct: every on-screen formula checked against `research/ledger.md` or the source derivation.
- [ ] No LaTeX error boxes or missing glyphs; fonts consistent with the style skill.

## Common mistakes

- `Transform` between unrelated equations: glyphs fly randomly. Split MathTex into matching parts and use `TransformMatchingTex`, or `FadeTransform` when nothing should match.
- Updaters left running into later animations (performance drops, objects jump). Call `clear_updaters()` or `remove` the redraw mobject when done.
- Hard-coded coordinates that only fit 16:9.
- Rendering at 60 fps (`-qh` default) while the edit is 30 fps; pass `--fps 30`.
- Reading `words.json` with absolute times in a scene that is rendered separately; rebase with `scene_start`.

## Troubleshooting

| Symptom | Fix |
|---|---|
| `pycairo` / `manimpango` build fails on pip install | System dev packages missing (Cairo, Pango, pkg-config). Install them, then reinstall in the venv. |
| `LaTeX error converting to dvi` / `latex not found` | Install LaTeX (see Workflow 1) or run with `USE_LATEX=0` and Text-based fallbacks. `manim checkhealth` reports what is missing. |
| Missing `standalone.cls` or fonts in TeX | Install `texlive-latex-extra` and `texlive-fonts-extra` (or the MiKTeX package on demand). |
| Text renders in a different font | Font not installed; `fc-list` to check; set `Text.set_default(font=...)` to an installed family. |
| Vertical render looks tiny | ASPECT not set before scene construction; call `aspect_setup()` at module import (the template does). |
| Changes not visible | Cache hit with external data; run with `--disable_caching`. |
| Slow 3D renders | Lower `resolution` on Surface to (24, 24) for previews; preview with `--renderer=opengl`. |

## Works with

- Receives from: `storyboard-shot-planning`, `3blue1brown-style`, `math-channel-playbook`, `neural-network-explainer-style`, `voiceover-direction` (words.json).
- Hands off to: `video-assembly-render` (clips), `video-quality-review` (stills and logs).
- Alternatives: `deterministic-canvas-engine` for non-LaTeX diagrams and browser-rendered scenes.

Details: `references/manim-patterns.md`. Example: `examples/derivative-shot.md`.

Note: the templates were syntax-checked and the beat-sync logic unit-tested without Manim; they were not render-tested in this library's build environment. Run `manim -pql templates/starter_scene.py TangentStory` once after installing.
