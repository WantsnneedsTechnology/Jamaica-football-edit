# Takeaways (mock-up animations made from a match moment)

Shawon's rule: edit from the FIRST showing of anything important (first goal, first tackle). Never wait for the replay.
All mock-ups use team shirt colours: each team its own kit colour (e.g. Calabar green, JC blue), keeper yellow, never the same colour for both teams.
Only draw the players who matter (see each type). Everything is an estimate from the footage; say so on screen. The fidelity sheet rules in SKILL.md apply.

## Type A: plain goal mock-up (replaces the old flat overhead mock-up)
`scripts/takeaway_goal_scene.py` (`python3 takeaway_goal_scene.py` renders a 10 s example): perspective pitch, simple 3D-style figures (run cycle, slide, kick, keeper dive), ball physics arc, net ripple, captions (1 DRIBBLE, 2 BEATS THE DEFENDER ...), slow-motion replay at the end. Use it for a whole move (build-up, dribble, one-two, finish). Positions come from the fidelity sheet: every mover on his real path.

## Type B: cinematic takeaway (pause, mock-up, zoom, pan, back to the game)
`scripts/takeaway_cinematic.py` (`python3 takeaway_cinematic.py render` makes the 10 s example `takeaway.mp4`). The pattern, taken from the FIFA semi-automated offside animation Shawon showed (broadcast, pull back, pitch turns into a blue mock-up board, only the key players, zoom in, orbit, zoom out, cross-fade back to the broadcast):
1. In the game, just before the moment (shot about to be taken, tackle about to land), pause.
2. Smooth transition: camera pulls up and out, the real pitch colour-fades into a blue mock-up pitch, and only the players that matter stay.
3. Shows the whole pitch with those players in their real positions.
4. Zoom in on the key player. Several camera moves with one short label each:
   - left side view, pan: distance to goal with a dimension line (e.g. "~16 m");
   - drone/overhead view at an angle (not straight down: figures flatten): the target (e.g. "TOP LEFT");
   - close-up on his right side: estimated shot power (gauge, km/h, labelled EST.).
5. Play the action out from a camera near the ball path: glowing trace around the ball, keeper dive, ball into the real corner.
6. Zoom out to the whole pitch, colour-fade back, and return to the game footage with the result.
Goals: show the shooter, the attackers and the defenders actually involved (usually 4 defenders + 2 attackers) and the keeper. Glow, not circles, on the key player.
Tackles and fouls: show only the two players at their real positions on the mock-up pitch, zoom in to the contact, red glow on the part that was hit (feet, leg) at the real contact point, say where contact was made and who touched what ("DEFENDER CLIPS HIS RIGHT ANKLE"), zoom out, back to the game. Do the same for dribbles, deflections and saves.
In real use, step 1 and 6 are the real footage (not the stand-in game view of the example), the mock-up positions come from the fidelity sheet and the pitch lines in the footage, and the commentary audio keeps playing or the footage is held (decide per clip, tell him).

## 30 frames per second: enough?
For position tracking, ring/glow/name placement, captions and cuts: yes, 30 fps (33 ms) is enough. For fast things it is not: a struck ball moves 0.5-0.7 m per frame at 30 fps, the exact frame of foot-ball contact, a deflection or a tackle can fall between frames, and the ball often is only visible on 1-3 frames. Also screen recordings are often variable frame rate with duplicated frames (the 21.8 s recording of 2026-12-12 has 729 frames, about 33 fps average, container says 60). So: extract at the source's real frame rate with a floor of 30 fps and a cap of 60 (ffprobe first), view contact sheets for the whole video, then step through EVERY native frame in a +-0.5 s window around each goal, shot, tackle, deflection. Count duplicate frames and say so. Ask for the original download or a 60 fps recording when the key moments are choppy.

## Sculta (wrong-nebula/sculta): not used
Checked the repo: a Rust headless CAD engine (declarative pipe language, booleans, .glb/.step export, static studio PNG renders). It makes rigid mesh parts (brackets, gears). It has no skeleton rigs, no animation, no physics, no camera moves, so it cannot dribble, tackle or dive. Could only model static simple player shapes. Blender (bpy) would do real rigged animation and physics but is a heavy install and not present in the workspace; the own numpy/OpenCV renderer above gives the needed camera moves, colours and ball arcs. Revisit Blender only if he wants rigged, realistic characters.

## Blender version (FIFA hologram look), 2026-12-12
`pip install bpy --break-system-packages` works in the workspace (Blender 5.3, Python 3.13). Eevee is far too slow headless (about 60 s start-up per render); use Cycles on CPU, emission-only materials (no lights), 8 samples, no denoise: about 1.2 s per 1280x720 frame. `scripts/blender_takeaway.py` renders frames (`SPP=8 python3 blender_takeaway.py -- t1 t2 ...`, uses the cinematic script's timeline and camera), `scripts/blender_compose.py` adds captions, labels and the power gauge and encodes. Look: dark navy grid pitch, white lines, stepped wireframe stands, wireframe players in team colours (Calabar green, JC blue, keeper gold, shooter brighter), glowing ball trace. Gotchas: bake object scale before adding a Wireframe modifier (thickness is in local units), mirror x (Blender x = -x of the script) so screen-right matches, run long renders in the background and poll (commands time out at 10 min), do not rm frames with a wildcard (the safety check blocks it; overwrite instead).

## Updates 2026-12-12 (feedback)

**Lines in the air.** When the ball is in the air, every line about it (trajectory, distance, measure) is drawn in the air along the real 3D path, from the ball's height to the target (for a shot into the top corner, up to about 1.9 m). Never draw the distance or path line on the ground under a ball that is flying. Ground lines are only for a ball or runner that is on the ground. The two takeaway scripts now use an air line (z 0.45 to 1.9); set the end height to the real target height of each goal.

**No celebrations in takeaways.** Players do not celebrate (no arms up, no GOAL banner) inside any takeaway. Live celebrations and goal cards stay in the real footage.

**First showing vs replay.**
- Takeaway on the FIRST showing (no replay yet): as the ball is about to enter the goal, switch back to the real game footage and let the ball go in there.
- Takeaway on a REPLAY: the ball may go in and score inside the takeaway (as in the Blender video).

**One clean replay.** Within a goal, do not edit every replay. Keep one replay with only the original footage and no edits (no graphics, no pauses). Other replays may carry the takeaway or explanations.

**Players look like real humans.** Not blocks, capsules or egg heads. Build them from the Apache-2.0 starter mesh `francis-chris5/blender-human-starter-mesh` (`git clone --depth 1`, set `HSM_DIR` to the clone). `scripts/human_load.py` reads the baked half mesh (add_human.py body, add_human_t_shirt.py, add_human_pants.py), `scripts/human_rig.py` mirrors it, crops the trousers into football shorts, inflates the kit so no skin shows through, builds a skeleton (pelvis, spine, neck, head, arms, legs, feet), binds with automatic weights and poses with bone rotations (`make_figure(...)`). `scripts/human_scene_example.py` renders a two-player example. Rules: head attached, real head shape (nose, chin, not a ball), neck flowing into the shoulders, hands with fingers, legs, boots (dark), shirt fully covering the chest and body, shorts. Shirt and shorts in the team colours (JC blue, Calabar green) are the only difference between the two sides. Hologram look: wireframe lines with a translucent fill, lavender-white body for one side and gold for the other, dark purple grid floor. Always render a still of the players first and check head, neck, shirt cover and boots before any video. Known limits: face is smooth, boots are only dark ankle bands, poses need hand tuning, the shirt can show a small skin patch at the waist when the spine bends a lot. Reference links he gave (character-artist SKILL.md, Blender rigging expert page) added only general advice.

**Blender takeaway with real humans (2026-12-12).** `scripts/blender_takeaway.py` now builds seven rigged human figures (`human_rig.make_figure`, IK on legs and arms driven by the `joints()` timeline) with face (eyes, brows, mouth) and separate dark boots; about 3.5 s per 1280x720 frame at 8 samples, so 300 frames take about 18 min (run with nohup and poll). Attackers JC: gold body, blue kit. Defenders Calabar: lavender body, green kit. Keeper: yellow kit. This render is the replay variant (ball scores, no celebration, air line). Set `HSM_DIR` to the cloned starter-mesh repo. Frames are encoded by `scripts/blender_compose.py`.

**Natural movement, no stiff players (2026-12-12 feedback).** Players must never hold a fixed pose. In `scripts/blender_takeaway.py` (`joints`, `mot`, `place`):
- Legs: stride length follows the real speed (`mot` measures it from the path); the swing foot lifts, the knee bends on the recovery, the hips bob a little.
- Arms: bent at the elbow and counter-swinging against the legs; relaxed idle sway when standing (small time-based motion), never straight rigid arms.
- Torso: forward lean grows with speed, the spine twists against the hips on each stride, and there is slow breathing sway.
- Head: turns toward the ball (clamped, shared between neck and head) with a small nod; never locked looking forward.
- Standing players still shuffle and sway (a time-based phase), so nothing freezes.
- Check a contact sheet of several moments of the video (running, standing, close-up) and look at arms, legs and heads before rendering the full video.

**Shirts must cover the whole top (2026-12-12 feedback).** No body colour may show through the shirt or shorts (white or gold patches in the chest or waist). `human_rig.make_figure(kit=True)` now deletes the body faces that sit under the shirt and shorts, and inflates the kit more (x 1.10, y 1.18). After any change, crop a close view of a defender's torso from front and back and check there is only kit colour from the neck to the shorts, with arms showing only below the sleeves.

**Boots (2026-12-12).** Every player wears real football boots: a solid near-black upper (a separate shell built from the foot faces, inflated, with an ankle collar), a white sole, and six small studs under each foot that follow the foot bone. Boots are solid, not wireframe, because wire lines turn thin boots white at small sizes. Use `make_figure(..., boot_mat=flat(...), sole_mat=flat(...))`; `blender_takeaway.py` already does. Check a close-up of the feet before rendering.

**2026-12-13 feedback (rules 19-25 in SKILL.md).** Takeaways are 3D Blender with human mesh players only; the numpy 2D versions (v1 of the laptop edit) were rejected. Slow them down. Track ball and key players in the real footage first and calibrate the pitch scale so distance and km/h are credible. First showing = live edits only; explanatory pauses live in one chosen replay. Heavy touches and other unlisted moments get a short tag.
