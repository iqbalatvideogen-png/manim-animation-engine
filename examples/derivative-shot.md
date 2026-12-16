# Worked example: one synced Manim shot in both aspects

## Request

> "For my calculus Short I need the bit where the secant line turns into the tangent. The narration says: 'Pick a second point. Now slide it closer and closer. The slope stops changing: that number is the derivative.' Vertical and horizontal please."

## Shot row (from `storyboard/shots.json`)

```json
{"id": "S05", "beat": "B04", "start": 21.4, "end": 30.2,
 "visual": "parabola, fixed yellow point, second point slides in, secant -> tangent, live slope value",
 "camera": "static wide; equation appears top", "text_on_screen": "slope 1.50", "style_skill": "3blue1brown-style"}
```

## Plan the skill produces

| Narration cue (words.json) | Scene time | Animation | run_time |
|---|---|---|---|
| (shot start) | 0.0 | axes + graph `Create` | 1.4 |
| "Pick a second point" | 1.6 | `FadeIn(dot1)`, `Create(secant)` | 0.8 |
| "closer and closer" | 3.2-4.6 | `h.animate.set_value(0.02)` via `play_during` (stretched to the phrase, then continues 1.2 s) | 2.6 |
| "stops changing" | 5.9 | `Indicate(slope, color=GREEN)` | 0.8 |
| "derivative" | 7.4 | `Write(f'(x) = ...)` with `TransformMatchingTex` from the difference quotient | 1.2 |
| (shot end) | 8.8 | `hold_to_end` | - |

Layout: 16:9 axes width 80 % of frame, equation above right; 9:16 axes width 88 %, axes shifted down 1.2 units, equation split in two lines at font size 40.

## Commands

```
cd scenes/S05
manim -pql shot.py S05                                   # blocking preview
ASPECT=9:16 manim -pql shot.py S05
manim -qh --fps 30 shot.py S05 && ASPECT=9:16 manim -qh --fps 30 shot.py S05
manim -qh --fps 30 -s shot.py S05                       # last-frame still for review
```

Rendered files move to `scenes/S05/out/S05-16x9.mp4` and `S05-9x16.mp4` (8.8 s each, 264 frames), ready for `video-assembly-render`.

## Gate message

> Sample shot S05 is ready in both aspects (8.8 s). The slide starts on "closer and closer" and the slope locks on "stops changing". Is this the look and motion for the maths shots?
