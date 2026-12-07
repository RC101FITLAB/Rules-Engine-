# WICk at play

Open `index.html` from the extracted folder. The separate pocket edition embeds smaller videos and runs as one HTML file offline.

| Mode | How to play |
| --- | --- |
| Free play | Touch her hair, face, hand or body. Hold still, give a slow stroke, double-tap, wiggle her, or drag and release. Release speed changes both her momentum and the pool of performances. Tap **Projection trick** for an interactive cameo. Every third double-tap also invites one. |
| Catch | Grab the glowing ball and flick it toward WICk. She catches it, changes to a return gesture and sends it back. Catch her return to score. |
| Bank shot | Flick the ball into an arc that comes down through the hoop. Side-wall banks count. Each basket moves the hoop to the opposite side. |
| Echo lights | Watch her light up a pattern, then repeat it on the three pads. Each successful round adds one step. A miss replays the same sequence. Keys 1, 2 and 3 also work when the stage has focus. |

## Acting and timing

The pack includes 16 new touch and game performances, the 24 existing Living Idles takes and all eight interactive Projection Play gags. The 33 input and game events have 378 event-specific opening and follow-through choices. Deduplicating identical pairs across events gives 224 distinct ordered pairs. A new input can interrupt a pair. A catch hands control to a serve on its own schedule.

The 16 new MP4s are silent H.264 at 720 × 1280 and 24 fps. Each contains 157 frames with six neutral rest frames at each end. You can play them as standalone one-shots. `manifest.json` gives the accent frame for each performance and palm keyframes for the three catches and two passes. Frame numbers start at zero. Palm coordinates are fractions of portrait width and height from the top left.

The playground starts action clips shortly before their accents and blends from the last displayed portrait. It samples release velocity from the last 140 ms, runs physics at a fixed 120 Hz, and anchors the ball to the visible catch or pass. If a serve is interrupted or its video is slow to load, a timer keeps the ball in play. Scores and recent-clip history last for the mounted session.

## Mount in Rules Engine

Serve the directory together. Let the canvas use a 20:27 aspect ratio. The returned player manages its own pointer capture.

```js
import {mountPlayground} from './Touch_Lab/playground.mjs';

const base = new URL('./Touch_Lab/', document.baseURI);
const manifest = await fetch(new URL('manifest.json', base)).then(r => r.json());
const stage = mountPlayground(document.querySelector('#wick-playground'), manifest, {
  asset: path => new URL(path, base).href,
  onEvent: event => console.debug(event.event, event.opening, event.followThrough)
});
stage.select('catch');
```

Use `select('touch' | 'catch' | 'hoops' | 'echo')` to choose a mode. `setIdleMood('waiting' | 'listening' | 'curious' | 'playful')` uses the existing Living Idles selector. `playTrick('glass')` starts a specific projection gag in Free play. Omitting the ID chooses one outside the recent four.

For a silent performance from another batch, call `stage.perform({id, file, frames, accentFrame}, onComplete)`. Supply the clip’s actual frame count at 24 fps and a resolvable file URL. The game clock pauses for the take, and touch control returns when it finishes. For voiced lines, live-word cues and costumed performances, call `stage.suspend()` and hide its canvas while the host owns WICk. Show the canvas and call `stage.resume()` when done. Dispose the instance with `stage.destroy()`.

## Reuse the reactions on the everyday hologram

`bridge.mjs` can drive the existing portrait player without mounting the games. Supply a `play(recipe)` callback that sends `recipe.first` and, if the action is still current, `recipe.second` to that player. The `light` field names the projection effect. Supply `available()` using the host’s speech, wardrobe and scripted-performance state.

Call `bridge.fromGrip(this.vel, this.F.host.clientWidth)` from the existing emitter-grip release handler after it has discarded a stale velocity. It accepts the host’s displacement per 16 ms and normalizes for stage width. Call `bridge.react('lift')` on grip acquisition or `bridge.portraitTap(x, y)` for an ordinary body tap, using coordinates normalized to the body rectangle. Keep the host’s existing pinch, resize, costumed taps and live-word priorities. For a host that already calculates impacts, pass `wall`, `floor`, or `ceiling` when contact occurs.

The modules and relative assets are bundled for Claude to integrate. The phone sampler is a self-contained copy of the same runtime.
