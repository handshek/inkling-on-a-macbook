# Scripts

Three small scripts from the speed work. They are copies, shown for method.

| file | what it does | needs |
|---|---|---|
| `bench.py` | Times any local server with the standard /v1/chat/completions API from the client side: time to first token, generation tok/s, prompt tok/s. Adds a random prefix to each prompt so a prompt cache cannot make a run look fast. Records token counts and finish reason so a broken run cannot pass as a fast one. | `httpx`, the two files in `../prompts/` |
| `ceiling.py` | Reads tensor sizes from a GGUF file and works out how many bytes of weights one token has to read, then divides memory bandwidth by that to get a speed ceiling. | `gguf` |
| `measure_bandwidth.py` | Measures how fast the Mac's GPU really reads memory, by summing a multi-gigabyte array. | `mlx` |

Example:

```bash
python scripts/bench.py --base-url http://127.0.0.1:8181/v1 --label my-config --out raw/my-config.jsonl
```

The runner that alternates configs, the rewrite-workload client and the writing benchmark are
not included, because they depend on a private app's prompts.
