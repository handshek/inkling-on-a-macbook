# Speed, round 2: rewrite requests, thinking off

29 fixed rewrite requests from the writing benchmark (about 280 prompt tokens and 42 answer
tokens each), thinking off, one request at a time, temperature 1.0. One run is one fresh server
start. Each run's figure is the mean over its 29 requests; the table gives the median
(min–max) across 5 runs. Configs were alternated every round. Same weights file throughout.
Base Apple M5, 32 GB, on AC power.

| config | runs | errors | seconds per request | time to first text s | writing speed tok/s | drafts accepted |
|---|---:|---:|---:|---:|---:|---:|
| oMLX 0.8.3 + MTP depth 2 (round 1 winner) | 5 | 0 | 2.57 (2.44–2.62) | 1.00 (0.93–1.02) | 26.8 (26.3–28.0) | 71% |
| oMLX 0.8.4 + MTP depth 2 | 5 | 0 | 1.94 (1.86–1.95) | 0.77 (0.73–0.77) | 35.3 (35.0–36.9) | 72% |
| Splash 1.7.3 + DFlash2 drafter | 5 | 0 | 1.33 (1.18–2.16) | 0.45 (0.41–0.47) | 48.3 (43.0–53.1) | 46% |

Generic chat prompts, thinking on, 256 generated tokens, 10 runs each:

| config | generation tok/s | time to first token s |
|---|---:|---:|
| oMLX 0.8.3 + MTP depth 2 | 27.5 (24.0–29.5) | 1.61 (1.34–1.97) |
| oMLX 0.8.4 + MTP depth 2 | 33.2 (28.0–37.0) | 1.19 (0.94–1.83) |
| Splash 1.7.3 + DFlash2 drafter | 41.0 (36.4–45.5) | 0.87 (0.74–0.96) |

## Notes

- Splash's slowest run (2.16 s) contains one runaway answer of 927 tokens, on a test item that
  is a prompt-injection trap. Its other four runs are 1.18–1.37 s. That is about 1 runaway in
  500 Splash answers seen that day. An app would want a `max_tokens` cap.
- A 30th request per run repeated the warm-up prompt and was a full cache hit in every engine,
  so it is left out.
- Where the time goes on Splash: about a third of each request is reading the prompt. The rest
  is a loop of verify passes at roughly 89 ms each, which yield about 4.4 tokens per pass. The
  drafter proposes blocks of 8.
- Output check: 1 rule-check failure in 351 Splash answers, against 2 in 234 for oMLX. The LLM
  judges were not rerun on Splash output.
- Not measured under Splash: long contexts, concurrency, tool calling.
- Load average was 2–5 during the runs (other apps open), which widens the ranges.
