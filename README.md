# Jamaica Football Edit | Shawon Aiken

**A Claude skill that turns schoolboy football highlights into a TV-style analysis edit: names, glows, ball traces, explanation pauses and 3D takeaways.**

Built for Jamaican schoolboy football (ISSA Manning Cup, DaCosta Cup and similar), where broadcast footage is short, fast and rarely analysed. The skill plays the real footage, pauses at key moments, draws on the real picture, then plays on. It does this on the *first* showing of a goal, not only in the replay.

> Style inspired by [lemomo-ai/lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar) (`styles/telestrator`).

![Glow on the tackled player, the tackler and the scorer](docs/images/01-glow-tackle-first-showing.jpg)

## What it does

| Feature | What you see | Why |
|---|---|---|
| **Player glow** | A soft aura in the player's own shirt colour (green kit = green, navy = blue). Red marks a foul, mistake or deflection. | Shows who is making the play, and only while he acts. No circles, so the picture stays clean. |
| **Name tags** | Plain bold white capitals with a small light-blue pointer above the head, no boxes or layers, held 3 s or more. | Viewers can follow the story of a goal. Names are never invented. |
| **Ball trace** | A thick, solid line in the team colour drawn right behind the ball. | Shows the path of a shot or pass. It stops when the camera loses the ball. |
| **Explanation pauses** | The video freezes 3 to 4 s with a bold caption ("Placed low to the bottom right"). | Explains what happened without talking over the commentary. |
| **3D takeaways** | The game pauses and cuts to a Blender-rendered pitch with the key players, distance, shot angle and estimated speed. | Gives the TV "how far, how hard" view. |
| **Scoreboards** | Opening and closing boards with scorers, minutes and assists. | Sets up and sums up the match. |

## Scorer spotlight

When the scorer is known, one dark-green circle with a thick dark ring follows him with a gentle zoom inside it while the rest of the video plays normally. It appears just before he gets the ball and disappears the instant he kicks it.

## Example: how a goal is edited

The first showing of a goal is edited live. In the frame above:

- **Green glow, "CALABAR PLAYER DOWN"**: the fouled player on the floor.
- **Red glow, "JC TACKLE"**: the challenger, red because it is a foul.
- **Green glow, "MARKS"**: the scorer, who collects the loose ball.

The scorer then strikes from distance, and the trace follows the ball for as long as the camera shows it:

![Ball trace from the strike](docs/images/02-ball-trace.jpg)

When the camera swings to the goal, the keeper is highlighted in his own kit colour:

![Keeper glow](docs/images/03-keeper-glow.jpg)

## 3D takeaways: why and how

A flat 2D diagram cannot show height or angle, so every takeaway is a real 3D scene built in **Blender**:

1. Track the ball and the key players through the real frames and calibrate the pitch scale from visible lines (penalty box, centre circle, goal width 7.32 m).
2. Place human-mesh players in their team colours on a blue pitch, with a name tag on each.
3. Camera views, each held about 4 s: distance to goal, shooting angle to both posts, then the shot with an estimated speed.
4. Add music, a kick sound and a net sound, then cross-fade back to the footage just before the ball enters the net.

| Distance and kick position | Shooting angle | The shot |
|---|---|---|
| ![](docs/images/05-3d-takeaway.jpg) | ![](docs/images/06-3d-takeaway.jpg) | ![](docs/images/07-3d-takeaway.jpg) |

Distances, speeds and angles are always labelled **EST.** because they come from a broadcast picture, not tracking hardware.

![Scoreboard](docs/images/04-scoreboard.jpg)

## Repository layout

```
SKILL.md          the skill: rules, workflow, review checklist
references/       explainers, takeaway pipeline, style notes
scripts/          drawing (motion.py), scoreboard, chunk renderer,
                  Blender takeaway and human rig, sound mixing
docs/images/      example frames used in this README
```

## Using it

1. Put this folder where your Claude setup loads skills (for example `~/.claude/skills/jamaica-football-edit/`).
2. Give Claude a highlights video and ask for a football edit.
3. Requirements: Python 3, ffmpeg, OpenCV, NumPy, Pillow, a person-segmentation model (YOLO) and Blender for takeaways.

Edits are rendered in chunks, so a fix only re-renders the part that changed.

## Accuracy and limits

- Never invents names; unsure means "NAME?".
- Every graphic is checked against the real frames before delivery.
- Source footage is not included. Broadcast footage (for example SportsMax) may carry copyright, so check before posting an edit.

## Licence

MIT. See [LICENSE](LICENSE). Made by [WantsNneeds Technology](https://github.com/WantsnneedsTechnology).
