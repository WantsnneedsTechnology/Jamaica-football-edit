# Explainers: how a goal is told (from the repo demo, re-watched at 10 fps, plus Shawon's notes)

The demo (54 s) is built from four kinds of moment. Copy the structure, not the look.

## Demo timeline, second by second
- 0-1.6 s: title with a yellow marker line drawn under it. 1.6-5.2 s: **match scoreboard**: both teams, score counting 3-0, 3-1, 3-2, 3-3 as small minute dots land on a timeline; a small summary chip ("three in the second half"). Yellow slanted wipe out. (Ours: use `scripts/scoreboard.py`, a different design.)
- 5.2-10 s: goal 1 live, tag and ring on the scorer, **freeze at the cross**: ring on the player, dashed yellow path of the ball, red-orange zone, small label, one caption line at the bottom, then play on to the goal.
- 10.8-15 s: goal 2: **split screen** (two angles of the same moment), arcs of the free kick drawn in yellow dashes, zone circles on the box.
- 15.2-18 s: **stamp card** (VAR check: goal stands) slams in over the frozen frame.
- 20-33 s: goal 3: freeze on the half-clearance, stopwatch counter, **red filled ellipse on the empty space** with label "nobody steps out", cyan rings on the defenders who stayed, yellow ring on the attacker arriving, dashed shot path with a distance label, then play on.
- 33-37 s: close-up of the strike, ring on the ball, slow-motion, white flash.
- 37.7-43 s: **flatten to a top-down board** with the three shot points and distances.
- 43-47 s: stats card (reaction time with a red circle on the number), 47-54 s: big minute and scorer name over slow-motion celebration.

## What Shawon wants from this (his rules, in order of importance)
1. **Edit the FIRST showing of each goal**, as it plays live: names, rings, ball path, runner traces, outlines. Do not let the goal play clean and then draw on the replay. If the match shows a replay, edit it too, with the same graphics, and use it for explanation freezes.
2. **Explain with pauses.** At the moment that matters, freeze, draw, caption in one short line, then play on:
   - Free kick: freeze as the ball leaves the foot, draw the trajectory it is about to take, say what is happening ("free kick, about 35 m, dipping over the wall"), then play it out.
   - Mistake: freeze on the keeper dropping the ball, red ring on the keeper, caption "keeper spills it", play on.
   - Space and defending: freeze, fill the empty area with a flat red ellipse (35 % alpha, dashed edge), label "no one steps out", ring the defenders who stayed in cyan or red, ring the attacker arriving in green. Say what should have happened.
   - Deflection: freeze before contact, show the original path (dashed) and the new path (solid), red on the player it hit.
   Caption lines are one line, plain English, under 8 words where possible. Each freeze 1.8-2.5 s, builds in order: ring, path, zone, label, then hold 0.7 s.
3. **A mock-up overhead "game" version of a goal (on some goals only, chosen at random, with the bottom-centre preview 2 s before it fills the screen; see SKILL.md)** (`scripts/overhead_mockup.py`): use it in place of a plain replay when a goal is a team move (build-up, cross, dribble, deflection). Simple avatars (round head, body block), attackers green or the team colour, defenders red or the other team colour, names over heads, a fading trace behind every mover, the ball with its path (height shown by a shadow), assister's trace and scorer's trace distinct, captions at the right second ("DRIBBLE", "CROSS", "SHOT FROM 12 M", "GOAL!"), "ASSISTED BY NAME" if known. Cut: live goal with graphics, then the mock-up (4-7 s), then back to the footage. Positions come from the footage: write down where everyone stands at 4-8 moments. Say on screen it is a reconstruction.
4. **Scoreboard at the start and end** of the video: `scripts/scoreboard.py` (open and close modes). One team on each side, score between, scorers with minutes under each team, and under a scorer "ASSISTED BY NAME" with a small boot icon when the assist is known. Do not copy the repo's design.

## Goal and own-goal cards: the player must be clearly on screen
- Put the card only on a frame where the scorer is large, sharp and not hidden (celebration close-up, or the strike if it is a clear close-up). If the footage never shows him clearly (own goal, far shot, group huddle), put the card on the freeze of the strike with a ring on him, or use the overhead mock-up and put the card there. Say which.
- Own goal: card in the colour of the team that benefits; the card says OWN GOAL and the minute; ring the player who touched it red.
- **No circular spotlight, no big circle around the scorer.** Freeze with `freeze(frame, age, None, None)`. Rings belong under feet or the ball only, never around the upper body on a card shot.

## Details that fail if skipped
- Re-check every graphic on the frames of the finished file (see SKILL.md review). Tag overlaps, highlight on the wrong player and rings off the feet were all caught only in review.
- Estimated distances: label as estimates.

## More explanation types (scripts/explain_graphics.py)
Offside line, gap between defenders, pressing distance, shot speed (distance / time from frame count), rough chance quality (hand-made model, labelled ROUGH). All numbers are estimates and say so. Use different ones on different goals.

## Glow, ball tracking and zoom pauses (feedback 2026-12-11)
- Players are highlighted with `motion.glow` (aura following the body mask), never circles. Areas with `motion.glow_zone` (soft fill, no outline).
- Ball line: track the ball in every frame while the camera shows it; line right behind it; stop when the ball is not visible.
- Pause pattern: freeze, glow (green or red) + name above head, one-line caption, optional `zoom_in_out` (in, hold, out to the normal frame), resume.
- Rankin 90+ example: pause on the long shot, green `glow_zone` on the empty area around him, glow + "RANKIN #7", caption "HUGE SPACE: DEFENDERS SHOULD HAVE COME OUT", zoom in on him and back out, then play the shot.
- Dribble: "GREAT DRIBBLE". Deflection: red glow and name of the player it hit, "SHOT DEFLECTED OFF <NAME>".

## Fidelity sheet for any reconstruction (mandatory)
Per goal, write before building: starting positions (all attackers, defenders, keeper), each mover's real path with times, the passer/crosser, the shooter and foot, entry point in the goal (side, height), keeper start and dive direction, deflections, who is beaten. Build `overhead_mockup` scene paths from this sheet only. Check the result against the real frames at the same timestamps (side of pitch, run directions, corner, keeper). Unknown = static or "approx.", never invented. Wrong side or wrong run = rebuild before delivering.
