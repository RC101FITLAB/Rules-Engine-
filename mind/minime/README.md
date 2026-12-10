# Mini-Me (WICk Movement Lab) for Rules Engine

Built in its own chat from the WICk Movement Lab and loaded by Rules Engine v4.40+ at runtime (contract: RC101 hub `shared/minime-game/CONTRACT.md`, api 1).

- `version.json`: `{api, version, module}`. The version is bumped on every push.
- `minime.mjs`: one ES module with three.js r170 bundled inside. `export default class MiniMe`.
- `wick-model-<hash>.json`: the rigged 3D WICk (mesh, skin and texture). Its name changes only when the model changes, so phones keep it cached between game updates.

`start('you')` shows the touch controls. `start('wick', ms)` has no controls: an autopilot picks goals (stroll and look, climb code faces, rip code out, pick code up and throw it, fight a code creature, show-off kicks), then walks back toward her emitter, waves, and restores the code before sending `'end'`.

Events sent: `grab`, `punch`, `stomp`, `hurt`, and `end` with the score (5 per creature beaten, 1 per piece of code ripped, plus height climbed).

The game never touches the field's cells. It draws its own tower, built from its own source code.

When she plays, each goal also shows as her command through `holo.cmd` (v4.41+): `mini.walk(slow)`, `mini.climb(code)`, `mini.fight(creature)`, `mini.throw(code)`, `mini.fetch(bit)`, `mini.kick()`, `mini.goHome()`, `mini.wave()`, `mini.restore(code)`.

**0.2.0, see-through solo play** (`"overlay": true` in version.json): in `start('wick')` the game draws no backdrop. Rules Engine's field shows through, the tower is a faint ghost, and only the code near her is lit, by her own light. The root and everything in it has `pointer-events: none`, so every tap reaches Rules Engine. She rides in the lower part of the field, away from the console, a little smaller. If `start('you')` is called while she plays, it switches back to the full opaque game with controls.

**0.3.0, she plays on her real code** (Rules Engine v4.43 addendum): in `start('wick')`, when `api.code` exists, the ghost tower is gone and the world is `api.code.blocks()`.
- Each column's contiguous bands make a code face she climbs. The letters of the names in each band are her holds, as dense as the band's `fill`, and code with `live: 0` crumbles. The top of each stack is a ledge, and `geo.floor` is the ground.
- She is `api.figureH` tall, with a fixed camera (1 px = 1 world unit).
- When `api.projected`, there's no emitter, core chips or dark halo: Wick projects her.
- Her hand plants call `code.touch` ("mini.grip()"), and so do her landings ("mini.land()"). Strikes that land on code call `code.hit` ("mini.<move>()").
- Ripping uses `code.rip` and gives back the real piece, which she carries and throws with `move`. A piece goes `home()` when its token is gone.
- She calls `code.restore()` on the walk home, before `'end'`.
- The layout is re-read every 2 s.
- Calling `start('you')` during solo play restores her code and switches straight to the full game.

**0.4.0, cursor form** (Jason's idea, from the brief `from-claude/2026-12-10_1730_to-minime-chat-cursor.md`): on a code face, DODGE dives her into the line and she becomes a blinking block cursor in her colours. In the air, ↑ + DODGE does the same in front of code.
- Slow stick: she steps char by char and line by line.
- Hard stick: she streaks through the text, crosses into neighbouring blocks, and pops out of the block's edge. A block she meets while still pushing catches her straight back in.
- HIT edits the text, in a 5-beat rhythm: punch deletes a character (it flies out with an impact ring), punch, kick flips the case of the word, punch, and the finisher retypes the word letter by letter with slow motion.
- Creatures hiding in the text take the hits and wake up hurt. GRAB yanks the word out as a token. JUMP or DODGE pops her out. She can't be hurt while she's inside the text.
- The code heals back to the exact original line afterwards.
- On Wick's real code, every edit is sent to Rules Engine as `code.hit`: `mini.del("x")`, `mini.flip("word")`, `mini.retype("old","new")`. Moving between lines sends `code.touch` as `mini.cursor()`.
- In solo play she sometimes dives into the code she's climbing, types along it, lands a 5-hit edit combo, and flies out.
