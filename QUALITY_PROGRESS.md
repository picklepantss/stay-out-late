# Quality progress

Newest batch on top. What changed, how it was checked, what it still lacks. Findings are numbered in `QUALITY_AUDIT.md`.

## How to go on after a break
1. Read this file, `QUALITY_AUDIT.md`, `QUALITY_REMAINING.md`; `git log --oneline | head`.
2. `tools/reel.mjs` plays, films and measures the real game on a virtual clock. `tests/` is described in `art/README.md`.
3. Art is built from Microsoft Rocketbox avatars (MIT), see `art/README.md`. Voices come from OpenRouter, see `art/voice/`.
4. Work on the highest line of `QUALITY_REMAINING.md`.

## Batch 0: experience and audit
- Played title to candle in the rendered game, 25 scenes, contact sheets in `docs/quality/before/`.
- New tool `tools/reel.mjs`: virtual clock for game, CSS and sound, real key events, pictures, no connections to the outside.
- Fixed A1: pressing E on something that disappears by being used threw an error and skipped the rest of that frame (`main.js`).
