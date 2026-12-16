"""beat_sync.py - align Manim animations to narration timings (voice/words.json, storyboard/shots.json).

Manim Community v0.18+. Put this file next to your scene file and import it.

    from beat_sync import Beats, aspect_setup
    aspect_setup()                       # reads ASPECT env var: 16:9 (default) or 9:16

    class Intro(Scene):
        def construct(self):
            beats = Beats.load("../../voice/words.json", offset=0.0)
            title = Text("Why queues grow")
            beats.play_at(self, "queues", Write(title), run_time=1.2)    # starts when "queues" is spoken
            beats.wait_until(self, beats.end_of("faster.") + 0.4)         # hold until after a phrase

The scene clock is the total time already rendered (animations + waits) in this Scene.
Beats keeps its own cursor in sync with that clock, so if an animation runs long it reports
the drift instead of silently shifting every later cue.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

_PUNCT = re.compile(r"[^\w'-]+", re.UNICODE)


def _norm(word: str) -> str:
    return _PUNCT.sub("", word.lower())


def aspect_setup(aspect: str | None = None, frame_height_16x9: float = 8.0) -> str:
    """Configure Manim for 16:9 (1920x1080) or 9:16 (1080x1920).

    9:16 keeps the frame WIDTH at the 16:9 frame height (8 units) so text sizes written for
    landscape stay legible; frame_height becomes 8 * 16/9 = 14.22 units. Layout code should read
    config.frame_width / config.frame_height instead of hard-coding +-7.1 / +-4.
    Call it at import time, before any Scene is constructed.
    """
    from manim import config

    aspect = (aspect or os.environ.get("ASPECT", "16:9")).replace("x", ":")
    if aspect == "9:16":
        config.pixel_width, config.pixel_height = 1080, 1920
        config.frame_width = frame_height_16x9
        config.frame_height = frame_height_16x9 * 16 / 9
    else:
        config.pixel_width, config.pixel_height = 1920, 1080
        config.frame_height = frame_height_16x9
        config.frame_width = frame_height_16x9 * 16 / 9
    return aspect


class Beats:
    """Word and beat timings with helpers to place animations on the narration clock."""

    def __init__(self, words: list[dict], shots: list[dict] | None = None, offset: float = 0.0,
                 tolerance: float = 0.12):
        self.words = [{"w": w["w"], "n": _norm(w["w"]), "s": float(w["s"]) + offset, "e": float(w["e"]) + offset}
                      for w in words]
        self.shots = shots or []
        self.offset = offset
        self.tolerance = tolerance  # seconds of drift tolerated before a warning
        self._search_from = 0

    # ---------- loading ----------
    @classmethod
    def load(cls, words_json: str | Path, shots_json: str | Path | None = None, offset: float = 0.0,
             scene_start: float | None = None) -> "Beats":
        """offset shifts all times (e.g. narration starts 0.3 s into the video).
        scene_start rebases times for one scene file rendered separately: a scene that starts at
        t=42.0 in the final timeline should pass scene_start=42.0 so its clock starts at 0."""
        words = json.loads(Path(words_json).read_text(encoding="utf-8"))
        if isinstance(words, dict):
            words = words.get("words", [])
        shots = json.loads(Path(shots_json).read_text(encoding="utf-8")) if shots_json else None
        if scene_start is not None:
            offset -= scene_start
        return cls(words, shots, offset)

    # ---------- lookups ----------
    def find(self, phrase: str, after: float | None = None) -> tuple[int, int]:
        """Index range [i, j) of the next occurrence of phrase (case and punctuation insensitive)."""
        target = [_norm(p) for p in phrase.split() if _norm(p)]
        if not target:
            raise ValueError("empty phrase")
        start = 0
        if after is not None:
            start = next((k for k, w in enumerate(self.words) if w["s"] >= after), len(self.words))
        else:
            start = self._search_from
        for i in range(start, len(self.words) - len(target) + 1):
            if all(self.words[i + k]["n"] == target[k] for k in range(len(target))):
                return i, i + len(target)
        raise KeyError(f"phrase not found after word {start}: {phrase!r}")

    def start_of(self, phrase: str, after: float | None = None) -> float:
        i, j = self.find(phrase, after)
        self._search_from = j
        return self.words[i]["s"]

    def end_of(self, phrase: str, after: float | None = None) -> float:
        i, j = self.find(phrase, after)
        self._search_from = j
        return self.words[j - 1]["e"]

    def shot(self, shot_id: str) -> dict:
        """A shot from storyboard/shots.json with start/end shifted by the same offset."""
        for s in self.shots:
            if s.get("id") == shot_id:
                return {**s, "start": float(s["start"]) + self.offset, "end": float(s["end"]) + self.offset}
        raise KeyError(shot_id)

    # ---------- scene clock ----------
    @staticmethod
    def now(scene) -> float:
        t = getattr(scene, "time", None)
        if t is None:
            t = scene.renderer.time
        return float(t)

    def wait_until(self, scene, t: float, min_wait: float = 1 / 60):
        """Wait until scene time t. If the scene is already past t, warn (drift) and continue."""
        dt = t - self.now(scene)
        if dt >= min_wait:
            scene.wait(dt)
        elif dt < -self.tolerance:
            print(f"[beat_sync] late by {-dt:.2f}s at t={self.now(scene):.2f}s (target {t:.2f}s): "
                  f"shorten the previous run_time", file=sys.stderr)

    def play_at(self, scene, cue, *animations, run_time: float | None = None, lead: float = 0.0, **kw):
        """Start animations at a cue: a phrase (str, spoken start) or a time (float). lead > 0 starts early
        (anticipation reads better: motion that begins 0.1-0.2 s before the word feels in sync)."""
        t = self.start_of(cue) if isinstance(cue, str) else float(cue)
        self.wait_until(scene, t - lead)
        if run_time is not None:
            kw["run_time"] = run_time
        scene.play(*animations, **kw)

    def play_during(self, scene, phrase: str, *animations, **kw):
        """Stretch animations to last exactly while phrase is spoken."""
        i, j = self.find(phrase)
        self._search_from = j
        s, e = self.words[i]["s"], self.words[j - 1]["e"]
        self.wait_until(scene, s)
        scene.play(*animations, run_time=max(0.2, e - s), **kw)

    def hold_to_end(self, scene, end_time: float):
        """Wait until the scene's planned end (shot end) so the clip length matches the edit."""
        self.wait_until(scene, end_time)
