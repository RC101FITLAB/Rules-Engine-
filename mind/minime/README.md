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

**0.5.0, from Jason's first cursor UAT:**
- **Getting into the code:** ↑ + DODGE in front of code (standing or in the air), or ↓ + DODGE while standing on top of a code block.
- **Fast travel:** it now starts as a steerable glide (170) and builds to 430 the longer you push.
- **Fighting from inside:** creatures hiding in the code glow red near the cursor, and can't see her while she's in the text. Hitting their letters shows damage and makes them writhe. At zero they are purged from the inside and their code pours into her.
- **Holding a word:** GRAB in the text takes the word into her hands, and its letters orbit the cursor. HIT then whips it through the text, wider on the big beats. GRAB again throws it: it homes on the nearest hidden creature, or flies where the stick points, ploughing letters out of the lines it crosses.
- **On Wick's real code:** taking and whipping send `code.hit` as `mini.take("w")` and `mini.whip("w")`.
- **Code weapons outside the text:** the held code is swung through big arcs (sweep, uppercut, overhead chop) with afterimages, and a tiny piece becomes a chain of itself. GRAB throws are aimed at the nearest enemy.
- **Climbing:** holding ↑ at a blank line hops her up to the next holds automatically.

## 0.6.0 (2026-12-10 23:59 CT): Inner Brain slice
- `start('you')` now plays the full game, **WICk: Inner Brain**. The world is built from `mind/engine.js` (bundled in the module as of today's main) in 5 regions: Wire, Tokens, Memory, 32 Weights layers, Prompt. Recorded traces from `shared/minime-game/traces/conscience` bring it to life. The conscience boss is at the top.
- `start('wick')` (overlay or real-code) is unchanged: she plays her own world or your real code, never the brain game.
- On a win the module sends `onEvent('won', {event:'won', reward:'word:<w>', word, from, question, kept, time_ms, speedrun})`. It shows the win screen for 8 s, then finishes, which sends `end` with points, and hands back to Rules Engine.
- Her kept words are in the game's store under `wick.words`. Rules Engine's keepsake store is the source of truth inside Rules Engine (see the hub note of 2026-12-10 23:50).

## 0.7.0 (2026-12-11): opening, guided start, token guardian
- **Opening:** `start('you')` begins with a cold open. Wick sits at the prompt, red static spreads, then the camera dives to the Wire. It runs 7 s the first time and 5 s after that, and a tap skips it.
- **Corruption to smash:** red static covers real rows of code. Clearing it grows her. Some patches can only be cleared from inside the code (cursor form).
- **Guided first minutes, no text:** the buttons she needs glow. The steps are: smash → a token-mite → climb → dive in and clean a deep patch. Nothing is locked.
- **Token guardian** at the top of Tokens: a long word she really said, fusing in her real BPE merge order. The merges were computed with `engine.js`'s Tokenizer and her `tokenizer.json`. Beating it opens the gate to Memory.
- `start('wick')` is unchanged.

## 0.7.1 (2026-12-11): critic fixes to the opening, guide and guardian
- **Guardian:** after a strike, a piece now hangs at her height for 0.9 s, which is the window to hit back. It also orbits lower, has a visible body, and its HP is capped at 8.
- **Guardian words:** its words are recorded from `engine.js`'s own `bpe()` on her real pre-split, then checked against `encode()`.
- **Opening:**
  - the static is the real corruption patches appearing from the top down;
  - her real console line shows at the top;
  - it lands framed on her and the first patch;
  - on the first run, touching the controls doesn't skip it, and nothing can skip it before 2.5 s.
- **Guide:**
  - the dive step shows "↑ + DODGE" above her;
  - climb arrows sit on a real wall;
  - the mite spawns on screen;
  - DODGE only glows while the mite winds up.

## 0.8.0 (2026-12-11): Memory's guardian, CONTEXT FULL
- **The memory wall:** her memory (1024 slots, `maxT` in `engine.js`) fills on the wall behind her with the words from her recorded runs. Each fill starts by re-reading her system prompt, as after a real `reset()`.
- **Attention beams:** her real attention fires as beams, from the slot she looked back at (her strongest head in layer 17, which is mostly slot 0) through the slot being written. The beams are timed to a 1.2 s pulse and land on it.
- **Corrupted words:** the words she was least sure of (her real top-candidate odds) are written corrupted. They break loose and attack her. They can be juggled and they come back if left alone.
- **Context full:** at 1024 the real line 119 `throw new Error('context full')` fires. An eviction wave sweeps all of Memory, and only being inside the code protects her. Then `reset()` (line 115) clears it.
- **How to win:** the wave has to start with no corrupted words left. Winning opens the gate to Weights.

## 0.9.0 (2026-12-11): Weights' guardian, THE LAST LAYER
- **Body:** a monolith built from the real layer-loop code (`engine.js` lines 121–136). Her 32 recorded layers run up its spine as rungs, and each rung lights as hard as that layer fired, measured against that layer's own strongest recorded firing.
- **Strikes:** each word she chose climbs to the top, where a fist strikes:
  - it **slams** when her last two layers fired above her median (a ring locks onto her, the fist drops, sends shockwaves along the floor, then sticks for a moment so she can hit it);
  - otherwise it **sweeps** across at her height.
- **Phase 2:** the second fist joins, triggered by read-in pieces that fire hard.
- **Phase 3:** the two layers that fired hardest on each word arc out of their rung and down across the arena, labelled DUCK or JUMP.
- **Win:** opens the gate to the Prompt.

## 1.0.0 (2026-12-11): the whole game
- **CONTEXT FULL uses the real full-memory recording.** That's `shared/minime-game/traces/memory/full_1.jsonl.gz`: one conversation from empty memory until `'context full'`, slots 0–1023.
  - Beams point at the real slot she looked back at.
  - The corrupted words are the ones she was least sure of in that conversation.
  - "she says" shows her live reply, including how she loops from about slot 730.
  - At the throw, it shows the question she was reading and never got to answer.
- **The ending:** after the conscience is beaten, a 7.5 s pull-back runs over her whole brain. Clean light runs up every line, she's the prompt cursor again at the top, and it fades to "she is Wick again". The module finishes 8 s after `won`.
- **Words she already has:** the won word now skips any word already in Rules Engine's `wick.rewards.words` (the source of truth), as well as the game's own `wick.words`.
- `engine.js` copy updated to main (the 32-layer header).

## 1.0.1 (2026-12-11): fixes from the v4.55 UAT (purist #14, breaker note)
- **Narrow screens** (under 560 px, e.g. 390×800):
  - the centred status lines (region counter, guardian readouts, memory counter) move below the top HUD band, so they no longer overprint "WICk v…" or the timer;
  - the function ticker is hidden;
  - the right-hand label shortens to "line N".
- **Long lines are clipped to the screen with "…":** the opening console line, her live reply, the conscience's question, the guardian subtitles and the win screen.
- **The memory wall and the last layer's body stay below the HUD band.** The beam's slot label is capped at 13 px, and guardian titles get a dark backing.
- **three.js:** the module still carries its own three.js (r170), and the wire form carries r172; they never share objects. The module now clears and restores three's one-copy flag around its own load, so the "Multiple instances of Three.js" warning no longer appears in either load order (tested: 0 warnings, and the wire form's flag stays '172').

## 1.1.0 (2026-12-11): motion review by Gemini, applied
- **Run:** faster cadence (cadMax 1.85), more forward lean (0.46), bigger arm pump (0.48), higher knee (0.29), elbows tighter.
- **Walk:** more hip sway (hipShiftWalk 0.042, pelvisDropWalk 0.22), and the wrists trail more.
- **Jumps:**
  - snappier gravity (2100 up / 3200 down), with launch speeds scaled so every jump reaches the same height as before;
  - a real tuck at the apex;
  - a deeper landing compression.
- **Dodges:** a dodge out of a run is now a real forward tuck-and-roll (rollT 0.24, rollV 520). A standing or backward dodge stays Eve's evade, now low and leaning into the threat.
- **Climbing and ledges:**
  - mantle: chest over the hands with a press-up and a knee step, and a little longer;
  - hang: shoulder-width grip along the bar;
  - climb hops: one arm reaches high while the opposite knee drives, alternating each hop.
- **Combat:** the launcher is a rising knee with an overhead reach, and punches twist and reach further.
- **Turning:** turn-around force 3400.
- The Motion Lab is not part of this module.

**1.2.0, Take W merged** (2026-12-12, Mini-Me game chat):
- **New moves and systems from Jason's Take W rebuild (with Astra and Gemini):**
  - LIGHT/HEAVY combat and weapons;
  - wall scramble, shimmy, mantle and vault;
  - fighting inside the code;
  - the code-sector practice world;
  - quiet-room pastimes;
  - little-Wick creatures;
  - the credits shooter.
- **Finale:** win → her code pours into the credits → credits → it re-forms into her brain → "she is Wick again" → hand-back. The 8 s hand-back timer starts at the pull-back. `won` (the word reward) still fires at the win.
- **Readouts:** the real readouts from 1.1.0 are back.
- **Idle pilot:** never takes over in the campaign.
- **Solo play** (`start('wick')`) is driven by a planner:
  - goals are explore, scale, weapon, combo, breakfix, pastime, flair, climb, fight, toss and more;
  - it picks by freshness (stored in `minime.plan.1`) and by Jason's `wick.tune` votes on `mini.*` keys;
  - she shows a small `mini.plan → goal` label.
- **Events:** `{event:'move', name, t}` events.
- **Model:** `wick-model-take-g.json`. The previous model file is kept for rollback.
- **Source:** RC101 hub `shared/backups/minime-1.2.0/`. Notes: hub `shared/minime-game/CHANGELOG.md`.

**1.5.0, release 1.4 merged with the 1.2.0 live changes** (2026-12-12, Mini-Me game chat):
- **Game:** Jason's release 1.4 (with Astra and Gemini) adds:
  - the full ascent through her brain, with Rail/Hook/Dive and zoom;
  - Tiny WICk and binary rooms;
  - source-addressed creatures, daemons and wildlife;
  - the prompt fight on her real reply;
  - the five-phase credits.
- **Start card:** `start('you')` with a field opens a two-button card: **Climb her brain** (the 1.4 ascent) or **Inner Brain** (the original campaign with guardians, CONTEXT FULL and her conscience).
- **Both endings:** the win sends `won` (word reward from her real reply, with `campaign:'ascent'` on the climb). Then her code pours into the credits, the credits play, the stream re-forms into her brain, and "she is Wick again". The 8 s hand-back starts there.
- **Kept from 1.2.0:**
  - the pilot never takes over in a campaign;
  - the real readouts in Inner Brain;
  - the idle planner for `start('wick')`;
  - the `{event:'move', name, t}` events;
  - the host-size and field-NaN guards.
- **Boredom routine:** `start('wick', ms, {mood:'bored'})` leans her solo play towards pastimes, exploring and break-and-fix.
- **Telemetry helper:** `telemetry.mjs` is an optional helper for feeding live token, memory and layer events (see hub `shared/minime-game/release-1.5.0/HOST_INTEGRATION.md`). Without it the climb replays her recorded run.

**1.6.0** (2026-12-12, Mini-Me game chat, Jason's 17:07 ask):
- **Start:** `start('you')` goes straight into the newer climb, with no card. The original campaign stays available with `start('you', 0, {campaign:'inner'})`.
- **More of her real recordings in the climb:**
  - Each climb's summit uses a different one of her four recorded question-and-answer runs.
  - Entering a region shows what it really is, with its engine.js lines.
  - At the console, her recorded top-5 next-word choices are shown for the word she's printing.
  - After the win, one of her recorded replies to herself for that question appears (from the Inner Brain conscience traces).
- **Hosted without the live model** (most visitors): the climb replays her recording until real host text arrives, so the prompt fight always has words. Labels say REPLAY or HOST truthfully.

**1.7.0** (2026-12-12): **adaptive soundtrack**, from the spec Jason brought (written with Gemini).
- It is an original procedural Web Audio score with no audio files, inspired in mood by NieR:Automata.
- It has five layers chosen from real game state: the music box in the quiet room, glass piano and voice while climbing (richer as her mass grows), a low-pass mix in caret and binary dives with bit chimes, an ostinato with percussion in combat and at the summit, and credits that move from solo piano to a swell of one voice per echo.
- It shares the game's AudioContext and plays only when the player drives; her solo play in Rules Engine stays silent.
- A ♪ button mutes it, and the choice is remembered (`minime.music`).

**1.8.0** (2026-12-13): **trips during her solo play**, Jason's request through the Rules Engine chat.
- **Trips:** the little her crosses the whole field. She climbs a code column, fights the small enemies on the way, tears out 1–3 real blocks (`code.rip`), and carries them back to a physics pile in front of Wick's emitter. The pile stacks, and blocks get knocked about when she runs into them.
- **Events:** `{event:'deliver', name, x, y}` for each block dropped, and `{event:'pile', blocks:[{name,x,y}], x, y}` when the haul is done (or when her visit ends mid-haul).
- **Host method:** `mm.pileDone()` clears the pile after Wick inspects and restores the blocks.
- **Other goals:** prompt fights (small enemies carrying words from her recorded replies) and rewrites (climb in, dive in as the caret, edit).
- **Weighting:** trips lead most visits.
- **Labels:** the host option `labels:false` hides the plan label and combo words. The prompt words stay, because they are the enemies.

**1.9.0** (2026-12-13): the **test slice** for the new core, `start('you', 0, {campaign:'inner', slice:true})`. It is played full screen at `/minime-slice/`.
- **Controls:** overlaid, see-through controls with four fixed buttons: LIGHT, HEAVY, JUMP and DIVE, plus GRAB, which only appears when something is in reach.
- **DIVE:** jumps into the nearest text; JUMP or DIVE pops back out. With no text in reach, DIVE is a roll.
- **Level:** the Inner Brain level from the Wire up the tokens floor to its guardian, then an end card.
- **Everything else** in Rules Engine is unchanged; the slice is inert unless asked for.

**1.10.0** (2026-12-13): test-slice revision after Jason's UAT.
- **Camera:** further out, further still while climbing or moving fast, close in when she's in the text. She sits higher on the screen, clear of the controls.
- **Controls:** a smaller, tighter cluster in the corners.
- **Idle:** no idle routine, and no quiet-room music, until 25 s without input.
- **HEAVY in the text:** a three-hit edit burst.
- **Fights:** LIGHT and HEAVY turn her to the nearest creature in reach and carry her onto it.
- **Tiny WICk:** the handheld's Tiny WICk is off in the slice.
- **Run:** less head whip (it looked like a head-bang). This applies everywhere.

**1.11.0** (2026-12-13): slice revision after UAT 3.
- **Buttons:** JUMP and DIVE on the bottom row, LIGHT and HEAVY on top.
- **Camera:** it follows her caret in the text, keeps up faster, and is pulled back further (×0.64, or ×0.54 when climbing or fast, ×0.9 in the text).
- **Leaving the text:** holding the stick against the edge of a block pops her out that way.
- **Run:** her arms swing more from the shoulder.

**1.12.0** (2026-12-13): slice revision after UAT 4.
- **Stick:** lower and further left, mirroring the button cluster.
- **Music:** one soundtrack; idle no longer switches songs.
- **Arms:** they swing like a pendulum from the shoulder, with less elbow pumping.
- **Slow walk:** softer heel-toe, a smaller dip on each step, a little quicker.
- **Leaving the text:** pushing down at the bottom of a block drops her out downward.
- **Idle director:** she stands around for 9–16 s, then does one random routine at a random moment, then stands again. Routines: her phone, tai chi, kata, skeleton dance, backflip, sitting, petting.
- **New phone routine:** she types little texts to herself (fragments of her recorded replies) and sends emoji.

**1.64.3, out on the prompt line** (changed in Rules Engine's own chat for v6.13, 2026-12-27; the whole change is one script, `minime_patch.py`, in the RC101 hub under `shared/rules-engine-register/v613/`):
- `placeAt` on real code uses the page, not a camera that hasn't moved yet: she appears where she was asked to.
- `act({do:'climb', y})` takes her up her code to host height `y`; `act({do:'drop'})` brings her down to the floor.
- `code.geo().ledge` (`{x, y, w}`) gives her one solid line above the code to walk on.
- As an overlay: one ripper at a time and half as wide, no red flash over the whole screen, and she can't leave the sides.
- A run no longer stays in memory after it ends (it kept wrapping the page's canvas `arc()` and left names and listeners on the window).

**1.64.3-home.6+self-study.1, In Her Mind** (changed in Rules Engine's own chat for v6.22, 2026-12-30; the whole change is one script, `minime_patch.py`, in the RC101 hub under `shared/rules-engine-register/v622/mm/`, run on Astra's `1.64.3-home.5+self-study.1`). From Jason's notes after an evening with her: "she got stuck eventually… some of the answers aren't fully displayed that she's asking and fighting against and the end music kept playing whenever I went back to rules engine".
- **Stuck:** in his 02:28 run she hung under a ceiling in THE BRAIN from 170 s to 213 s with no change of state. The driver that plays for her (`mindDrive`) had no way to let go of a ceiling. Now, hanging for more than a second and a half, she pulls up or vaults; still there after four seconds, she lets go. Test (`hang_test.js`, the module's own driver with a stand-in body, 30 runs of 45 s): before, 0 presses; after, first press at 2.57 s at the latest.
- **Answers cut off:** in the prompt-line battle her answer is drawn upward from the line, and her two longest recorded answers are six or seven lines on a phone, so the first lines went off the top (first line at y −24 in the test browser at 360×674). Now only the lines that fit are shown (the ones being typed, then the ones being fought), with a small ▴ or ▾ when there is more. Every word still comes at her in its turn. The round buttons along the top go faint while the battle is on and still work. Test (`answer_test.js`): 8 of 8.
- **Music after leaving:** the score (`MM_SCORE`) was never stopped when the game was taken down. Now teardown stops and mutes it. Test: notes started by the game in the eight seconds after leaving, 16 to 29 before, 0 after.
- `version.json` carries the version; the module itself has no version string.
