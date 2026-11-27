# Inkling on a MacBook

Notes and results from a few days of running Thinking Machines' **Inkling 2 Mini** on one
laptop: a base Apple M5 MacBook with a 10-core GPU and 32 GB of memory.

## What this is

I am new to machine learning and I work alone. I did not write this code by hand. I directed
AI coding agents (Claude) to build the benchmarks and take the measurements, and I chose the
questions. I am learning the concepts from the notes the agents wrote for me along the way.

This repo is a short summary. The working repo is private because it contains the prompts of
an app I am building and test data I cannot redistribute. Every number here is copied from a
results file in that repo, and the main tables are in [`results/`](results/).

What exists so far:

1. Inkling 2 Mini running about twice as fast on this Mac as where I started.
2. A writing benchmark that asks whether local Inkling is good enough for my rewriting app.
3. A few creative-coding samples written by Inkling.
4. A distillation of Inkling into a 2B model, with the data done and training in progress.

## Making Inkling 2 Mini fast on a base M5

| step | setup | speed |
|---|---|---:|
| Start | LM Studio, Q4_K_M GGUF | 24.6 tok/s (23.6–24.8, 10 runs) |
| Round 1 | oMLX 0.8.3, MTP speculative decoding at depth 2 | 26.3 tok/s (24.7–29.2, 10 runs) |
| Round 2 | Splash 1.7.3 with the DFlash2 drafter | 48.3 tok/s (43.0–53.1, 5 runs) |

The first two rows were measured on generic chat prompts with 256 generated tokens. The third
was measured on short rewrite requests with thinking off, so the rows are not a strict
like-for-like. On the same rewrite requests, round 1's setup did 26.8 tok/s (26.3–28.0), which
makes the fair comparison 26.8 → 48.3 tok/s, or 2.57 s → 1.33 s per request (1.9×). On generic
chat with thinking on, the same change gave 27.5 → 41.0 tok/s.

How it went:

- **Round 1 was a small win, +7%.** Other files and engines landed between 21.4 and 24.9
  tok/s. Before running anything, the agent worked out a ceiling from memory bandwidth: to
  write one token the GPU has to read every weight that token uses, and the chip can only read
  so fast. Apple quotes 153 GB/s for this chip; we measured about 120 GB/s. That told us early
  that doubling was not available from a better file or engine alone.
- **Speculative decoding is what moved it.** A small drafter guesses the next few tokens and
  the big model checks them in one pass. MTP at depth 2 got 69% of its drafts accepted.
- **Round 2 used a better drafter.** DFlash2 proposes blocks of 8 tokens, and Splash gets about
  4.4 tokens out of each verify pass where the earlier setup got 2.4. The weights file is the
  same.
- **Why it is not faster still.** Each verify pass costs about 89 ms, set by memory bandwidth,
  and about a third of every request is reading the prompt.

Caveats: one machine. Round 2 was measured on short rewrite requests and two chat prompts
only. One Splash answer in about 500 ran away to 927 tokens. The LLM judges from the writing
benchmark were not rerun on Splash output; "same quality" rests on rule checks and on the
weights being identical.

Tables: [`results/speed-round1.md`](results/speed-round1.md),
[`results/speed-round2.md`](results/speed-round2.md). Method: [`scripts/`](scripts/).

## A writing benchmark for a rewriting app

I am building a small app that rewrites text you have typed. It has six modes: Quick,
Reply, Casual, Professional, Concise and Confident. The question was whether local Inkling
could power it instead of a hosted model.

Method, in plain words:

- 117 test texts written for the benchmark, with no real user data. They cover typos,
  non-native English, Hinglish, very short and very long inputs, names, links and numbers, and
  texts that look like a question or an instruction and must be rewritten, not answered.
- Every model got the app's real prompt for each text and produced one rewrite.
- Each rewrite was scored three ways: rule checks in code (did it drop a name, add a preamble,
  answer the question), and two blind LLM judges from different model families (Gemini 4
  Carbon and Claude). Model names were removed and the order shuffled.
- The headline number is "send as is": the share of rewrites a judge would send without
  touching, averaged over the two judges.

| model | send as is (95% CI) | usable after light edit | overall 1–5 | rule-check fails | median seconds |
|---|---:|---:|---:|---:|---:|
| Inkling local, thinking off | 87% (81–92) | 94% | 4.74 | 1 / 117 | 2.0 |
| Inkling local, effort low | 89% (84–94) | 97% | 4.79 | 0 / 117 | 10.8 |
| Qwen 3.7 Flash (app default) | 74% (67–81) | 92% | 4.60 | 8 / 117 | 1.4 |
| Inkling 2 Mini via OpenRouter (hosted 4-bit) | 77% (70–83) | 92% | 4.64 | 2 / 117 | 1.5 |
| DeepSeek V4 Flash | 76% (68–83) | 90% | 4.65 | 3 / 117 | 1.3 |
| GPT-6.2 Sol (frontier, minimal reasoning) | 91% (86–95) | 99% | 4.82 | 1 / 117 | 2.2 |

Paired on the same items, local Inkling with thinking off is +13 points over Qwen 3.7 Flash
(95% CI +4 to +21) and −4 points against GPT-6.2 Sol (−11 to +3). Full tables, including
per-judge and per-mode numbers: [`results/writing-tables.md`](results/writing-tables.md).

![Send-as-is rate per model](images/writing-quality.png)

![Speed against quality](images/writing-speed-vs-quality.png)

Caveats, which matter:

- One of the two judges is the same agent that built the benchmark, scoring blind.
- Each model got one sample per item. Re-running one config with a different seed moved its
  score by 5 points on one judge.
- The fair reading is that local Inkling is at least as good as Qwen 3.7 Flash at this job and
  probably somewhat better. The 13-point gap is less sure than it looks.
- It is weaker on Reply mode (75% on 22 items) and on Indian English (50% on 6 items).
- Turning thinking on cost 9 to 12 more seconds per rewrite for a gain I could not measure.

## Creative coding samples

A side test: ask Inkling for a single self-contained HTML page (canvas, SVG or CSS) and
screenshot what it renders. These are Inkling 2 Mini's outputs, run locally.

| | |
|---|---|
| ![Isometric night city](images/inkling-city.jpg) | ![Koi pond](images/inkling-koi.jpg) |
| Isometric night city (animated canvas) | Koi pond (animated canvas) |
| ![Event flier](images/inkling-flier.jpg) | ![Neural network animation](images/inkling-neural.jpg) |
| Event flier | Neural network animation |
| ![Watercolor landscape](images/inkling-watercolor.jpg) | |
| Watercolor landscape (SVG) | |

These are the better ones. On the first pass, with a token cap, Inkling finished 3 of 5 pieces.
On the city and the koi pond it thought for 11,600–14,000 tokens and hit the cap before
writing working code. The city and koi shown above come from a rerun at medium thinking effort
with no cap, which took 16 to 17 minutes and about 22,800 tokens each. The larger hosted
models I compared it with finished all five in a few minutes. My verdict at the time: usable
for simple pieces, unreliable for hard ones.

## Distilling Inkling into a 2B student

Inkling writes good rewrites but needs about 17 GB of memory. The idea is to teach a much
smaller model, Qwen3.5-2B, to do this one job by training it on Inkling's answers. The
untrained 4-bit Qwen3.5-2B runs at 104 tok/s on this Mac.

Status:

- **Inputs:** 5,000 human-written texts from openly licensed public datasets, made messier by
  rules in code (typos, missing capitals, chat shorthand). No text written by Claude or OpenAI models,
  and nothing from the 117-item benchmark, which stays held out.
- **Teacher data:** 5,595 rewrite requests answered by local Inkling with thinking off, 0
  errors, in 110.6 minutes.
- **Filter:** an automatic rule filter kept 3,814 (68.2%) and rejected 1,781. That leaves 3,621
  for training and 193 for validation. The filter catches lost names and numbers, added
  commentary and wrong lengths. It cannot judge style. Concise mode kept only 157 of 621.
  Counts: [`results/distillation-filter-report.json`](results/distillation-filter-report.json).
- **Training:** in progress. The first short timing runs on the Mac died with "Insufficient
  Memory", including retries with gradient checkpointing and with batch size 1.

**Results: coming.** There is no trained model and no quality score for a student yet.

Model: [Hugging Face link]

## What I learned

- **Work out the ceiling first.** Memory bandwidth sets a speed limit, and knowing it in the
  first hour saved time on things that could not work.
- **Alternate the configs.** Run A, B, C, A, B, C so a warming laptop does not favour
  whichever ran first. Report the median and the range.
- **Count the work.** A run only counts if it produced the expected tokens with no errors. One
  tool silently reloaded a model with default settings when a custom load failed.
- **Speed does not count if the output broke.** Check the answers too.
- **Keep the exam locked away.** The benchmark texts must never reach the training data, and
  that needs a check in code. Ours dropped 5 inputs that matched a benchmark item.
- **A teacher is not always right.** About a third of Inkling's answers failed a rule, so
  filtering comes before training.
- **The prompt a model trains on must be the prompt it serves on.** A two-token mismatch in a
  chat template would have taught the student to think out loud. Nothing crashed. A
  three-line token comparison found it.
- **Write down what did not work.** Most of the speed work was "this did not help on Apple
  Silicon, and here is why".

## What I would do with competition compute

1. Finish the distillation: train the Qwen3.5-2B student on the 3,814 kept rewrites on a GPU
   with enough memory, then score it on the held-out 117-item benchmark against its teacher.
2. Try what the Mac cannot: a bigger student, and a full fine-tune instead of LoRA, compared
   on the same benchmark.
3. Regenerate teacher data with thinking on for the modes where the data is weak (Concise,
   Reply) and see whether the student improves.
4. Publish the models and the recipe, with the failures written down the same way as the wins.

## License

MIT for this repo's text and code. The screenshots are outputs of Inkling 2 Mini, an
Apache-2.0 model. See [`LICENSE`](LICENSE).
