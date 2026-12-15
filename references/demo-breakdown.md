# The demo film, watched at 10 fps, plus its code

Source: github.com/lemomo-ai/lemo-opuscar, styles/telestrator/demo/index.html. 54 s, 30 fps.

## What makes it feel good
- Graphics also live on moving play, not only on freezes: a ring with a soft light column follows the player, a dashed line trails his last 0.6 s of running, the ball gets a short tapered comet.
- Rhythm per goal: play 1-4 s, freeze 1.8-2.2 s, play on. Never two freezes back to back.
- Freeze entry: white flash 0.1 s (alpha 0.55), picture scales 1.035 to 1.0 over 0.35 s then creeps +0.012, saturation down 0.42 over 0.25 s, outside a large ellipse darkened 0.42 over 0.3 s.
- Freeze build order (seconds from freeze): ring 0.1-0.4, ball path 0.12-0.9, space zone 0.45-0.8, second ring and run arrow 0.55-1.0, label 0.8-1.25, then hold at least 0.7 s.
- Intended path dashed (26 on, 16-18 off), what happened solid. Arrowhead grows in the last 10% of the draw. Slight hand-drawn jitter (2-3 px).
- Space or danger: filled red ellipse at 0.35 alpha with dashed red edge, lying flat on the grass.
- Opponents: cyan rings plus dashed lines toward the attacker.
- Labels wipe in left to right in 0.3 s, dark box, coloured side bar.
- Yellow slanted wipe, 0.34 s, between sections.

## Structure and explanations
See `explainers.md` for the 10 fps second-by-second timeline (intro scoreboard, freezes with captions, empty-space zone, stamp, flatten, closing).

## Extra set pieces
- Stopwatch counting from first touch to shot, turns yellow when frozen.
- Rewind: footage runs backwards in 0.6 s, sideways jitter, white stripes, double arrow.
- Split screen when two angles show the same moment.
- Goal: score bar flashes and flips on the goal frame, ring pulses out from the net.
- Stamp card (their VAR review) slamming in with a rebound. Good for PENALTY, FREE KICK, OWN GOAL.
- Top-down board: pitch lines drawn on the strike frame (0.6 s), then the picture flattens over 0.9 s into a plan view; shot points and distances land one by one.
- End: stats card, then a big minute and scorer name over slow-motion celebration.
- Corner tag changes by mode: LIVE red, ANALYSIS yellow, REPLAY blue.

## Sound (their mix.py)
Real crowd from the match under everything (low-passed during freezes), thump plus camera shutter on each freeze, marker squeak for each line, small pop per ring, whoosh on wipes and strikes, drum and bass groove that drops to hi-hat on freezes, brass hit on goals, music and crowd ducked under voice. Master -14 LUFS.

## Honest limits
Their tracking is hand-set keyframes on a few players. Their footage is sharp broadcast video with sound; a phone or screen recording gives less to work with.
Their colours and thin-outline rings differ from Shawon's rules: his filled circles win.
Do not copy their names, programme title or footage.
