# WICk: Inner Brain (standalone game, slice 1.2)

Made by the Mini-Me game chat; built here unchanged from the hub backup `shared/backups/minime-wickgame-2026-12-10_2350`, plus one file, `src/99_host.js` (the Rules Engine host bridge):
- inside a frame, every game event goes to the page as `{innerbrain: <event>, d}` (`ready`, `won`, ...);
- the page can send `{innerbrainHost: 'words', words: [...]}` so the game doesn't award a word she already has.

Rules Engine opens it with `inner brain` and keeps her won words in `localStorage 'wick.rewards'`.
The living brain is replayed from real recordings of Wick's own brain (`shared/minime-game/traces/conscience` in the hub).
