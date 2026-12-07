# Wick's translator (the meaning model)

all-MiniLM-L6-v2 from sentence-transformers (Apache-2.0), quantized ONNX export by Xenova. It turns a sentence into 384 numbers that sit close together when two sentences mean the same thing. Wick uses it to turn your question into the 20 questions engine's closest question.

The files are fetched by `.github/workflows/meaning-model.yml` from https://huggingface.co/Xenova/all-MiniLM-L6-v2, with checksums in SHA256SUMS.
