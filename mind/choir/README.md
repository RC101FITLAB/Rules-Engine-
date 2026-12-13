# WICk Angel Choir samples

`choir-samples.js` holds seven PCM choir multisamples from **TimGM6mb** (copyright 2004 Tim Brechbill, 2010 David Bolton), licensed **GPL-2** (see `COPYING` and `NOTICE`). `extract.py` rebuilds the bank from the TimGM6mb soundfont.

Rules Engine loads this file on demand into its choir worker, so the sampled sections blend with the twelve synthesized singers. If it can't load, the synthesized singers sing alone. The choir itself (AC1 profile, `choir.js`) came from the WICk Angel Choir handoff (Astra/Gemini).
