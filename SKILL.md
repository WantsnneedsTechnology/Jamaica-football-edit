---
name: "jamaica-football-edit"
description: Edit Jamaican schoolboy football highlights telestrator-style - goal name cards, big player names, filled rings, body highlights, run and ball trails, funny moments, frame-accurate review. Use for any football edit.
---

# Jamaica football edit

Turn a highlights video of a Jamaican schoolboy match into a TV-analysis edit: play, freeze, draw on the real picture, play on. Output is in English.

Reference for explanations and the repo's timeline: `references/explainers.md`.

Style source: https://github.com/lemomo-ai/lemo-opuscar (`styles/telestrator/STYLE.md`, plus `TECHNIQUE.md` for the review loop). Demo page: https://lemomo-ai.github.io/lemo-opuscar/styles/telestrator/ . The repo has some Chinese text; translate anything used on screen. Clone it and read those files before a new edit. A summary is in `references/telestrator-style.md`.

If Shawon supplies a motion-graphics skill or reference videos, read them first. They override the drawing and animation style here; the rules on accuracy and review still apply.

Take initiative, and tell him early about problems you find (no audio, stutter, browser or private info on screen).

## MOST IMPORTANT LESSON (2026-12-13, said twice): EDIT THE FIRST SHOWING OF EVERY GOAL

The raw clip of a goal must never play clean. Shawon's complaint after the last edit: the first scene of a goal (for example Marks' long shot) played raw and the graphics only appeared in the replays. Before rendering, write for EACH goal a list of the edits on its FIRST showing (build-up included). If a goal's first showing has none, stop and add them. Example for Marks' goal: glow on the player who was fouled/dropped (jersey colour) and the one who challenged him (red), Marks glowing with his name over his head, names on the teammates who passed or took part, the ball traced all the way into the net, a short tag for each action. Replays then add explanations on top; they never replace the live edit. Apply all of rules 26-34 below to the first showing as well as to replays.

## Read first: how a goal is told (`references/explainers.md`)

Shawon's standing rules, from the most recent feedback:
1. **Edit the first showing of every goal, live.** Names, rings, outlines, ball path and runner traces go on the live play. Never let a goal play clean and then add graphics only in the replay. If a replay is shown, edit it the same way and use it for explanations.
2. **Explain with pauses.** Pause at key moments, draw, caption in one short line, play on (free kick trajectory before it goes in, keeper spills the ball, the empty space nobody defended with the defenders highlighted, the deflection path). See the explainers file.
3. **Overhead mock-up of a goal, only sometimes**: a simple game-style reconstruction with head-and-body avatars, names, traces, ball path and assist (`scripts/overhead_mockup.py`; prefer the newer takeaway types in rule 11). NOT every goal: pick roughly one goal in two or three at random (never all of them, never two in a row), preferring goals that are team moves (build-up, cross, dribble, deflection). The others get live edits plus explanation freezes only. Tell him which goals got it.
   Before it goes full screen, a small preview pops up at the **bottom centre** of the video about 2 s ahead (slides up, only there for those 2 s), then it grows smoothly into a full-screen overlay that covers everything, plays, and shrinks away back to the footage. Use `scripts/minimap_transition.py` (`compose(frame, scene, t, t_preview, t_full)`). The footage keeps its own time underneath so the commentary stays in sync.
4. **Scoreboard at the start and the end**: `scripts/scoreboard.py`. Teams left and right, scorers and minutes, "ASSISTED BY NAME" with a boot icon when known. Own design, not the repo's.
5. **Goal and own-goal cards only on a frame where that player is clearly on screen.** No circular spotlight or big circle around him (use `freeze(frame, age, None, None)`).
6. **Highlight players with a glow, not circles** (feedback 2026-12-11). Use `motion.glow(layer, mask, colour, age)`: a soft aura hugging the body shape that eases in and pulses slightly. Green glow = player making the play, red glow = deflection, foul or mistake. No ring or circle under or around players (the old filled rings are retired). Rings are only allowed as a small marker on the ball if the ball is not clearly visible. Name tag above the head stays. **Colour by jersey (2026-12-13):** the highlight takes the colour of the player's own shirt (green kit = green glow, navy kit = blue glow, keeper in his own kit colour). Red stays for a deflection, foul or mistake. Highlight a player ONLY while he does something: scores, receives the ball, passes, dribbles, approaches an attacker, defends or tackles, the ball deflects off him. No highlight on idle players.
7. **Ball trajectory: track it frame by frame, but only while the camera actually shows the ball.** Locate the ball in every frame of the range and draw the line right BEHIND it (thick, solid, team colour, `comet`/`trail`), growing as the ball travels. When the camera loses the ball (cut, pan away, hidden, too small to see) stop drawing live tracking at that frame. Do not guess a path through unseen frames; a path may be shown only on a pause as an explanation and labelled as a reconstruction.
8. **Explanation pauses, with zoom.** Pause the video, then: highlight the key player (glow, red if the shot or pass hit him), put his name above his head if known, say it in one short caption, optionally `zoom_in_out` (zoom into him, hold ~1.2 s, zoom back to the normal frame), then play on. Examples to use: a player dribbles past someone ("GREAT DRIBBLE", green glow on the dribbler, red glow on the beaten defender); a shot is deflected (pause, red glow and name on the player it came off, "SHOT DEFLECTED OFF MILLS"); a long shot scores because the defenders did not step out (pause, green `glow_zone` over the huge space around the shooter, glow on the shooter with his name, caption such as "HUGE SPACE, DEFENDERS NEVER CLOSED HIM DOWN", then play the shot). Every goal gets at least one such pause when there is something to explain. Never invent names; unsure means "MILLS?".
10. **Reconstructions must replicate what actually happened (feedback 2026-12-11).** Never a generic goal. Before animating, write a fidelity sheet per goal from the footage, frame by frame: who starts where (attackers, defenders, keeper, with team and number), which side the build-up came from, who runs where and when (waypoints with time), who passes or crosses, which foot and which player shoots, where the ball enters the goal (left or right, top or bottom corner, keeper's near or far post), the keeper's start position and dive direction, any deflection or touch, who stands still, who is beaten. Example of the failure to avoid: a left winger cuts inside and finishes top right, but the animation shows a player running down the middle. Every mover on screen follows his real path; the ball follows the real path and height. Verify by playing the reconstruction beside the real frames (contact sheet, same timestamps) and check side of pitch, direction of every run, corner of the goal and keeper dive. Anything not visible in the footage is not animated as fact: leave that player static or mark him "approx.", and tell Shawon what is estimated. If the footage cannot support an accurate reconstruction of a goal, skip the overhead for that goal and say why.
11. **Takeaways (ALWAYS 3D Blender, see rule 22)** (`references/takeaways.md`): two kinds. Type A = plain goal mock-up animation (`scripts/takeaway_goal_scene.py`, replaces the old flat overhead mock-up, simple 3D-style figures, team-coloured shirts). Type B = cinematic takeaway (`scripts/takeaway_cinematic.py`): pause the game, pull out to a blue mock-up pitch with only the key players, zoom in with several camera views (side view and distance, drone view and target, close-up and shot power), play the action with a ball trace, zoom out and return to the game. For tackles and fouls: two players only, red glow at the contact point, say where contact was made. Use on the FIRST showing of a goal or tackle, never only on the replay. Shirts always in each team's own colour.
12. **Analyse every input video at the frame rate the footage needs (2026-12-13).** Use the video's own real frame rate, whatever it is (20, 30, 40, 60 fps); never invent in-between frames and never pad to a fixed number. Check with ffprobe, report duplicate frames, and say if the source is too choppy for the instant of contact. Step through every real frame in a +-0.5 s window around each goal, shot, tackle, deflection and heavy touch. Details in `references/takeaways.md`.
13. **Ball in the air = line in the air (2026-12-12).** Trajectory, distance and measure lines follow the real 3D path at the ball's height, never on the ground under a flying ball.
14. **No celebrations inside takeaways (2026-12-12).** On the first showing, cut back to the real game just before the ball enters the goal and let it go in there; on a replay the ball may score inside the takeaway.
15. **Keep one clean replay (2026-12-12).** See rule 21: one replay per goal is the explanatory replay; others may stay clean.
16. **Realistic human players (2026-12-12).** Use the real human mesh pipeline in `references/takeaways.md` (`scripts/human_rig.py`): attached head with a natural shape, neck, hands, boots, shirt that fully covers the body and shorts in team colours. Check a still first.
18. **Boots (2026-12-12).** Players wear solid black boots with white soles and studs, built by `human_rig.py` (see `references/takeaways.md`).
17. **Players move naturally (2026-12-12).** Arms bent and swinging, legs striding with knee bend, torso twist, head turning toward the ball, idle sway when standing; no fixed poses (see `references/takeaways.md`). Kit covers the whole top, no body colour showing through.
19. **Takeaway at the kick (2026-12-13).** When a scorer is about to kick (shot, free kick, penalty), freeze the real frame, cross-fade (about 0.3 s) into a **3D Blender takeaway with the real human players (rules 16-18, 22)**, and show in order: kick position with distance to goal, shooting angle to both posts, the shot with an estimated km/h and the ball trace at its real height, name tags on every player shown (unsure = "NAME?"). If the ball is deflected, stop at the hit, zoom on that player with a red glow and "THE SHOT HITS #n". Then cross-fade back into the original footage just before the ball enters, so the goal is seen live. Cut-in = backswing frame, resume = first frame of the goal-mouth view. Speed, distance and positions are always labelled EST. `scripts/assemble_cutaways_example.py` stitches footage, takeaway clips and scoreboards. Compress to under 30 MB.
20. **Live edit of the FIRST showing of every goal (2026-12-13, repeated feedback).** A goal must never play clean until the replay. On the first clip: names above heads of every player involved (always, whenever the name is known), jersey-colour highlight (rule 6) on the player while he acts, red on the beaten defender, a defender trying to win the ball, or the player a shot deflected off, ball tracking, run traces, and short action tags ("receives the ball", "crosses", "heavy touch"). Anything seen in the first showing is edited there; nothing is saved for the replay.
21. **Explanatory replay (2026-12-13).** Per goal, pick ONE of the replays (never the first showing) as the explanatory replay. It pauses and explains: "<NAME> receives the ball", "defender attempts to win the ball" (pause, red highlight on the defender), "player crosses in this area" or "player is free within this area" (glowing zone), "closest defender is 5 m away", cross or pass trace. This replaces the older "keep one clean replay" idea only in that exactly one replay is the explanatory one; another replay may stay clean.
22. **Takeaways are always 3D and slower (2026-12-13).** Never use the flat numpy/2D renderers (`takeaway_cinematic.py`, `takeaway_goal_scene.py`, `overhead_mockup.py` are retired). Always the Blender pipeline with the human mesh players (rules 16-18). Slow the action down: ball flight about 2x slower than real time, 1.5 to 2 s holds on each camera view, never rushed. Long render times are fine (Shawon approved); do not cut quality for speed. A takeaway may be on the FIRST showing (live, cutting back before the ball enters, rule 14) or on a replay. Never on every goal: about one goal in two or three, chosen by how clear the play is.
23. **Accuracy inputs for takeaways (2026-12-13).** Before building a takeaway, track the ball and every important player (scorer, passer, deflector, keeper, closest defenders) through the real footage. Calibrate pitch scale from visible lines (box, six-yard box, centre circle, goal width 7.32 m) and from where the ball is. From that estimate distance, direction and ball speed (km/h) and mark them EST.
24. **Scoreboards in every video (2026-12-13).** Opening and closing scoreboards with scorers, minutes and assists in every video, always.
25. **Use initiative: read the play (2026-12-13).** Spot and tag moments he did not list: a heavy touch (say "takes a heavy touch to get away from the defender" when it works, "heavy touch, bad touch" when the ball is lost), a good first touch, a nutmeg, a miss-kick, a keeper error, a great save, a slip, an offside, a smart run into space. Judge good or bad by the outcome (ball lost = bad). If unsure, say what happened without judging.
26. **First scenes are edited (2026-12-13).** See the lesson at the top. Self-check per goal before render: first showing has names, jersey-colour glow on every acting player, red on foul/beaten/deflection, ball trace, action tags. A goal whose first showing is raw fails review.
27. **Names travel across the whole video (2026-12-13).** If a name is heard or read anywhere (a later goal, a replay, a caption), use it on that player in EVERY scene, including the first goal. Do a name pass over the whole video first and build a name sheet (player, team, number, name). Put names over the heads of everyone involved in the build-up (the passer, the assister, the fouled player, the foul-maker, teammates running with the scorer), not only the scorer, and keep them on until the goal is scored. Unsure = "NAME?".
28. **Traces (2026-12-13).** A player being traced (run, dribble) glows in his jersey colour for as long as he is traced, with his name on. The trace lies on the ground (fixed to the grass), thick (about 22 px or more at 1080p), solid, team colour. The ball trace is a thick line right behind the ball and follows its real path (rule 7).
29. **Explanations last 3 to 4 seconds (2026-12-13).** Every explanation pause, freeze and takeaway camera angle holds for 3 to 4 seconds so it can be read; never a quick flash. Text is bold, large and detailed: a headline plus one or two lines saying what happened and why it matters, easy to see against the picture. The previous edit paused about 1.5 s; that is too short.
30. **Takeaway sound (2026-12-13).** This is the one exception to "no added sound": under a takeaway add a quiet music bed, a kick sound at the moment of contact, and a ball-into-the-net sound when the ball goes in (inside a replay takeaway; on a first-showing takeaway that cuts back before the ball enters, place the net sound on the real entry frame). Mute or duck the commentary under the takeaway. Outside takeaways the commentary stays untouched and nothing is added.
31. **Never state what you did not see (2026-12-13, error to avoid).** The last edit said "keeper goes the wrong way" and drew the shot arrow at the middle of the goal; in reality the ball went bottom right and the keeper dived bottom right. Before any caption or arrow about placement, keeper direction, deflection or who touched the ball, locate the BALL and the KEEPER in every frame from the strike to the goal line, note the corner (for example bottom right, side as seen on screen) and the keeper's dive direction in the event log, and verify with a zoomed contact sheet. Arrows and traces follow the real ball path, never the goal centre by default. If unsure, caption only what is certain.
32. **Adaptive frame rate and zoom (2026-12-13).** Start analysis at the video's own fps; if the ball, the keeper, a touch or a contact cannot be seen clearly, raise the analysis rate (up to 60 fps) and crop and zoom into that area for that window. Keep stepping up until the detail is certain. Never fill a gap by guessing.
33. **Assists everywhere (2026-12-13).** When the video pauses on the scorer (goal card), also show the assist ("ASSISTED BY NAME" with the boot icon) when known. In the clip itself, glow and name the player who makes a pass or a beautiful pass, on the first showing and in any replay.
34. **Maximum edit density (2026-12-13).** Put as many useful edits as the footage supports on every scene: names, glows, traces, tags, pauses, estimates. When in doubt, add the edit and keep it readable (rules 27-29).
9. Audio: if the source has commentary, keep it as is and add no sound, music or voice unless asked.

## Takeaway position accuracy (2026-12-13, second correction)

In the Marks takeaway the shooter was drawn INSIDE the centre circle, but in the footage he was slightly in front of it (outside, towards the goal he shot at). Small errors like this are what Shawon wants gone. Rules:
35. **Know where every player really is.** Before building a takeaway, place the shooter, passer, deflector, keeper and the closest defenders from the footage against visible pitch markings (centre circle, halfway line, box edges, six-yard box, penalty spot). Write each position as a note relative to a line ("about 2 m on the goal side of the centre circle, 4 m left of centre"), then convert to pitch metres. Never use remembered or earlier-scene coordinates without re-checking them in this video.
36. **Review the takeaway against the footage before it is delivered.** Put the real kick frame (and the frames just before and after) beside the takeaway's kick-position view: same shooter position relative to the nearest line, same side of the pitch, same keeper position, same positions for every other player shown, same ball start point, same ball path and landing corner. Fix every mismatch and re-render only the affected part. For every takeaway write a short check list (positions, ball path, landing corner, keeper dive, distance, angle, speed) and tick each item before sending.
37. **Distance and angle are measured from the checked positions.** Recompute distance, shooting angle and estimated km/h after any position fix; update the labels. Say in the reply which values were measured from pitch lines and which are estimates.
38. **Scorer zoom circle until the kick (2026-12-14, from a Premier League reference reel).** When the player who scores is known, put ONE dark-green translucent circle with a thick dark ring around him and a gentle magnified (zoomed-in) view of him inside the circle, while the rest of the video stays normal and keeps playing. The circle follows him every frame. It appears a moment before he gets the ball, stays while he carries it and shoots, and is removed the instant the ball leaves his foot (no fade-out lingering, no leftover graphics). This is the one allowed circle and overrides the "no circle" note in rule 5; use it for the scorer only, never on other players.
39. **Plain name pointer, no layers (2026-12-14).** The name style must match the reference: plain bold white capital letters (for example `ANDERSON`) with a small light-blue downward triangle pointing at the player, placed just above his head and tracking him. No chip, box, slab, outline layers, glow plate or shadow stack behind the text. Use this for every name tag in the edit (goal cards keep their own design). Keep the tag on for at least 3 seconds and let it follow the player.


## 1. Check the source

- `ffprobe`: is there an audio stream? A screen recording may have none. Say so.
- `python scripts/check_stutter.py VIDEO`: share of repeated frames while the picture moves. The first screen recording scored about 30%, so it played choppy before any editing. Above 10%, tell him and ask for the original download or a smoother recording. Do not re-time or interpolate without saying so.
- Trim browser UI, ads, system panels and the cursor.
- Keep the output at the source frame rate. Freezes are deliberate pauses; keep each one purposeful.

## 2. Watch and log

- Watch the whole video. Read burned-in captions and listen to commentary for names, minutes, goals, own goals, fouls, deflections.
- Identify players by team colour, shirt number and what the commentator says at that moment.
- Never invent a name. Unnamed player: label by number and team. Unsure who it is: don't tag a person, and say so.
- Write an event list (frame, player, what happens, certainty) before drawing.

## 3. What he wants on screen

**Goal card** (when the video cuts to the scorer celebrating)
- Pause about 2 seconds or a little more.
- The scorer must be large and clearly visible on that frame; if not, use the strike freeze or the overhead mock-up. No circular spotlight, no ring around his body (rings only under feet or ball).
- Card to the player's right: name, on layered, outlined slabs in the scoring player's team colour (green team, green card).
- Under the name a strip that is always white: `MIN <n>` with a small football beside it.
- No identifiable celebration (own goal, group huddle): put the card on the strike or the replay and tell him.

**Player names**
- Tag many more players than the scorers: anyone named or numbered who dribbles, passes, shoots, defends or reacts.
- Big and very visible, above the head. Default at least 64 px on a 1080p frame, with a dark outlined chip.
- Stays on a long time: default at least 3 seconds, following the player. If the shot is shorter, freeze or slow it. Never flash a name and remove it.

**Glow highlights (replace the old rings)**
- Highlight players with `motion.glow` (see rule 6 above). The notes below about filled rings are superseded: no rings or circles on players.

**Old ring notes (superseded)**
- Ring circles under feet or ball are completely filled with their colour, not just outlines. Composite the fill under the player and ball so they stay visible.
- Also highlight whole players: a thick outline or a full-body colour tint, following the body shape.
- Hold at least 1 second, longer for key moments, and start before the action so the viewer knows something is coming.
- Green: the player making the play. Red: foul, clash, deflection, mistake. Use both often.
- Deflection: the player it came off goes red.

**Trails**
- Lines are THICK (about 18-26 px at 1080p), one solid fully filled colour, no outline stroke, no dark edge, no white core. Colour = the team of the player the line belongs to (run trace and ball path both). Defaults in `motion.py` (`trail`, `dashed`, `comet`) and `overhead_mockup.py` now do this. Keep the soft glow subtle.
- Player running with the ball: a trace of the run, in his team colour.
- Pass, shot, cross: a line following the ball's real path, in the team colour of the player who played it, drawn as the ball travels.
- Lines must look clean: smooth spline, slight taper, proper arrowhead. No jagged straight segments.
- Estimated distances are welcome. Mark them as estimates unless measured from pitch lines.

**Fun**
- Add comic beats for real reactions (shocked keeper, side-eye): speech bubble, short label. Friendly, never mocking a child's looks.

**Overhead views (required for team-move goals, two ways)**
- A. Gamified mock-up (`scripts/overhead_mockup.py`, shown with `scripts/minimap_transition.py`): avatars, names, traces, ball path, assist. Works even when the pitch lines are hard to see, because positions are read by eye from 4-8 moments. Always labelled as a reconstruction. Used on some goals only (see rule 3 above).
- B. Flatten the real strike frame: fit a homography from 4 or more visible pitch points (box corners, six-yard box, penalty arc), flatten into a board, place players and the ball path. Only when the lines are clearly visible.
- It is fine to use neither on a given goal (the mock-up is occasional). If you wanted it and could not place the players, say so.

**Scoreboards and explanations**
- Opening and closing scoreboard with `scripts/scoreboard.py` (about 4 s open, 5 s close).
- Explanation freezes as in `references/explainers.md`: trajectory, spill, empty space and defenders, deflection.
- More explanation types in `scripts/explain_graphics.py` (thick solid lines, estimates always labelled): offside line, gap between defenders, pressing distance ("no one closer than 6 m"), shot speed, and a rough chance-quality bar. Use one or two per freeze at most, one caption line, and vary them between goals so the edit does not feel repetitive.

## Motion quality (method from the "Professional SaaS demo vid" skill)

Draw with `scripts/motion.py`. The aim is graphics that feel attached to the play.

- Deterministic: every graphic is a function of time, so any chunk or frame can be redrawn alone.
- Tracking: `track()` runs a spline through hand-checked positions, so rings and tags glide without corners. Light smoothing for players, none for the ball. Re-check against the picture after smoothing.
- Camera pans: `camera()` and `move()` keep trails fixed on the grass.
- Nothing pops on or off: rings and tags ease in with a small overshoot, lines draw along their length, everything fades out. Gate each element by time so none shows early.
- Motion blur on graphics only: `blurred()` (4 samples, 180-degree shutter, linear light). Never blur or interpolate the footage.
- Freeze zoom is one eased push toward the subject and back, not a jump. A shake only on a heavy foul or strike.
- No text overlapping mid-animation, and no wrapped names.
- Sound comes from the on-screen events (pop on ring, marker swipe on line, thump on freeze and impact), with a quiet crowd bed ducked under hits, one shared reverb, no clipping.
- Final encode: libx264 yuv420p, within the 30 MB budget.
- Before delivering, also view a contact sheet of about 24 frames, on top of the frame strips in the review step.
- The demo skill's one-continuous-camera rule is for built UI films. Match footage keeps its own cuts.

## Demo-matching moves (read `references/demo-breakdown.md`)

- Put graphics on moving play too: glow on the player (`glow`, plus `beam` if wanted), dashed wake behind a runner (`dashed`), comet on the ball (`comet`).
- Freeze with `freeze()`, build in order ring, path, zone, label, and hold about 2 s.
- Use the extras where the match has the moment: stopwatch, rewind, stamp card, net pulse, top-down flatten.
- Freeze punch is `freeze()`; keep the footage otherwise untouched.

## 4. Accuracy rules

The first edit had rings ahead of the ball and tags drifting. Cause: a few hand keyframes with straight interpolation while the camera panned.

- Work by exact frame number, taken from the extracted frames, not from 1-per-second contact sheets (their timestamps are about half a second off).
- Get a position for every frame in the range: track, then correct by hand at least every 5 frames. Small distant players make OpenCV CSRT jump to the wrong person, so verify.
- Follow camera motion (optical-flow homography between frames) so trails stick to the grass.
- Locate the ball in each frame. The ring goes where the ball is in that frame.
- For body masks use a person-segmentation model or GrabCut seeded by a box, and check the mask on every few frames.

## 5. Build in chunks

Render the film as separate chunks (one per play or freeze) with `scripts/chunks.py`. Chunks are joined without re-encoding, so a fix re-renders only the chunk that changed. This is a firm requirement: it saves his usage.

Keep the project folder, chunk list and event list so a later fix does not start over. If an old workspace is gone, say that a full rebuild is needed.

## 6. Review (always the last step)

- Check each goal was edited on its FIRST showing, not only in the replay.
- Check each goal card frame shows the scorer clearly, with no circle spotlight around him.
- Check the mini-map preview appeared at the bottom centre about 2 s before any overhead, that it was used on only some goals, and that the opening and closing scoreboards exist.
- Look at every edited range in the finished file: frame strips about every 0.2 s, full-resolution crops where a ring, tag or trail must touch something.
- Check: ring on the ball or feet, outline on the right player, name readable and long enough, card clear of faces, score right at that moment, no cursor or browser bits.
- Fix, re-render only the failing chunks, re-join, look again.
- Review every takeaway as its own step (rule 36): compare its kick-position view, every player's placement against the pitch lines, the ball path, the landing corner and the keeper's dive with the real frames, and fix before delivering.
- Report anything still uncertain.

## 7. Deliver

- MP4 under 30 MB, sent as a file. Set the size budget per chunk from the start, so there is no whole-film re-encode at the end.
- Voice-over only if asked, using Kokoro.
- Broadcast footage (for example SportsMax) can draw a copyright claim; mention it once. Don't cover the broadcaster's logo.

`scripts/ui_common.py` (fonts), `scripts/overhead_mockup.py`, `scripts/minimap_transition.py`, `scripts/explain_graphics.py` and `scripts/scoreboard.py` each run alone and write demo frames to /tmp (`python scripts/overhead_mockup.py`); import their `frame()` and `scoreboard()` per frame like any other overlay. Fonts: `npm i @fontsource/barlow-condensed` in the working folder.

`scripts/example_render_first_match.py` and `example_mix_sfx.py` are the first edit (JC 3-3 Calabar). Reuse the drawing functions for the card, bug, wipe and sounds. Its coordinates belong to that video only, and its rings, name sizes, timings and tracking do not meet the rules above.