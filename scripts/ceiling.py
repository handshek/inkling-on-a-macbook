"""Theoretical decode-speed ceiling from memory bandwidth.

Idea: to produce ONE token the GPU must read every weight that token uses out
of RAM at least once. Weights are far bigger than any cache, so reading them
is limited by memory bandwidth (GB/s). So:

    ceiling tok/s = bandwidth (GB/s) / bytes of weights read per token (GB)

For Inkling 2 Mini the bytes-per-token are NOT the file size, because:
  * MoE: each layer has 128 expert blocks but each token uses only 8 (1/16).
  * Loop: layers 6..17 run 3 times per token. Their attention weights are read
    3 times, and the router picks 8 experts again on each pass (the hidden
    state differs per pass, so in general different experts), so expert reads
    are also x3. Thinking Machines' card says the same thing a different way:
    "each extra pass adds about 1.0B effective active parameters".
  * Output head (vocab x hidden) is read in full once; the embedding table is
    a lookup of one row (ignored).

This reads the real tensor sizes from a GGUF, so it accounts for mixed
quantisation (e.g. Q8_0 experts in the last 4 layers).

Usage: uv run python scripts/ceiling.py <a.gguf> [b.gguf ...]
"""
import re
import sys

from gguf import GGUFReader

BANDWIDTH_GBPS = 153.0  # Apple: "M5 offers unified memory bandwidth of 153GB/s" (newsroom, 2025-10-15)


def field(r, suffix, default=None):
    for k, f in r.fields.items():
        if k.endswith(suffix):
            return f.contents()
    return default


def analyse(path):
    r = GGUFReader(path)
    n_exp, n_used = field(r, ".expert_count"), field(r, ".expert_used_count")
    start, end, count = field(r, ".loop.start", 6), field(r, ".loop.end", 18), field(r, ".loop.count", 3)
    parts = {"experts": 0.0, "attention+other per-layer": 0.0, "output head": 0.0}
    total = 0.0
    for t in r.tensors:
        b = float(t.n_bytes)
        total += b
        m = re.match(r"blk\.(\d+)\.(.*)", t.name)
        if m:
            layer = int(m.group(1))
            passes = count if start <= layer < end else 1
            if "_exps" in m.group(2):
                parts["experts"] += b * n_used / n_exp * passes
            else:
                parts["attention+other per-layer"] += b * passes
        elif t.name.startswith("output."):
            parts["output head"] += b
        # token_embd: one row per token, negligible
    per_tok = sum(parts.values())
    return {"file": path.split("/")[-1], "file_gb": total / 1e9, "per_tok_gb": per_tok / 1e9,
            "parts": {k: v / 1e9 for k, v in parts.items()},
            "ceiling": BANDWIDTH_GBPS / (per_tok / 1e9), "loop": (start, end, count), "moe": (n_used, n_exp)}


if __name__ == "__main__":
    print(f"Memory bandwidth assumed: {BANDWIDTH_GBPS} GB/s (Apple's figure for the base M5)\n")
    print("| file | file GB | experts GB/tok | attn+other GB/tok | head GB/tok | total GB read per token | ceiling tok/s |")
    print("|---|---:|---:|---:|---:|---:|---:|")
    for p in sys.argv[1:]:
        a = analyse(p)
        pr = a["parts"]
        print(f"| {a['file']} | {a['file_gb']:.2f} | {pr['experts']:.2f} | {pr['attention+other per-layer']:.2f} | "
              f"{pr['output head']:.2f} | {a['per_tok_gb']:.2f} | {a['ceiling']:.1f} |")
