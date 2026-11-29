"""Speed-measurement client for any local server with the standard /v1/chat/completions API.

What it times (all on the client, with a monotonic clock, so every engine is
measured the same way):

  ttft_s      seconds from sending the request to the first streamed token
              (the model has to read the whole prompt before it can answer,
              so this is dominated by "prefill" on long prompts)
  gen_tps     generated tokens per second AFTER the first token:
              (completion_tokens - 1) / (t_last_token - t_first_token)
  prompt_tps  prompt_tokens / ttft_s  (a slight under-estimate of prefill
              speed because ttft also contains one generated token)

What it counts so a broken run cannot pass as a fast one:
  completion_tokens (from the server's usage block), finish_reason, HTTP
  errors, and the generated text itself is saved for inspection.

Every prompt gets a random nonce at the very start so the server cannot
reuse a cached prompt from the previous run (otherwise prefill would be
skipped and TTFT would look impossibly good).
"""

from __future__ import annotations

import argparse
import json
import pathlib
import time
import uuid

import httpx

ROOT = pathlib.Path(__file__).resolve().parent.parent
PROMPTS = ROOT / "prompts"


def load_prompt(name: str) -> dict:
    return json.loads((PROMPTS / f"{name}.json").read_text())


def run_once(base_url: str, model: str, prompt: dict, *, temperature: float,
             seed: int, max_tokens: int, nonce: bool = True,
             extra: dict | None = None, timeout: float = 1800.0) -> dict:
    user = prompt["user"]
    if nonce:
        user = f"[run {uuid.uuid4().hex[:12]}]\n\n{user}"
    body = {
        "model": model,
        "messages": [{"role": "user", "content": user}],
        "max_tokens": max_tokens,
        "temperature": temperature,
        "top_p": 1.0,
        "seed": seed,
        "stream": True,
        "stream_options": {"include_usage": True},
    }
    # Sampler settings Thinking Machines / Unsloth recommend (top-k off, min-p off).
    # llama-server and mlx-lm read these; LM Studio's endpoint also accepts top_k.
    body.update({"top_k": 0, "min_p": 0.0})
    if extra:
        body.update(extra)

    rec: dict = {"prompt": prompt["name"], "temperature": temperature, "seed": seed,
                 "max_tokens": max_tokens, "error": None}
    text, reasoning = [], []
    usage, timings, finish = None, None, None
    t_first = t_last = None
    n_chunks = 0
    t0 = time.perf_counter()
    try:
        with httpx.stream("POST", f"{base_url}/chat/completions", json=body,
                          timeout=timeout) as r:
            if r.status_code != 200:
                rec["error"] = f"HTTP {r.status_code}: {r.read()[:300]!r}"
                return rec
            for line in r.iter_lines():
                if not line.startswith("data:"):
                    continue
                data = line[5:].strip()
                if data == "[DONE]":
                    break
                ev = json.loads(data)
                if ev.get("usage"):
                    usage = ev["usage"]
                if ev.get("timings"):
                    timings = ev["timings"]
                for ch in ev.get("choices") or []:
                    d = ch.get("delta") or {}
                    c = d.get("content") or ""
                    rc = d.get("reasoning_content") or d.get("reasoning") or ""
                    if c or rc:
                        now = time.perf_counter()
                        if t_first is None:
                            t_first = now
                        t_last = now
                        n_chunks += 1
                        text.append(c)
                        reasoning.append(rc)
                    if ch.get("finish_reason"):
                        finish = ch["finish_reason"]
    except Exception as e:  # noqa: BLE001 - record and move on, a failed run is data
        rec["error"] = f"{type(e).__name__}: {e}"
        return rec
    t_end = time.perf_counter()

    rec.update({
        "text": "".join(text), "reasoning": "".join(reasoning),
        "finish_reason": finish, "n_chunks": n_chunks,
        "usage": usage, "server_timings": timings,
        "total_s": round(t_end - t0, 4),
    })
    if t_first is None or not usage:
        rec["error"] = "no tokens streamed or no usage block"
        return rec
    ct, pt = usage.get("completion_tokens", 0), usage.get("prompt_tokens", 0)
    rec["prompt_tokens"], rec["completion_tokens"] = pt, ct
    rec["ttft_s"] = round(t_first - t0, 4)
    rec["prompt_tps"] = round(pt / (t_first - t0), 2)
    span = t_last - t_first
    rec["gen_tps"] = round((ct - 1) / span, 3) if span > 0 and ct > 1 else None
    if ct < 0.9 * max_tokens:
        # Stopped early: fine for quality prompts, but flag it for speed prompts.
        rec["short_output"] = True
    return rec


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base-url", default="http://127.0.0.1:8181/v1")
    ap.add_argument("--model", default="inkling")
    ap.add_argument("--label", required=True, help="config name written to each record")
    ap.add_argument("--prompts", default="short_code,short_prose")
    ap.add_argument("--temperature", type=float, default=1.0)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--max-tokens", type=int, default=256)
    ap.add_argument("--round", type=int, default=0)
    ap.add_argument("--out", required=True)
    ap.add_argument("--extra", default=None, help="JSON merged into the request body")
    a = ap.parse_args()

    out = pathlib.Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    extra = json.loads(a.extra) if a.extra else None
    with out.open("a") as f:
        for name in a.prompts.split(","):
            rec = run_once(a.base_url, a.model, load_prompt(name),
                           temperature=a.temperature, seed=a.seed + a.round,
                           max_tokens=a.max_tokens, extra=extra)
            rec.update({"label": a.label, "round": a.round,
                        "ts": time.strftime("%Y-%m-%dT%H:%M:%S")})
            f.write(json.dumps(rec) + "\n")
            f.flush()
            print(f"{a.label:28s} r{a.round} {name:12s} "
                  f"pt={rec.get('prompt_tokens')} ct={rec.get('completion_tokens')} "
                  f"ttft={rec.get('ttft_s')}s gen={rec.get('gen_tps')} tok/s "
                  f"prompt={rec.get('prompt_tps')} tok/s fin={rec.get('finish_reason')} "
                  f"err={rec.get('error')}", flush=True)


if __name__ == "__main__":
    main()
