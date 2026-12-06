# Wick's emoji

A tiny word-conditioned diffusion model (about 2.5 million weights, 32x32 colour) that lets Wick draw new emoji, a step at a time, in the field.

- `prep.py` builds the training set: **Noto Emoji** pictures (Google, Apache License 2.0) and **Twemoji** pictures (Twitter, Inc. and other contributors, CC BY 4.0), each paired with the words of its English name and aliases.
- `train.py` trains it (cosine schedule, v target, classifier-free guidance by dropping the words one time in eight; people's many skin-tone and gender variants are weighted down so animals, food and things are seen as often).
- `export.py` writes `model/wick-emoji.onnx`, `model/words.bin`, `model/vocab.json` and a sample sheet `model/samples.png`.
- The `emoji-train` workflow runs all three on GitHub's free CPU runner (about 5.5 hours) and commits `model/`.

Credits: Noto Emoji, Copyright Google LLC, Apache License 2.0. Twemoji graphics, Copyright Twitter, Inc. and other contributors, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). The model learned from these; what it draws is new.
