# Quality audit

Whole game played from the title to the candle as an ordinary player, in the rendered game, before reading any earlier report.
Evidence: contact sheets in `docs/quality/before/` and, for what has been changed, the same scene in `docs/quality/after/` (time in seconds is printed on every picture).

- **P0** broken, incoherent, or breaks the story · **P1** clearly awkward, weak or unfair · **P2** clear improvement · **P3** polish
- Status: `open` · `done` (changed **and** looked at in rendered pictures) · `measured` (checked by numbers only) · `kept` (looked at, deliberately left)

How it was played: a virtual clock (`tools/reel.mjs`) steps game, sound and CSS together, real key events go in, pictures come out. There is no graphics card and no loudspeaker here. So: pictures were looked at, frame rate on real hardware was **not** measured, and sound was never heard by me, only measured and judged by a listening model.

## The short version

What is good and stays: the writing, the plot and its restraint, voices, recorded body movement, feet that stay planted, the light, the stealth chapter, the whisper on the road, the candle.

What holds it back:
1. **Things happen where the camera is not.** Dad is behind Josie's head, the alley behind the fence cannot be seen, Josie's face is turned away in the moments that are about her.
2. **Physical actions are cut around.** Climbing, landing, getting up, taking the bike, getting on and off: the camera looks elsewhere.
3. **The player watches.** All seven campers introduce themselves, the raccoon is caught and the race is decided without anybody touching a key.
4. **At the camp the faces are asleep.** Every line of the first chapters has facial direction. The 156 lines of the camp have none at all. That is why the plan, the porch story and the payoff look like mannequins.
5. **Crowds stand.** Campers and the five boys in pyjamas are evenly spaced, arms hanging.
6. **Sixteen-year-olds with grown-up faces**, and boys who are all one height.
7. **No pause, no settings, no way back** to a chapter, and nobody tells the player that the game saves.

## Scene by scene

| # | Scene | What it is for | Verdict | Trailer shot? |
|---|---|---|---|---|
| 1 | Title | promise of a summer night | grey daylight, lettering over a bright window | no |
| 2 | Yard, free walk | home, boredom, Dad | rich to explore, nothing at stake | partly |
| 3 | Walkie call | hook: Tess has something | 45 s, one angle, back of a head | no |
| 4 | Swing, flashlight | first chill | good idea, light is not in the picture when she asks about it | nearly |
| 5 | Through the fence | the drive-in, somebody was there | shows a black tree | no |
| 6 | Dad asleep | what she risks | Dad is hidden behind Josie | no |
| 7 | Gate, bike | sneaking out | no sneaking: she never touches the bike | no |
| 8 | Ride, Birch Lane | freedom | pretty, 19 s of one key | yes |
| 9 | Pebbles | comedy | first throw always fails, without a reason the player can see | no |
| 10 | Window, roof, leap | who Tess is | best character scene; cropped, mirrored hands, landing hidden | nearly |
| 11 | Race | fun | Tess leaves the picture, outcome fixed | no |
| 12 | Mask, plan | Paige, the list, motive | mask excellent; then two identical close-ups traded for 30 s | mask yes |
| 13 | Dell | warning | best acting in the game; forehead cut off, white door behind him | nearly |
| 14 | County road | isolation, the whisper | excellent idea and pace; 15 s of her back | yes |
| 15 | Hill, log | the camp as a wonder | good view, three backs in a row | yes, without the backs |
| 16 | Surveillance | meet the cast | plays itself; campers stand in rows | no |
| 17 | Cabin 9 | hideout, Eli | warm, good; Zach a black cut-out; no reaction to the name | partly |
| 18 | The plan | comedy, energy | no energy in the faces | no |
| 19 | Five windows | stealth, who they are | the best play in the game; Josie's reactions are in the dark | nearly |
| 20 | The porch story | the emotional centre | choice comes after the lie was told; her face is not seen | no |
| 21 | Boathouse | secret | good dialogue, both seen from behind | nearly |
| 22 | The trail, the door | nerve | lovely idea; the door opens by itself | partly |
| 23 | Raccoon, rope | payoff set-up | rope pulls itself | yes |
| 24 | Five boys and a jacket | the laugh of the night | everybody stands still, laughers keep their mouths shut | should be |
| 25 | The candle | dread | right restraint; too dark to read the faces | yes |

## Findings

### Structure, logic, agency
| ID | P | Where | What is wrong | Evidence | What to do | Status |
|---|---|---|---|---|---|---|
| A1 | P0 | everywhere | Pressing E on Cabin 9, the canoes or Cabin 5 threw an error inside the frame: the list of things was emptied while the frame still used it | console, `main.js:70` | forget the thing that is gone | done |
| A2 | P0 | fence | the one clue of the chapter cannot be seen | `03` | new view through the gap, lean in, find the light with the eyes | open |
| A3 | P0 | surveillance | 7 of 7 introductions without any input (known 8) | `13` | the player searches and holds somebody in the frame; nothing happens alone | open |
| A4 | P0 | porch story | choice after the information; Tess answers something she cannot have heard (known 10) | `18` | radio first, choice before he says it, different reactions | done `after/18` |
| A5 | P1 | Dell | "I left our gate open" whatever the player did (known 5) | `ride.js toDell` | the gate is the player's; both versions written, the second one is worse for her | open |
| A6 | P1 | pebbles | scripted miss, stone and gutter not shown (known 6) | `06` | aim and strength are the player's; misses have a visible reason | open |
| A7 | P1 | yard | sneaking out has no sneaking; bike taken in a black screen | `05` | walk the bike past the glass door, quiet when slow | open |
| A8 | P1 | race 1, 2 | result fixed, Tess out of sight (known 3, 4) | `10` | a race that can be won or lost, she stays near; second one is not called a race | open |
| A9 | P1 | Dell | "got it out of you" without a reason why he doubts (known 7) | `14` | he sees what is missing: no tent | open |
| A10 | P1 | rope | success without input (known 12); pulled early costs nothing | `21` | ignoring it changes what happens | done `after/21` |
| A11 | P1 | door of cabin 5 | "open it slowly" opens by itself | `friday.js opens` | hold to open, too fast and the snoring stops | done `after/29` |
| A12 | P2 | radio choice | consequences end after one exchange (known 11) | | carries into the payoff and the last scene | done: woodpile talk, last note, Tess at the door |
| A13 | P2 | Cabin 9 | the name Eli gets no reaction | `17` | three faces, one look | open |
| A14 | P2 | stealth | after being seen: "Okay. He's gone." one second later | `q3` | lines wait for the situation | open |
| A15 | P2 | yard | running wakes Dad, and nothing follows | | consequence that can be recovered | open |

### Movement and acting
| ID | P | Where | What is wrong | Evidence | What to do | Status |
|---|---|---|---|---|---|---|
| B1 | P0 | camp, 156 lines | no facial direction, no listeners | `17` `18` `20` | direct every line, for speaker and listeners | done, 163 lines |
| B2 | P1 | payoff | five boys run out and then stand with hanging arms; Howard from behind | `22` | panic with bodies: hide behind each other, point, climb on the pile | done `after/22` |
| B3 | P1 | payoff | trio "laughs" with closed mouths | `22` | real laughing, each in their own way | done `after/22` |
| B4 | P1 | hill, campfire | rows, even gaps, same moment (known 9, 15) | `13` | groups with a centre, people who come and go | open |
| B5 | P1 | roof, window | mirrored palms-up, not connected to balance (known 2) | `07` `08` | one hand holds on, the other talks | open |
| B6 | P1 | leap | fall, landing, getting up hidden behind a cut | `09` | show it: legs, hips, hands, breath | open |
| B7 | P1 | bikes | getting on and off never shown | `05` `10` | push, stand astride, step off | open |
| B8 | P1 | porch story | Troy tells it standing to attention | `18` | he performs it, Mitch watches him and copies | done `after/18` |
| B9 | P2 | Cabin 9 porch | Zach's free arm sticks out sideways for a minute | `k5` | fix pose | open |
| B10 | P2 | road | Tess shows her radio with a broken wrist | `16` | new hold | open |
| B11 | P2 | last scene | three people stop in a line | `23` | stop one after the other, laughter dies at different moments | done `after/23` |

### Camera
| ID | P | Where | What is wrong | Evidence | What to do | Status |
|---|---|---|---|---|---|---|
| C1 | P1 | walkie call | face leaves the picture, no lead room, one angle | `01` `02` | staged call, several angles, push in, Dad in the window | open |
| C2 | P1 | Dad asleep | he cannot be seen | `04` | over her shoulder, then him | open |
| C3 | P1 | roof | Tess cropped by the bars (known 1) | `08` | headroom for somebody who stands above | open |
| C4 | P1 | Dell | forehead cut off, blown-out white door | `14` | pull back, curtain and dimmer glass | open |
| C5 | P1 | windows | "We used to share that sweater" on a dark profile | `19` | her face, lit by the window | done |
| C6 | P1 | everywhere | objective and hints stay on screen over films | `01` | hide while the bars are on | open |
| C7 | P2 | mask talk, plan | two framings traded for a whole scene | `11` `17` | sizes follow the feeling, two-shots, reactions | open |
| C8 | P2 | whisper | 15 s of her back | `16` | her face while the light comes | open |
| C9 | P2 | boathouse | both from behind | `20` | faces | done `after/20` |

### Characters and places
| ID | P | Where | What is wrong | Evidence | What to do | Status |
|---|---|---|---|---|---|---|
| D1 | P1 | all teenagers | adult faces | `25` `26` | younger proportions: eyes, jaw, nose, cheeks, head to body | open |
| D2 | P1 | boys | same height and build | `27` `28` | heights and builds | open |
| D3 | P2 | hair | caps without volume (Dex, Gus, Ray, Kim) | `25` `26` | volume, hairline | open |
| E1 | P1 | title, town | grey overcast day instead of a summer night | `title`, `after/30_town_light` | three painted skies for 9:52, 10:15 and 10:40; the measured light is split into sky and lamps and follows the hour; stars | **done** (seen on desktop and phone: title, yard, Birch Lane, ride, Dell's corner) |
| E2 | P2 | lake | hard floating stripes | `20` | real small waves, moon path | open |
| E3 | P2 | pines, log | black cut-outs in front of the lens | `12` | shape them with rim light | open |
| E4 | P2 | Cabin 9 | Zach black against the wall | `17` | light | open |
| E5 | P2 | carving | looks printed, not carved | | depth | open |
| E6 | P2 | road | bikes washed out by their own lamps | `16` | lamp light | open |

### Interface and sound
| ID | P | Where | What is wrong | Evidence | What to do | Status |
|---|---|---|---|---|---|---|
| F1 | P1 | everywhere | no pause, no settings, no chapters, saving is silent (known 16) | | pause menu with chapters, sound, text, look speed | open |
| F2 | P2 | title | "where the new part begins" is a note to testers | | chapters instead | open |
| F3 | P2 | phone | handwriting small (known 14) | `24` | bigger, plain face for anything that must be read | open |
| F4 | P2 | intro | 5 s black, call 5.5 s after control | `01` | breathe first | open |
| G1 | P2 | sound | never looked at yet | | measure loudness, masking, missing sounds | open |

### Found while working
| ID | P | Where | What is wrong | What to do | Status |
|---|---|---|---|---|---|
| H1 | P1 | cabin 5 | nobody was asleep in the room she sneaks into, one only heard him | Ray lies in a bunk, under a blanket; his legs lie too, they no longer stand | done `after/29` |
| H2 | P1 | rope | ended in the air when nobody held it, and was tied to the door frame instead of the door | follows the knob, falls down behind the wood | done `after/21` |
| H3 | P1 | payoff | the picture cut off three heads while it followed the raccoon | opens up as he passes them | done `after/22` |
| H4 | P2 | phone | the round button covered the name of whoever spoke; boys ran through a tiny strip of the picture | button moves up, camera follows them | done |
| H5 | P2 | cabin 5 | the third marshmallow fell out of the air two metres away from her | she throws it | done |
| H6 | P2 | cabins | clothes on the floor look like hides; logs of the woodpile are black sticks | model them | open |

## The sixteen known problems
1 C3 · 2 B5 · 3 A8 · 4 A8 · 5 A5 · 6 A6 · 7 A9 · 8 A3 · 9 B4 · 10 A4 · 11 A12 · 12 A10 · 13 A14 and the stealth light · 14 F3 · 15 B4 · 16 F1
