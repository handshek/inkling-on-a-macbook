# Speed, round 1: generic prompts

Generated from the raw run logs (not included here). Temperature 1.0, top-p 1.0, top-k 0, 256 generated tokens per run, one request at a time, configs alternated every round. Timing is client-side (see `scripts/bench.py`). Base Apple M5, 32 GB, on battery.

### Short context (~500–700 prompt tokens; code + prose prompts pooled)

| config | runs ok / total | generation tok/s median (range) | prompt tok/s median (range) | time to first token s median (range) | prompt tokens | drafts accepted |
|---|---:|---:|---:|---:|---:|---:|
| BASELINE  LM Studio · Q4_K_M GGUF (`lms-q4km-default`) | 10 / 10 | 24.6 (23.6–24.8) | 190.5 (179.5–196.7) | 3.2 (2.7–3.8) | 527–683 | – |
| Unsloth llama.cpp fork · same Q4_K_M (`fork-q4km`) | 10 / 10 | 24.3 (22.5–24.8) | 246.0 (232.8–257.1) | 2.5 (2.1–2.9) | 528–682 | – |
| Unsloth fork · Unsloth UD-Q4_K_XL (`fork-q4kxl`) | 10 / 10 | 21.4 (20.5–22.2) | 234.2 (216.9–246.9) | 2.5 (2.2–3.1) | 529–685 | – |
| Unsloth fork · Q4_K_M + DSpark drafter (`fork-q4km-dsparkold2`) | 10 / 10 | 22.5 (19.9–30.2) | 235.6 (230.3–242.7) | 2.5 (2.2–2.9) | 528–684 | 1399/2289 (61%) |
| oMLX · oQ4e pack, no speculation (`omlx-oq4e-nomtp`) | 10 / 10 | 24.9 (23.3–25.5) | 352.4 (274.0–443.0) | 1.6 (1.3–2.2) | 528–683 | – |
| WINNER  oMLX · oQ4e pack + MTP depth 2 (`omlx-oq4e-mtp2`) | 10 / 10 | 26.3 (24.7–29.2) | 325.3 (288.6–450.4) | 1.6 (1.3–2.2) | 528–682 | 1093/1577 (69%) |
| FAST MODE  oMLX · 4-bit-attention repack + MTP 2 (`omlx-attn4-mtp2`) | 10 / 10 | 28.8 (26.6–32.5) | 366.4 (267.4–456.6) | 1.6 (1.3–2.6) | 528–683 | 1084/1502 (72%) |

### Long context (19.5k prompt tokens; the long_16k prompt file)

| config | runs ok / total | generation tok/s median (range) | prompt tok/s median (range) | time to first token s median (range) | prompt tokens | drafts accepted |
|---|---:|---:|---:|---:|---:|---:|
| BASELINE  LM Studio · Q4_K_M GGUF (`lms-q4km-ctx40k`) | 5 / 5 | 20.6 (20.4–20.8) | 132.9 (130.5–134.2) | 146.8 (145.3–149.5) | 19504–19507 | – |
| WINNER  oMLX · oQ4e pack + MTP depth 2 (`omlx-oq4e-mtp2`) | 5 / 5 | 20.3 (19.8–21.4) | 389.2 (357.7–414.5) | 50.1 (47.1–54.5) | 19504–19505 | 643/997 (64%) |
| FAST MODE  oMLX · 4-bit-attention repack + MTP 2 (`omlx-attn4-mtp2`) | 5 / 5 | 22.9 (20.4–25.2) | 403.7 (378.9–423.4) | 48.3 (46.1–51.5) | 19504–19507 | 662/929 (71%) |
