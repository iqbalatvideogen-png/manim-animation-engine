# Manim Animation Engine

> Manim Community setup, scene patterns, camera, LaTeX, voice sync and rendering for math/technical animation.

Part of the **[AI Video Production Skills](https://github.com/iqbalatvideogen-png/AI-Video-Production-Skills)** library (Engines (technical)). Version 1.2.0.

Sets up and drives Manim Community (v0.18+) for mathematical and technical animation: installation with its system dependencies (FFmpeg, Cairo, Pango, optional LaTeX), scene patterns (Scene, MovingCameraScene, ThreeDScene), ValueTracker and always_redraw for live-updating diagrams, TransformMatchingTex equation morphs, theme and colour config, native 16:9 and 9:16 output, syncing animations to narration word timings (words.json) with a beat-sync helper, quality flags, caching and batch rendering. Use when the user says "Manim", "manim scene", "animate this equation", "3Blue1Brown-style animation", "math animation in Python", "LaTeX animation", "graph that updates", "render Manim vertical", or when a maths, algorithm or physics shot needs precise geometry and equation transforms rather than Canvas2D.

## Install

Claude Code (personal skills folder):

```bash
git clone https://github.com/iqbalatvideogen-png/manim-animation-engine.git ~/.claude/skills/manim-animation-engine
```

Project-only install: clone into `<your-project>/.claude/skills/manim-animation-engine` instead.

Claude.ai / Claude Desktop: download this repo as a ZIP and upload it under Settings → Capabilities → Skills.

Check: start Claude Code and ask *"What skills do you have for video?"*. `manim-animation-engine` should be listed.

## Use

Just describe what you want; Claude loads the skill when the request matches. You can also name it:

```text
Use the manim-animation-engine skill to ...
```

For the full idea-to-video pipeline, also install `video-explainer`, which routes between all skills in the library.

## What's inside

```text
SKILL.md
VERSION
examples/
  derivative-shot.md
references/
  manim-patterns.md
templates/
  beat_sync.py
  starter_scene.py
```

## Requirements

See the *Inputs* and *Workflow* sections of [SKILL.md](SKILL.md). Typical tools: Python 3.10+, Node 18+, FFmpeg, Playwright (Chromium) for code-rendered styles. Narration uses your own recorded voice or ElevenLabs (API key in the `ELEVENLABS_API_KEY` environment variable, never in chat).

## Credits

Original skill. Technique research drew on the MIT-licensed [DoorlessAI explainer-video](https://github.com/doorlessai/explainer-video) and [stickman-video-director](https://github.com/doorlessai/stickman-video-director) projects; no code or text was copied from them.

## License

MIT. See [LICENSE](LICENSE).
