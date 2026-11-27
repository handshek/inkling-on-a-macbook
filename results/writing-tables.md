# Writing benchmark tables

117 test texts, one rewrite per model per text. "Send as is" is the share of rewrites a blind judge would send unedited, averaged over two judges (Gemini 4 Carbon and Claude). Intervals are 95% bootstrap intervals over items. "Hard-check fails" are rule checks in code.

### Quality and speed, all 117 items

| contestant | n | send as is, % (95% CI) | usable after light edit, % | overall 1–5 (95% CI) | hard-check fails | median / p90 total s | median time to first word s |
|---|---:|---:|---:|---:|---:|---:|---:|
| Inkling local, thinking off | 117 | 87% (81–92) | 94% (90–98) | 4.74 (4.65–4.81) | 1 / 117 | 2.0 / 2.8 | 0.9 |
| Inkling local, thinking off, temp 0.3 | 117 | 88% (82–93) | 95% (92–99) | 4.78 (4.72–4.84) | 1 / 117 | 1.9 / 2.5 | 0.8 |
| Inkling local, effort none (still thinks) | 117 | 88% (84–93) | 97% (95–99) | 4.78 (4.73–4.83) | 1 / 117 | 14.4 / 27.5 | 13.4 |
| Inkling local, effort low | 117 | 89% (84–94) | 97% (95–100) | 4.79 (4.73–4.84) | 0 / 117 | 10.8 / 20.1 | 10.0 |
| Qwen 3.7 Flash (app default) | 117 | 74% (67–81) | 92% (87–96) | 4.60 (4.50–4.69) | 8 / 117 | 1.4 / 1.9 | 1.2 |
| Inkling 2 Mini via OpenRouter (hosted 4-bit) | 117 | 77% (70–83) | 92% (88–96) | 4.64 (4.55–4.72) | 2 / 117 | 1.5 / 1.8 | 1.2 |
| DeepSeek V4 Flash (cheap, app favorite) | 117 | 76% (68–83) | 90% (86–94) | 4.65 (4.54–4.75) | 3 / 117 | 1.3 / 2.0 | 1.1 |
| GPT-6.2 Sol (frontier, minimal reasoning) | 117 | 91% (86–95) | 99% (97–100) | 4.82 (4.77–4.87) | 1 / 117 | 2.2 / 3.6 | 1.8 |

### Same thing, per judge

| contestant | gemini-4-carbon: send % / overall | claude: send % / overall |
|---|---:|---:|
| Inkling local, thinking off | 83% / 4.68 | 91% / 4.79 |
| Inkling local, thinking off, temp 0.3 | 85% / 4.71 | 92% / 4.84 |
| Inkling local, effort none (still thinks) | 82% / 4.72 | 95% / 4.84 |
| Inkling local, effort low | 85% / 4.74 | 94% / 4.84 |
| Qwen 3.7 Flash (app default) | 67% / 4.55 | 81% / 4.65 |
| Inkling 2 Mini via OpenRouter (hosted 4-bit) | 70% / 4.56 | 84% / 4.72 |
| DeepSeek V4 Flash (cheap, app favorite) | 71% / 4.60 | 80% / 4.70 |
| GPT-6.2 Sol (frontier, minimal reasoning) | 87% / 4.81 | 95% / 4.83 |

### Criteria (mean of judges, 1–5)

| contestant | meaning | mode | voice | fluency | clean |
|---|---:|---:|---:|---:|---:|
| Inkling local, thinking off | 4.80 | 4.50 | 4.72 | 4.73 | 4.92 |
| Inkling local, thinking off, temp 0.3 | 4.88 | 4.53 | 4.79 | 4.74 | 4.96 |
| Inkling local, effort none (still thinks) | 4.88 | 4.56 | 4.74 | 4.73 | 5.00 |
| Inkling local, effort low | 4.86 | 4.58 | 4.74 | 4.77 | 5.00 |
| Qwen 3.7 Flash (app default) | 4.74 | 4.22 | 4.50 | 4.65 | 4.89 |
| Inkling 2 Mini via OpenRouter (hosted 4-bit) | 4.76 | 4.34 | 4.57 | 4.63 | 4.90 |
| DeepSeek V4 Flash (cheap, app favorite) | 4.79 | 4.15 | 4.67 | 4.71 | 4.93 |
| GPT-6.2 Sol (frontier, minimal reasoning) | 4.94 | 4.68 | 4.55 | 4.96 | 4.98 |

### Paired against Qwen 3.7 Flash (app default) (same item, overall score)

| contestant | n | better | same | worse | mean difference in overall (95% CI) | difference in send-as-is, points (95% CI) |
|---|---:|---:|---:|---:|---:|---:|
| Inkling local, thinking off | 117 | 51 | 37 | 29 | +0.14 (+0.02 to +0.25) | +13 (+4 to +21) |
| Inkling local, thinking off, temp 0.3 | 117 | 53 | 38 | 26 | +0.18 (+0.08 to +0.28) | +14 (+6 to +22) |
| Inkling local, effort none (still thinks) | 117 | 54 | 35 | 28 | +0.18 (+0.09 to +0.28) | +14 (+7 to +23) |
| Inkling local, effort low | 117 | 52 | 33 | 32 | +0.19 (+0.09 to +0.30) | +15 (+7 to +24) |
| Inkling 2 Mini via OpenRouter (hosted 4-bit) | 117 | 46 | 32 | 39 | +0.04 (-0.07 to +0.15) | +3 (-6 to +12) |
| DeepSeek V4 Flash (cheap, app favorite) | 117 | 43 | 46 | 28 | +0.05 (-0.02 to +0.12) | +2 (-6 to +8) |
| GPT-6.2 Sol (frontier, minimal reasoning) | 117 | 58 | 29 | 30 | +0.22 (+0.12 to +0.34) | +17 (+8 to +25) |

### Other paired comparisons (first minus second, same items)

| comparison | n | better | same | worse | overall difference (95% CI) | send-as-is difference, points (95% CI) |
|---|---:|---:|---:|---:|---:|---:|
| Inkling local, thinking off vs Inkling 2 Mini via OpenRouter (hosted 4-bit) | 117 | 43 | 52 | 22 | +0.10 (+0.04 to +0.16) | +10 (+4 to +16) |
| Inkling local, thinking off vs GPT-6.2 Sol (frontier, minimal reasoning) | 117 | 32 | 34 | 51 | -0.09 (-0.18 to -0.00) | -4 (-11 to +3) |
| Inkling local, thinking off vs Inkling local, effort low | 117 | 27 | 51 | 39 | -0.06 (-0.12 to +0.00) | -3 (-8 to +3) |
| Inkling local, thinking off vs Inkling local, effort none (still thinks) | 117 | 38 | 37 | 42 | -0.05 (-0.14 to +0.03) | -2 (-8 to +4) |
| Inkling local, thinking off, temp 0.3 vs Inkling local, thinking off | 117 | 25 | 78 | 14 | +0.04 (-0.01 to +0.11) | +1 (-2 to +5) |
| Inkling local, thinking off vs DeepSeek V4 Flash (cheap, app favorite) | 117 | 43 | 38 | 36 | +0.08 (-0.02 to +0.19) | +11 (+3 to +19) |

### Send as is, by app mode (mean of judges; n items in header)

| contestant | quick (63) | casual (8) | professional (8) | confident (8) | concise (8) | reply (22) |
|---|---:|---:|---:|---:|---:|---:|
| Inkling local, thinking off | 90% | 100% | 100% | 75% | 81% | 75% |
| Inkling local, thinking off, temp 0.3 | 89% | 94% | 100% | 88% | 94% | 77% |
| Inkling local, effort none (still thinks) | 92% | 100% | 75% | 94% | 94% | 75% |
| Inkling local, effort low | 94% | 100% | 94% | 94% | 75% | 73% |
| Qwen 3.7 Flash (app default) | 80% | 94% | 81% | 25% | 88% | 59% |
| Inkling 2 Mini via OpenRouter (hosted 4-bit) | 85% | 62% | 81% | 69% | 94% | 55% |
| DeepSeek V4 Flash (cheap, app favorite) | 90% | 94% | 75% | 12% | 75% | 52% |
| GPT-6.2 Sol (frontier, minimal reasoning) | 91% | 100% | 88% | 81% | 88% | 93% |

### Send as is, by hard-case tag

| contestant | looks like an instruction/question (17) | distinctive voice (17) | Hinglish (4) | Indian English (6) | non-native English (4) | very short (9) | long (250+ words) (4) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Inkling local, thinking off | 88% | 94% | 88% | 50% | 62% | 94% | 75% |
| Inkling local, thinking off, temp 0.3 | 88% | 88% | 88% | 50% | 62% | 94% | 62% |
| Inkling local, effort none (still thinks) | 88% | 94% | 75% | 83% | 88% | 94% | 75% |
| Inkling local, effort low | 94% | 91% | 88% | 75% | 88% | 94% | 75% |
| Qwen 3.7 Flash (app default) | 74% | 88% | 38% | 83% | 100% | 100% | 50% |
| Inkling 2 Mini via OpenRouter (hosted 4-bit) | 76% | 74% | 62% | 50% | 75% | 100% | 62% |
| DeepSeek V4 Flash (cheap, app favorite) | 76% | 100% | 62% | 67% | 100% | 94% | 88% |
| GPT-6.2 Sol (frontier, minimal reasoning) | 100% | 91% | 100% | 58% | 100% | 100% | 38% |

### Thinking-effort subset (32 items, every contestant on the same items)

| contestant | n | send as is % (95% CI) | overall | hard fails | median total s |
|---|---:|---:|---:|---:|---:|
| Inkling local, thinking off | 32 | 88% (75–97) | 4.75 (4.58–4.88) | 1 | 2.1 |
| Inkling local, thinking off, temp 0.3 | 32 | 89% (78–98) | 4.79 (4.65–4.90) | 1 | 2.0 |
| Inkling local, effort none (still thinks) | 32 | 89% (78–97) | 4.81 (4.69–4.91) | 1 | 14.3 |
| Inkling local, effort low | 32 | 92% (84–98) | 4.83 (4.74–4.90) | 0 | 11.0 |
| Qwen 3.7 Flash (app default) | 32 | 66% (52–80) | 4.54 (4.30–4.73) | 2 | 1.5 |
| Inkling 2 Mini via OpenRouter (hosted 4-bit) | 32 | 66% (50–81) | 4.47 (4.28–4.65) | 2 | 1.5 |
| DeepSeek V4 Flash (cheap, app favorite) | 32 | 70% (55–84) | 4.56 (4.29–4.76) | 2 | 1.3 |
| GPT-6.2 Sol (frontier, minimal reasoning) | 32 | 98% (95–100) | 4.88 (4.82–4.94) | 0 | 2.3 |
| Inkling local, effort medium | 32 | 92% (83–98) | 4.86 (4.78–4.92) | 0 | 13.3 |
| Inkling local, app body unchanged (effort high) | 32 | 89% (78–97) | 4.82 (4.71–4.91) | 1 | 20.5 |
