# Manim patterns reference (Manim Community v0.18+)

Check the installed version (`manim --version`) and the current docs if an API below raises an error; small renames happen between minor versions.

## Live-updating diagram

```python
k = ValueTracker(1.0)
curve = always_redraw(lambda: axes.plot(lambda x: k.get_value() * x**2, color=BLUE))
label = always_redraw(lambda: MathTex(f"k={k.get_value():.1f}").next_to(curve, UR))
self.add(curve, label)
self.play(k.animate.set_value(3), run_time=2)
```

Cheaper alternative for one property: `dot.add_updater(lambda m: m.move_to(axes.c2p(x.get_value(), f(x.get_value()))))`. Remove with `dot.clear_updaters()` when the beat ends.

## Equation morph by parts

```python
a = MathTex("a^2", "+", "b^2", "=", "c^2")
b = MathTex("c^2", "=", "a^2", "+", "b^2")
self.play(TransformMatchingTex(a, b))
```

Use `{{ }}` grouping inside one string to isolate parts: `MathTex("{{a}}^2 + {{b}}^2")`. Colour parts with `set_color_by_tex("a", BLUE)`, or `tex_to_color_map` at creation.

## Highlight vocabulary

| Intent | Animation | run_time |
|---|---|---|
| "look here" | `Indicate(m, color=YELLOW)` | 0.6-0.8 |
| "this whole thing" | `Circumscribe(m, color=YELLOW)` | 0.8-1.0 |
| "this replaces that" | `ReplacementTransform(a, b)` | 1.0-1.4 |
| "it came from here" | `TransformFromCopy(src, dst)` | 1.0-1.4 |
| "trace the path" | `MoveAlongPath(dot, path)` + `TracedPath` | 1.5-3 |
| "remove" | `FadeOut(m, shift=DOWN*0.2)` | 0.4-0.6 |

## Camera moves

```python
class Detail(MovingCameraScene):
    def construct(self):
        self.camera.frame.save_state()
        self.play(self.camera.frame.animate.scale(0.35).move_to(target), run_time=1.5)
        self.play(Restore(self.camera.frame), run_time=1.2)
```

Keep zoom factors between 0.25 and 1; follow a moving object with `self.camera.frame.add_updater(lambda f: f.move_to(dot))` and remove the updater afterwards.

## 3D

```python
class S(ThreeDScene):
    def construct(self):
        self.set_camera_orientation(phi=65*DEGREES, theta=-45*DEGREES)
        self.add_fixed_in_frame_mobjects(title)   # titles stay flat on screen
        self.move_camera(phi=50*DEGREES, theta=20*DEGREES, run_time=3)
        self.begin_ambient_camera_rotation(rate=0.15); self.wait(4); self.stop_ambient_camera_rotation()
```

## Config file instead of flags (`manim.cfg` next to the scene)

```
[CLI]
background_color = #0E1116
frame_rate = 30
pixel_width = 1920
pixel_height = 1080
```

Environment-driven aspect (template default) overrides this at import time.

## Splitting a video into shot scenes

One Scene class per storyboard shot, named by shot id (`class S07_LimitDefinition(Scene)`). Render all with `manim -qh --fps 30 -a shots.py`. Each output file maps 1:1 to an edit-list clip, which keeps re-renders local: fixing S07 never touches S08.

## Voice sync recipe

```python
from beat_sync import Beats, aspect_setup
aspect_setup()
SHOT_START = 42.0     # from shots.json
SHOT_END = 49.5

class S07(Scene):
    def construct(self):
        b = Beats.load("../../voice/words.json", scene_start=SHOT_START)
        self.add(axes)
        b.play_at(self, "as h shrinks", h.animate.set_value(0.01), run_time=2.5, lead=0.15)
        b.play_during(self, "the slope settles", Indicate(slope))
        b.hold_to_end(self, SHOT_END - SHOT_START)
```
