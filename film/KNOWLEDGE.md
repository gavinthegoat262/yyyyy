# What we know about making these films

Read this first in a new chat. It is everything learned over the first films: how the pipeline works, what makes a shot look like the show, and what wasted time.

## The brief
- Short, silent, landscape 1080p films; sound is added afterwards. Style: the look of the *Invincible* TV show with anime energy, always with ORIGINAL characters, never copies of a franchise's characters or logos.
- Real meadow and sea cliffs, sunny; NO TREES; no gore; visible damage building up through a fight; mean, intimidating faces; simple bold designs over busy ones; weight and speed.
- A look-dev frame before any big render, and again when the look changes.

## Films so far
| Film | Where | State |
|---|---|---|
| Mech fight, CINDER beats ARGENT, 33.5 s | `film/mech/` | Finished as `mech_fight_final.mp4`. Last grade 5/10 FAIL (before that 4/10); fixes made after that grade were not graded again |
| Human test fight, 13.7 s | `film/human/` | Finished as v31. An earlier cut (v30) graded 6.5 and 6, FAIL |
| First flat 2D/JS attempts | `film/*.js`, `film/bg*.py` | Superseded, do not build on them |

Videos are not in git (`film/out/` is ignored).

## Setting up a new container
Everything outside git is lost with the container. From the repo:
```
film/tools/setup.sh            # Blender as a python module, body model, recorded motion (about half a minute)
film/tools/paint.sh            # paint the seven backgrounds (about 10-12 min for all); run it in the background
```
Work files go to `/home/user/anim` (change with `ANIM=`). `. film/tools/env.sh` sets the paths and `py`.
- `test_frames.sh OUT ACT "shot:f,f shot:f" ["more"]` renders single frames and a sheet to `$S/mech/OUT.png` (the first word in the quotes is the shot name). `W=2880` for final quality.
- `cut.sh NAME` renders a whole draft (about 9 min for 800 frames), `cut.sh NAME 2880` the final (about 23 min). It works on a frozen copy, so editing can go on. Run it in the background.
- `sheet.py FRAMESDIR out.png FROM TO STEP COLUMNS` lays out a rendered cut for viewing.
- No GPU: 4 cores. Never run more than 4 render processes. New recordings: `setup.sh 02_05 144_01`.
- `film/human/` was built with the same method but was not re-tested with these tools.

## How the pipeline works
1. **Motion:** recorded human motion (CMU library, `.bvh`) retimed to film speed and layered with hand-made curves: `keys.py` (`Take`, `Blend`, `Over`, `Low`, `Steps`, `Loose`, `Ground`, `Act` for fully keyed poses with springs), `moves.py`, `play.py`.
2. **Bodies:** `mech.py` hangs rigid armour parts on that skeleton; `atlas_a.py` and `atlas_b.py` are the two designs. The human film uses the MakeHuman body.
3. **Data render:** Blender Cycles at 1 sample gives normals, part ids, depth and shadow. No Blender lighting or materials are used for the look.
4. **Ink:** `inkm.py` turns that into cel drawing: hard two-tone shapes, glare bands on steel, thin uneven lines, soot, scratches, glow.
5. **Place:** `plates.py` paints huge layered backgrounds (sky, far, near) in code. `film.py` greys and softens them behind the fighters.
6. **Effects:** `fxm.py` draws 2D sparks, flashes, dirt, dust, smoke, water.
7. **Shot:** `film.py` puts it together: `Shot(...)`, cameras, hit pauses, slow motion, black/white impact frames, one print grade over everything. Characters on twos (on ones through a blow), camera on ones.

`film/mech/ACTS.md` explains how to write an act, `STORY.md` the story and damage levels.

## What makes it look like the show
- **"PowerPoint" means framing and pasted-on layers.** Two small whole figures side-on in a flat field is clip art on a slide. Fill and crop the frame, overlap the fighters, put one close and one far, low lens, roll 5-12 degrees, action towards the lens. At most one wide shot per act.
- Everything must share one light: ground shadows, haze and bounce on the legs, sky wrapping the edges, softer greyer backgrounds, one grade and light grain over all. Thin lines: thick outlines read as sticker borders.
- **"Rigid" or "cement" means nothing reacts.** The one who is hit must snap from the hit point outwards (head or torso first, arms last), be moved by the blow, and stagger. The fist touches for 1-2 drawings, follows through, then pulls BACK. A parked arm or a held pose reads as dead at once.
- Hips lead, then chest, arms, hands; overshoot and settle; big wind-ups that change the whole silhouette on every drawing. Falling bodies must tumble (about 15 degrees a frame), limbs dragging.
- Pacing: shots of 4-130 frames, very uneven (middle value 12-19). No squash and stretch on hits. Hit pauses of 1-3 frames. One big slow-drift moment with hanging debris.
- Hit flashes: 1-3 frames, never the same shape twice, small enough to show the contact. Sparks and flying pieces carry the rest. No drawn circles for shockwaves.
- Loose pieces should be small, spin fast and leave. A big slow chunk looks like an umbrella.
- Smoke: overlapping puffs of uneven size that grow with age. Evenly spaced dots look like beads.
- Faces: narrow slanted eyes under a heavy brow, plain mechanical mouth. A coloured nose or jagged glowing mouth turns goofy. Check that a guard fist does not hide the face.
- Dark characters need lifted mid-tones, one hard shadow shape per part, the far limb darker.
- Close-ups of ground, cliffs and sea need the painted plates. Cliffs drawn flat in code look like cardboard.

## Known weak points
- The mechs still read as 3D models in some shots, mostly CINDER's big flat plates.
- `3_heel` still uses a cliff drawn in code; the opening hill barely moves; flashes still look related.
- The film has only been checked as stills and sheets. It has not been judged in motion.

## How to work
- Order that worked: story and pacing, one look-dev frame, designs, rough of the whole film early, then fix the worst shots, grade, fix, final. Get a full rough cut as soon as possible: single test frames hid the biggest problems (framing, dead motion).
- Look at a sheet of every 2nd frame for motion and every 7th-9th frame for the whole film.
- Give the grader sheets, not the video; ask for scores plus the worst faults with shot, frame and one concrete fix; cap the number of images.
- After changing contacts, sizes or cameras, re-check hands on targets, feet on the ground, faces visible, nothing cut off by accident (`CUT` in the log).
- Commit and push often. Never commit downloaded footage, the motion library or the body model.
