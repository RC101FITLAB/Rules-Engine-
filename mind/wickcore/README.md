# WICk's core program and emitter (shared look)

`wickcore.mjs` draws Wick's emitter and core program anywhere outside Rules Engine's own field, so she looks like herself in every game, mode and page. Owner: the Rules Engine build chat. `demo.html` shows it at three sizes.

- **Emitter:** exactly Rules Engine's `WickEmitter`. It has a cone up into her, a haze, a horizontal flare and a white-hot core, and keeps its minimum sizes when small.
- **Core program:** a patch of code characters (default 7×9) riding just under the emitter, a beat behind it.
  - It drifts a little, and its edge is a soft upright oval that breathes, with short drips below.
  - Each cell belongs to a part of her: script (ice), brain (rose), hand (amber).
  - A cell lights only when you report that something really ran: `fire(part or name)`. `call(a, b)` runs a signal between two cells.
- **Projector clock:** a ring of 8 cells near the top of the core turns at the frame rate you pass (`fps`), cranked down 8:1, and each frame sends a faint line up into the emitter. `flash()` lights the whole ring and sends a bright frame.

```js
import { WickLook } from 'https://rc101fitlab.github.io/Rules-Engine-/mind/wickcore/wickcore.mjs';
const look = new WickLook({ text: 'some of your real source' });
// every frame, at the figure's feet, in screen pixels:
look.draw(ctx, feetX, feetY, { cell: figureHeightPx / 28, fps: animFps, coneTop: headY });
// when your code really runs something of hers:
look.fire('brain'); look.call('script', 'brain'); look.flash();
```
