# Quality progress

Newest batch on top. What changed, how it was checked, what it still lacks. Findings are numbered in `QUALITY_AUDIT.md`.

## How to go on after a break
1. Read this file, `QUALITY_AUDIT.md`, `QUALITY_REMAINING.md`; `git log --oneline | head`.
2. `tools/reel.mjs` plays, films and measures the real game on a virtual clock. `tests/` is described in `art/README.md`.
3. Art is built from Microsoft Rocketbox avatars (MIT), see `art/README.md`. Voices come from OpenRouter, see `art/voice/`.
4. Work on the highest line of `QUALITY_REMAINING.md`.

## Batch 2: the camp, from the porch story to the candle
- **Porch story.** Her radio wakes up before Troy lies, the player decides who hears it, and it comes back later: at the woodpile, in the last note, in how Tess looks at her.
- **Boathouse.** She hides behind the canoes and one sees her face; her radio crackles and has to be turned down.
- **Door of cabin 5.** Opens as long as the button is held. The strain shows as a ring round the key, the hinge complains, too much of it and Ray stops snoring. He is really lying there.
- **Woodpile.** All three behind it with the rope in their hands. Pulled early, in time, too late or not at all: four different ways on, and all of them go on.
- **Payoff.** Panic in the lit windows, a pillow, four boys running, a raccoon in a team jacket walking past them, Ray with his yawn, Howard with his hand over his eyes.
- **Candle.** They come in laughing, stop one after the other. Nothing was added to the candle itself.
- **Thirteen sounds without words** (laughs, giggles, a gasp, breath, a yawn, a sigh), same voices as the lines.
- Body: hands can be placed against the body, a face or a thing while the rest goes on moving (`st.hands`, `st.reach`), gestures can run on top of walking, lying down.
- Checked: every scene filmed and looked at, desktop 16:9 and phone 390x844; `tests/night.mjs` now holds the door, answers the radio and pulls the rope, and plays as three people (`HOW=well|idle|skip`); all green, also through walls and bodies (`THROUGH=1`).
- Not checked: nobody has heard it. The new sounds were judged by a listening model.

## Batch 1: acting
- Direction for 163 camp lines: face, eyes, listeners, small habits for every person. The plan is played on the floor of Cabin 9.

## Batch 0: experience and audit
- Played title to candle in the rendered game, 25 scenes, contact sheets in `docs/quality/before/`.
- New tool `tools/reel.mjs`: virtual clock for game, CSS and sound, real key events, pictures, no connections to the outside.
- Fixed A1: pressing E on something that disappears by being used threw an error and skipped the rest of that frame (`main.js`).
