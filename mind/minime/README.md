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
