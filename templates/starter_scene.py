"""starter_scene.py - Manim Community v0.18+ starter: theme, both aspects, three scene patterns, voice sync.

Render (from this folder):
    manim -pql starter_scene.py TangentStory                      # quick 480p15 preview
    manim -qh  starter_scene.py TangentStory                      # 1080p60 final
    ASPECT=9:16 manim -qh starter_scene.py TangentStory           # vertical 1080x1920
    manim -qh --fps 30 starter_scene.py ZoomDetail ScaleIn3D      # several scenes, 30 fps for the edit
    USE_LATEX=0 manim -pql starter_scene.py TangentStory           # no LaTeX installed: Text fallbacks

Scenes
    TangentStory  Scene + ValueTracker + always_redraw + TransformMatchingTex, synced to words.json if present
    ZoomDetail    MovingCameraScene: frame.animate zoom to a detail and back
    ScaleIn3D     ThreeDScene: surface, ambient camera rotation, fixed-in-frame title
"""
from __future__ import annotations

import os
from pathlib import Path

import numpy as np
from manim import *  # noqa: F401,F403  (Manim convention)

from beat_sync import Beats, aspect_setup

ASPECT = aspect_setup()  # must run before scenes are built
PORTRAIT = ASPECT == "9:16"
USE_LATEX = os.environ.get("USE_LATEX", "1") != "0"

# ---------------- theme ----------------
BG = "#0E1116"
INK = "#E9EDF2"
MUTED = "#8C96A5"
BLUE = "#58C4DD"     # primary object
YELLOW = "#FFD166"   # the thing to look at now
RED = "#EF6F6C"      # error / contrast
GREEN = "#7BD389"    # result
config.background_color = BG
Text.set_default(font="DejaVu Sans", color=INK)
if USE_LATEX:
    MathTex.set_default(color=INK)

WORDS = Path(__file__).resolve().parents[2] / "voice" / "words.json"  # <project>/scenes/<name>/ -> <project>/voice


def eq(*parts, **kw):
    """MathTex when LaTeX is available, else a Text stand-in with the same part structure."""
    if USE_LATEX:
        return MathTex(*parts, **kw)
    return VGroup(*[Text(p.replace("\\", "").replace("{", "").replace("}", ""), font_size=40) for p in parts]).arrange(RIGHT, buff=0.15)


def safe_top() -> float:
    """y coordinate of the top of the text safe area (keeps titles clear of platform UI)."""
    return config.frame_height / 2 - (0.13 if not PORTRAIT else 0.10) * config.frame_height


class TangentStory(Scene):
    """A derivative built from a secant: the slope label updates continuously as h shrinks."""

    def construct(self):
        beats = Beats.load(WORDS) if WORDS.exists() else None

        # --- layout adapts to aspect: axes width follows frame width ---
        w = config.frame_width * (0.80 if not PORTRAIT else 0.88)
        axes = Axes(x_range=[-1, 4, 1], y_range=[-1, 9, 2], x_length=w, y_length=w * 0.55,
                    axis_config={"color": MUTED, "stroke_width": 2, "include_ticks": False})
        axes.shift(DOWN * (0.4 if not PORTRAIT else 1.2))
        f = lambda x: 0.5 * x**2 + 0.5
        graph = axes.plot(f, x_range=[-0.8, 3.6], color=BLUE, stroke_width=5)
        title = Text("Slope at a single point", font_size=44 if not PORTRAIT else 40).move_to(UP * safe_top())

        x0 = 1.5
        h = ValueTracker(1.6)
        dot0 = Dot(axes.c2p(x0, f(x0)), color=YELLOW, radius=0.08)
        dot1 = always_redraw(lambda: Dot(axes.c2p(x0 + h.get_value(), f(x0 + h.get_value())), color=INK, radius=0.07))

        def secant():
            x1 = x0 + h.get_value()
            m = (f(x1) - f(x0)) / (x1 - x0)
            xs = np.array([x0 - 1.2, x1 + 1.0])
            return Line(axes.c2p(xs[0], f(x0) + m * (xs[0] - x0)), axes.c2p(xs[1], f(x0) + m * (xs[1] - x0)),
                        color=YELLOW, stroke_width=4)

        line = always_redraw(secant)
        slope = always_redraw(lambda: DecimalNumber((f(x0 + h.get_value()) - f(x0)) / h.get_value(),
                                                    num_decimal_places=2, font_size=40, color=YELLOW)
                              .next_to(axes, UP, buff=0.2).align_to(axes, RIGHT))
        slope_lbl = Text("slope", font_size=30, color=MUTED).next_to(slope, LEFT, buff=0.2)

        # --- act 1: establish ---
        self.play(FadeIn(title, shift=DOWN * 0.2), run_time=0.8)
        self.play(Create(axes), Create(graph), run_time=1.6)
        self.play(FadeIn(dot0, scale=0.5), FadeIn(dot1), Create(line), FadeIn(slope), FadeIn(slope_lbl), run_time=1.0)

        # --- act 2: the move that explains (h -> 0), synced to narration when available ---
        shrink = h.animate.set_value(0.02)
        if beats:
            try:
                beats.play_during(self, "closer and closer", shrink, rate_func=smooth)
            except KeyError:
                self.play(shrink, run_time=3.0, rate_func=smooth)
        else:
            self.play(shrink, run_time=3.0, rate_func=smooth)
        self.play(Indicate(slope, color=GREEN, scale_factor=1.15), run_time=0.8)

        # --- act 3: name it; equation morphs part-by-part ---
        e1 = eq(r"\frac{f(x+h)-f(x)}{h}", font_size=46 if not PORTRAIT else 40)
        e2 = eq(r"f'(x)", "=", r"\lim_{h\to 0}", r"\frac{f(x+h)-f(x)}{h}", font_size=46 if not PORTRAIT else 40)
        e1.next_to(title, DOWN, buff=0.35)
        e2.move_to(e1)
        self.play(Write(e1), run_time=1.2)
        if USE_LATEX:
            self.play(TransformMatchingTex(e1, e2), run_time=1.4)
        else:
            self.play(TransformMatchingShapes(e1, e2), run_time=1.4)
        self.wait(1.0)


class ZoomDetail(MovingCameraScene):
    """Camera that reveals: wide context, push to the detail that matters, pull back."""

    def construct(self):
        grid = VGroup(*[Square(0.5, stroke_color=MUTED, stroke_width=1.5) for _ in range(96)])
        grid.arrange_in_grid(rows=8, cols=12, buff=0.06)
        if PORTRAIT:
            grid.arrange_in_grid(rows=12, cols=8, buff=0.06)
        odd = grid[37]
        odd.set_fill(YELLOW, 0.9).set_stroke(YELLOW)
        label = Text("one cell is different", font_size=26, color=YELLOW).next_to(odd, DOWN, buff=0.15)
        self.play(LaggedStart(*[FadeIn(s, scale=0.6) for s in grid], lag_ratio=0.01), run_time=1.5)
        self.camera.frame.save_state()
        self.play(self.camera.frame.animate.scale(0.25).move_to(odd), run_time=1.6, rate_func=smooth)
        self.play(FadeIn(label, shift=UP * 0.1), run_time=0.5)
        self.wait(1.0)
        self.play(Restore(self.camera.frame), FadeOut(label), run_time=1.4, rate_func=smooth)
        self.wait(0.5)


class ScaleIn3D(ThreeDScene):
    """A surface with slow ambient rotation; the title stays fixed to the screen."""

    def construct(self):
        self.set_camera_orientation(phi=65 * DEGREES, theta=-50 * DEGREES, zoom=0.9 if not PORTRAIT else 0.7)
        axes = ThreeDAxes(x_range=[-3, 3], y_range=[-3, 3], z_range=[-1, 2], x_length=6, y_length=6, z_length=3)
        surf = Surface(lambda u, v: axes.c2p(u, v, 0.9 * np.exp(-(u**2 + v**2) / 2)),
                       u_range=[-3, 3], v_range=[-3, 3], resolution=(32, 32))
        surf.set_style(fill_opacity=0.85, stroke_width=0.4, stroke_color=BG)
        surf.set_fill_by_checkerboard(BLUE, "#3A8FA6", opacity=0.85)
        title = Text("A bump in two variables", font_size=40).to_edge(UP)
        self.add_fixed_in_frame_mobjects(title)
        self.play(FadeIn(title), Create(axes), run_time=1.2)
        self.play(Create(surf), run_time=2.0)
        self.begin_ambient_camera_rotation(rate=0.18)
        self.wait(4.0)
        self.stop_ambient_camera_rotation()
