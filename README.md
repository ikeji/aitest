# aitest

A benchmark that gives the same IDEA.md to many LLMs and collects what they produce (index.html).

- Each directory is one run. `env.yml` records the model, provider, harness, score and stats; `index.html` is the output.
- `build_index.py`: aggregates every `env.yml` into the top-level `index.html` and the table below.
- `SCORING.md`: scoring criteria.
- `RANKING.md`: head-to-head ordering (`a > b` lines), independent of tier.
- `collect_stats.py`: reads pi-agent / claude-code / codex session logs and writes elapsed time, output tokens and tps into each `env.yml` under `stats:`.
- `gguf_params.py`: reads parameter counts (total, and an active-parameter estimate for MoE) from GGUF files. Used to fill in `params` in `env.yml`.

```
python3 collect_stats.py   # update stats: in env.yml
python3 build_index.py     # regenerate index.html and the table in README
```

## Results

<!-- index:start -->
| # | model | params | provider | harness | date | time | out tokens | tps | tier | rules | effects | sound |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | [claude-fable-5-1](fable51-202609022125/index.html) | - | anthropic | claude-code | 2026-09-02 21:25 | 27m53s | 122.4k | 82 | S | 4 | 4 | 4 |
| 2 | [Gemini 4 Argon (Medium)](argon-202611051005/index.html) | - | google | antigravity-cli | 2026-11-05 10:05 | 7m02s | - | - | A | 4 | 4 | 3 |
| 3 | [Gemini 4 Argon (High)](argon-202611051057/index.html) | - | google | antigravity-cli | 2026-11-05 10:57 | 24m48s | - | - | A | 4 | 4 | 3 |
| 4 | [Gemini 4 Neon (Medium)](neon-202611242252/index.html) | - | google | antigravity-cli | 2026-11-24 22:52 | 10m35s | 43.2k | - | A | 4 | 4 | 3 |
| 5 | [Gemini 4 Hydrogen (XHigh)](hydrogen-202611142030/index.html) | - | google | antigravity-cli | 2026-11-14 20:30 | 10m38s | 94.7k | - | A | 4 | 4 | 3 |
| 6 | [claude-opus-5-5](opus55-202609231032/index.html) | - | anthropic | claude-code | 2026-09-23 10:32 | 14m30s | 88.6k | 116 | A | 4 | 4 | 3 |
| 7 | [Pulse-Alpha (stealth)](pulse-alpha-opencode-202611041204/index.html) | - | opencode | opencode | 2026-11-04 12:04 | 18m30s | 63.6k | 57 | A | 4 | 4 | 3 |
| 8 | [DeepSeek-V4.1-Flash (1214)](deepseekv411214-202612160224/index.html) | 552B-A16B | opencode | opencode | 2026-12-16 02:24 | 18m15s | 100.6k | 92 | A | 4 | 4 | 3 |
| 9 | [Qwen4-Max (XHigh)](qwen4max-202611191214/index.html) | 2400B-A71B | nous | pi-agent | 2026-11-19 12:14 | 28m36s | 89.6k | 52 | A | 4 | 4 | 3 |
| 10 | [claude-opus-5-5](opus55-202610141029/index.html) | - | anthropic | claude-code | 2026-10-14 10:29 | 8m45s | 58.4k | 114 | A | 4 | 4 | 3 |
| 11 | [Gemini 4 Carbon (High)](carbon-202611141951/index.html) | - | google | antigravity-cli | 2026-11-14 19:51 | 21m37s | 60.7k | - | A | 4 | 4 | 4 |
| 12 | [Gemini 4 Carbon (Medium)](carbon-202611111318/index.html) | - | google | antigravity-cli | 2026-11-11 13:18 | 22m19s | 63.5k | - | A | 4 | 4 | 4 |
| 13 | [claude-sonnet-5-5](sonnet55-202609292328/index.html) | - | anthropic | claude-code | 2026-09-29 23:28 | 4m25s | 38.7k | 152 | A | 4 | 4 | 3 |
| 14 | [MiMo-v2.6pro](mimo26pro-202609231046/index.html) | 1020B-A42B | - | opencode | 2026-09-23 10:46 | 36m14s | - | - | A | 4 | 4 | 3 |
| 15 | [DeepSeek-V4.1-Flash (1214)](deepseekv411214-202612170143/index.html) | 552B-A16B | maya | pi-agent | 2026-12-17 01:43 | 2h27m | 83.3k | 10 | A | 4 | 4 | 2 |
| 16 | [Gemini 4 Neon (XHigh)](neon-202611242310/index.html) | - | google | antigravity-cli | 2026-11-24 23:10 | 16m57s | 87.3k | - | A | 4 | 4 | 3 |
| 17 | [Qwen3.8-Flash-Next](qwen38flashnext-202609051658/index.html) | 177B-A7B | llama.cpp | pi-agent | 2026-09-05 16:58 | 6h54m | 259.8k | 11 | A | 4 | 4 | 3 |
| 18 | [claude-opus-5](opus5-202609022218/index.html) | - | anthropic | claude-code | 2026-09-02 22:18 | 15m56s | 77.1k | 84 | A | 4 | 3 | 4 |
| 19 | [gpt-6-astra](gpt6astra-202609071051/index.html) | - | openai | codex | 2026-09-07 10:51 | 10m19s | - | - | A | 4 | 3 | 4 |
| 20 | [GLM-5.3-Flash (max thinking)](glm53flash-202609090231/index.html) | 321B-A17B | - | opencode | 2026-09-09 02:31 | 55m38s | - | - | A | 4 | 3 | 3 |
| 21 | [Grok 4.6 (Extra High)](grok46-202609130137/index.html) | - | - | opencode | 2026-09-13 01:37 | 29m41s | - | - | A | 4 | 3 | 3 |
| 22 | [MiniMax-M3.1-Flash (Space Bunny, Max think)](spacebunny-202609240250/index.html) | 428B-A23B | - | - | 2026-09-24 02:50 | 43m21s | - | - | A | 4 | 3 | 3 |
| 23 | [Qwen3.8-27B (EXL3 3.5bpw)](qwen38-202609160535/index.html) | 27B | exllamav3 | Deepseek Harness | 2026-09-16 05:35 | 1h02m | - | - | A | 4 | 3 | 3 |
| 24 | [Gemini 4 Hydrogen (High)](hydrogen-202611132022/index.html) | - | google | antigravity-cli | 2026-11-13 20:22 | 4m02s | 51.0k | - | A | 4 | 3 | 2 |
| 25 | [Muse Ember 1.1 (Tinsel-Alpha stealth)](tinselalpha-202612060404/index.html) | - | opencode | opencode | 2026-12-06 04:04 | 14m12s | 30.9k | 36 | A | 4 | 3 | 3 |
| 26 | [claude-fable-5](fable5-202611101338/index.html) | - | anthropic | claude-code | 2026-11-10 13:38 | 11m04s | 54.5k | 82 | A | 4 | 3 | 3 |
| 27 | [GLM-5.3-Flash](glm53flash-202610280446/index.html) | 321B-A17B | llama.cpp | pi-agent | 2026-10-28 04:46 | 3h18m | 87.3k | 12 | A | 4 | 3 | 2 |
| 28 | [LongCat-2.5](longcat25free-202611111224/index.html) | 1600B-A48B | opencode | opencode | 2026-11-11 12:24 | 29m01s | 108.0k | 62 | A | 4 | 3 | 3 |
| 29 | [Qwen4-Max](qwen4max-202611190919/index.html) | 2400B-A71B | nous | pi-agent | 2026-11-19 09:19 | 8m00s | 27.8k | 58 | A | 4 | 3 | 2 |
| 30 | [Muse Ember 1.1](museember11-202612092236/index.html) | - | opencode | opencode | 2026-12-09 22:36 | 4m35s | 63.9k | 233 | A | 4 | 3 | 2 |
| 31 | [Muse Ember 1.1](museember11-202612092233/index.html) | - | openrouter | pi-agent | 2026-12-09 22:33 | 2m37s | 32.6k | 250 | A | 4 | 3 | 2 |
| 32 | [Hy4 flash](hy4flash-202611171202/index.html) | 224B-A12B | opencode | opencode | 2026-11-17 12:02 | 4m36s | 42.8k | 155 | A | 4 | 3 | 2 |
| 33 | [claude-sonnet-5](sonnet5-202609022244/index.html) | - | anthropic | claude-code | 2026-09-02 22:44 | 17m20s | 87.8k | 100 | A | 4 | 2 | 3 |
| 34 | [DeepSeek-V4.1-Flash (1017)](deepseekv411017-202610201458/index.html) | 552B-A16B | opencode | opencode | 2026-10-20 14:58 | 1h14m | 190.3k | 43 | A | 4 | 2 | 2 |
| 35 | [Ling-3.2-Flash (thinking off)](ling32flash-202611141353/index.html) | 560B-A25B | openrouter | pi-agent | 2026-11-14 13:53 | 24m12s | 31.6k | 22 | A | 4 | 2 | 2 |
| 36 | [Seaglass-Alpha (stealth)](seaglassalpha-202611271222/index.html) | - | opencode | opencode | 2026-11-27 12:22 | 18m36s | 117.4k | 105 | A | 4 | 2 | 2 |
| 37 | [Solar Mini 4.5](solarmini45-202612041709/index.html) | 34B-A3B | nous | pi-agent | 2026-12-04 17:09 | 16m37s | 166.8k | 257 | A | 4 | 2 | 2 |
| 38 | [Subq-Savant-1.4](subqsavant14-202612060325/index.html) | - | opencode | opencode | 2026-12-06 03:25 | 26m04s | 108.1k | 69 | A | 4 | 2 | 2 |
| 39 | [claude-fable-5-2](fable52-202611101101/index.html) | - | anthropic | claude-code | 2026-11-10 11:01 | 6m44s | 39.5k | 112 | A | 3 | 3 | 3 |
| 40 | [claude-haiku-5-5](haiku55-202610081052/index.html) | - | anthropic | claude-code | 2026-10-08 10:52 | 6m27s | 60.5k | 240 | B | 4 | 1 | 3 |
| 41 | [Inkling-2-Small](inkling2small-202611082011/index.html) | - | opencode | opencode | 2026-11-08 20:11 | 8m49s | 81.3k | 154 | B | 4 | 1 | 3 |
| 42 | [Ornith-1.5-122B](ornith-202610241242/index.html) | 122B-A9B | llama.cpp | pi-agent | 2026-10-24 12:42 | 10m53s | 13.3k | 20 | B | 4 | 2 | 1 |
| 43 | [Mistral-5-Nano](mistral5nano-202612231133/index.html) | 95B-A7B | ollama | pi-agent | 2026-12-23 11:33 | 39m08s | 70.8k | 30 | B | 4 | 2 | 1 |
| 44 | [Beam-1.0-501B-A23B (Beam stealth)](beam-202610201822/index.html) | 501B-A23B | opencode | opencode | 2026-10-20 18:22 | 5m34s | 45.4k | 136 | B | 4 | 1 | 3 |
| 45 | [claude-opus-4-6](opus46-202611101357/index.html) | - | anthropic | claude-code | 2026-11-10 13:57 | 2m39s | 12.0k | 75 | B | 4 | 1 | 2 |
| 46 | [Iceman (stealth)](iceman-202611081411/index.html) | - | opencode | opencode | 2026-11-08 14:11 | 3m37s | 14.1k | 65 | B | 4 | 1 | 0 |
| 47 | [DeepSeek-V4-Flash](deepseekv4flash-202609050207/index.html) | 284B-A13B | llama.cpp | pi-agent | 2026-09-05 02:07 | 58m34s | 48.0k | 14 | B | 4 | 1 | 0 |
| 48 | [gpt-5.5](gpt55-202609032230/index.html) | - | openai | codex | 2026-09-03 22:30 | 4m40s | 13.7k | 49 | B | 4 | 3 | 0 |
| 49 | [Laguna-S-2.1](lagunas21-202610241706/index.html) | 118B-A8B | nous | hermes-agent | 2026-10-24 17:06 | 17m17s | 49.2k | 50 | B | 4 | 2 | 1 |
| 50 | [Grok 4.7 (High Fast)](grok47-202609220234/index.html) | - | - | opencode | 2026-09-22 02:34 | 35m45s | - | - | B | 3 | 4 | 3 |
| 51 | [MiMo-V2.6-Flash](mimo26flash-202610070119/index.html) | 309B-A15B | opencode | opencode | 2026-10-07 01:19 | 53m56s | 142.8k | 44 | B | 3 | 3 | 2 |
| 52 | [gemma-4-26B-A4B-it](gemma4-202609022143/index.html) | 26B-A4B | llama.cpp | pi-agent | 2026-09-02 21:43 | 4m52s | 18.4k | 63 | B | 4 | 1 | 1 |
| 53 | [ERNIE-5.5-Flash-Preview](ernie55flash-202611121041/index.html) | 280B-A14B | openrouter | pi-agent | 2026-11-12 10:41 | 10m37s | 99.4k | 188 | B | 3 | 2 | 2 |
| 54 | [Hy4 preview](hy4preview-202609100110/index.html) | 770B-A49B | - | opencode | 2026-09-10 01:10 | 21m14s | - | - | B | 2 | 3 | 3 |
| 55 | [DeepSeek-V4.1-Flash](deepseekv41flash-202609111136/index.html) | 552B-A16B | - | opencode | 2026-09-11 11:36 | - | - | - | B | 3 | 4 | 2 |
| 56 | [Dots3-Note Preview (thinking off)](dots3notepreview-202611241429/index.html) | 280B-A16B | openrouter | pi-agent | 2026-11-24 14:29 | 1m07s | 6.9k | 103 | C | 3 | 2 | 2 |
| 57 | [claude-opus-4-7](opus47-202611101354/index.html) | - | anthropic | claude-code | 2026-11-10 13:54 | 5m01s | 25.6k | 85 | C | 3 | 0 | 2 |
| 58 | [gpt-oss-120b](gptoss120b-202609051948/index.html) | 117B-A5B | llama.cpp | pi-agent | 2026-09-05 19:48 | 0m58s | 2.5k | 43 | C | 2 | 1 | 0 |
| 59 | [Qwen3-Next-80B-A3B-Thinking](qwen3next-202609052353/index.html) | 80B-A3B | llama.cpp | pi-agent | 2026-09-05 23:53 | 3m31s | 10.3k | 49 | C | 2 | 0 | 0 |
| 60 | [Qwen3.8-27B](qwen38-202609022255/index.html) | 27B | llama.cpp | pi-agent | 2026-09-02 22:55 | 2h54m | 116.7k | 12 | C | 1 | 4 | 4 |
| 61 | [Muse Spark 1.3](musespark13-202609100052/index.html) | - | - | - | 2026-09-10 00:52 | 2m53s | - | - | C | 1 | 4 | 3 |
| 62 | [gemini-3.8-flash-high](gemini38flash-202609082157/index.html) | - | google | antigravity-cli | 2026-09-08 21:57 | 22m45s | - | - | C | 1 | 4 | 2 |
| 63 | [gpt-5.6-sol](gpt56sol-202609071213/index.html) | - | openai | codex | 2026-09-07 12:13 | 9m22s | - | - | C | 1 | 4 | 1 |
| 64 | [gemini-3.7-flash-high](gemini37flash-202609082346/index.html) | - | google | antigravity-cli | 2026-09-08 23:46 | 7m16s | - | - | C | 1 | 3 | 3 |
| 65 | [gemini-3.6-flash-high](gemini36flash-202609082352/index.html) | - | google | antigravity-cli | 2026-09-08 23:52 | 2m57s | - | - | C | 1 | 3 | 2 |
| 66 | [LongCat-2.5](longcat25free-202611051306/index.html) | - | nous | pi-agent | 2026-11-05 13:06 | 20m17s | 82.8k | 68 | C | 1 | 3 | 1 |
| 67 | [claude-sonnet-4-6](sonnet46-202611101426/index.html) | - | anthropic | claude-code | 2026-11-10 14:26 | 24m06s | 123.2k | 85 | C | 1 | 2 | 2 |
| 68 | [Particle-1](particle1-202611141800/index.html) | 552B-A16B | openrouter | pi-agent | 2026-11-14 18:00 | 9m13s | 92.2k | 223 | C | 1 | 2 | 2 |
| 69 | [Muse-Glimmer-1.5-30B](museglimmer15-202612230135/index.html) | 30B | ollama | pi-agent | 2026-12-23 01:35 | 13m42s | 15.2k | 34 | C | 1 | 2 | 2 |
| 70 | [gpt-5.6-terra](gpt56terra-202609032330/index.html) | - | openai | codex | 2026-09-03 23:30 | 2m19s | 6.3k | 45 | C | 1 | 2 | 1 |
| 71 | [Muse Ember (Crouton-Alpha stealth)](crouton-alpha-202611041124/index.html) | - | openrouter | pi-agent | 2026-11-04 11:24 | 1m17s | 10.9k | 141 | C | 1 | 2 | 1 |
| 72 | [Inkling-2-Mini](inkling2mini-202612230457/index.html) | 26B-A5B | ollama | pi-agent | 2026-12-23 04:57 | 3h20m | 219.9k | 27 | C | 1 | 2 | 1 |
| 73 | [Muse Ember (Crouton-Alpha stealth)](crouton-alpha-opencode-202611041138/index.html) | - | opencode | opencode | 2026-11-04 11:38 | 2m04s | 10.0k | 80 | C | 1 | 2 | 0 |
| 74 | [gpt-6-luna](gpt6luna-202611141915/index.html) | - | openai | codex | 2026-11-14 19:15 | 2m10s | 6.9k | 53 | C | 1 | 2 | 0 |
| 75 | [LongCat-2.5-preview](longcat25preview-202610070104/index.html) | 1600B-A48B | opencode | opencode | 2026-10-07 01:04 | 11m18s | 29.6k | 44 | C | 1 | 1 | 1 |
| 76 | [Flint v1.0 (40B)](flint-202610220857/index.html) | 40B-A2.5B | opencode | opencode | 2026-10-22 08:57 | 13m48s | 76.1k | 92 | C | 1 | 1 | 1 |
| 77 | [Flint v1.0 (40B)](flint-202610220911/index.html) | 40B-A2.5B | openrouter | pi-agent | 2026-10-22 09:11 | 11m30s | 86.7k | 126 | C | 1 | 1 | 1 |
| 78 | [Beam-1.0-501B-A23B](beam10-202610241810/index.html) | 501B-A23B | nous | hermes-agent | 2026-10-24 18:10 | 0m20s | 4.5k | 240 | C | 1 | 1 | 1 |
| 79 | [Ornith-1.5-122B](ornith15-202610241824/index.html) | 122B-A9B | nous | hermes-agent | 2026-10-24 18:24 | 7m31s | 16.3k | 36 | C | 1 | 1 | 1 |
| 80 | [claude-sonnet-4-5](sonnet45-202611101828/index.html) | - | anthropic | claude-code | 2026-11-10 18:28 | 2m33s | 12.1k | 79 | C | 1 | 1 | 1 |
| 81 | [gpt-reserve](gptreserve-202611141852/index.html) | - | openai | codex | 2026-11-14 18:52 | 2m51s | 8.7k | 51 | C | 1 | 1 | 1 |
| 82 | [claude-opus-4-5](opus45-202611101401/index.html) | - | anthropic | claude-code | 2026-11-10 14:01 | 2m24s | 13.0k | 90 | C | 1 | 0 | 1 |
| 83 | [Hy4 flash](hy4flash-202611171213/index.html) | 224B-A12B | nous | pi-agent | 2026-11-17 12:13 | 6m58s | 48.3k | 131 | C | 1 | NA | 2 |
| 84 | [gemma-4-31B-it](gemma431b-202610272237/index.html) | 31B | llama.cpp | pi-agent | 2026-10-27 22:37 | 15m24s | 14.3k | 16 | F | 4 | 0 | 1 |
| 85 | [gpt-5.6-luna](gpt56luna-202609032300/index.html) | - | openai | codex | 2026-09-03 23:00 | 1m47s | 5.0k | 46 | F | 1 | 1 | 1 |
| 86 | [GLM-4.7-Flash](glm47flash-202609052329/index.html) | 30B-A3B | llama.cpp | pi-agent | 2026-09-05 23:29 | 2m28s | 6.5k | 44 | F | 1 | 1 | 1 |
| 87 | [Step-3.7-Flash](step37flash-202610241710/index.html) | 198B-A11B | nous | hermes-agent | 2026-10-24 17:10 | 2m14s | 15.7k | 118 | F | 1 | 1 | 1 |
| 88 | [Qwen3-Coder-Next](qwen3codernext-202609052344/index.html) | 80B-A3B | llama.cpp | pi-agent | 2026-09-05 23:44 | 4m19s | 11.3k | 44 | F | 1 | NA | 1 |
| 89 | [Devstral-2-123B-Instruct](devstral2-202609051948/index.html) | 123B | llama.cpp | pi-agent | 2026-09-05 19:48 | 25m33s | 4.3k | 3 | F | 1 | NA | 0 |
| 90 | [gpt-5.4-mini](gpt54mini-202609032210/index.html) | - | openai | codex | 2026-09-03 22:10 | 7m06s | 28.4k | 67 | F | 1 | NA | NA |
| 91 | [MiniMax-M3.1-Flash](minimaxm31flash-202611111154/index.html) | 428B-A23B | opencode | opencode | 2026-11-11 11:54 | 15m02s | 137.1k | 152 | F | 0 | 0 | 0 |
| 92 | [Inkling-2-Small (fledge-alpha stealth, max)](fledgealpha-202610062258/index.html) | - | opencode | opencode | 2026-10-06 22:58 | 4m43s | 15.7k | 55 | F | 0 | NA | 1 |
| 93 | [Nemotron-3-Ultra](nemotron3ultra-202611151214/index.html) | 550B-A55B | openrouter | pi-agent | 2026-11-15 12:14 | 4m27s | 21.8k | 82 | F | 0 | NA | 1 |
| 94 | [GLM-4.5-Air](glm45air-202609052311/index.html) | 106B-A12B | llama.cpp | pi-agent | 2026-09-05 23:11 | 5m16s | 5.2k | 17 | F | 0 | NA | 0 |
| 95 | [Qwen3.6-35B-A3B](qwen36-202609022233/index.html) | 35B-A3B | llama.cpp | pi-agent | 2026-09-02 22:33 | 4m32s | 15.0k | 55 | F | 0 | NA | NA |
| 96 | [claude-haiku-4-5](haiku45-202609022307/index.html) | - | anthropic | claude-code | 2026-09-02 23:07 | 4m32s | 22.9k | 92 | F | 0 | NA | NA |
| 97 | [minimax/minimax-m3:free](minimaxm3-202609032151/index.html) | 428B-A23B | openrouter | pi-agent | 2026-09-03 21:51 | 7m05s | 13.0k | 104 | F | 0 | NA | NA |
| 98 | [Qwen3-Coder-30B-A3B-Instruct](qwen3coder-202609061228/index.html) | 30B-A3B | llama.cpp | pi-agent | 2026-09-06 12:28 | 1m10s | 4.8k | 69 | F | 0 | NA | NA |
| 99 | [MiniMax-M2.7](minimaxm27-202609061312/index.html) | 230B-A10B | llama.cpp | pi-agent | 2026-09-06 13:12 | 8m49s | 9.1k | 17 | F | 0 | NA | NA |
| 100 | [Nemotron-3-Super-120B-A12B](nemotron3super-202609092217/index.html) | 120B-A12B | llama.cpp | pi-agent | 2026-09-09 22:17 | 9m53s | 9.0k | 15 | F | 0 | NA | NA |
| 101 | [DeepSeek-V4.1-Flash](deepseekv41flash-202609161830/index.html) ([fixed.html](deepseekv41flash-202609161830/fixed.html)) | 552B-A16B | deepseek | Deepseek Harness | 2026-09-16 18:30 | 56m11s | 293.2k | 282 | F | 0 | NA | NA |
| 102 | [MiniMax-M3.1-Flash (Space Bunny)](spacebunny-202609240045/index.html) | 428B-A23B | - | - | 2026-09-24 00:45 | - | - | - | F | 0 | NA | NA |
| 103 | [big-pickle](bigpickle-202610062305/index.html) | - | opencode | opencode | 2026-10-06 23:05 | 15m36s | 18.9k | 20 | F | 0 | NA | NA |
| 104 | [Sarashina3 mini](sarashina3mini-202610141030/index.html) | - | sarashina | pi-agent | 2026-10-14 10:30 | 0m12s | 0.9k | 73 | F | 0 | NA | NA |
| 105 | [Sarashina3 nano](sarashina3nano-202610141031/index.html) | - | sarashina | pi-agent | 2026-10-14 10:31 | 0m01s | 0.3k | 243 | F | 0 | NA | NA |
| 106 | [Nemotron-3.5-Super-VL](nemotron35supervl-202610182358/index.html) | 120B-A12B | openrouter | pi-agent | 2026-10-18 23:58 | 11m18s | 8.8k | 67 | F | 0 | NA | NA |
| 107 | [North Mini Code](northminicode-202610190006/index.html) | 30B-A3B | openrouter | pi-agent | 2026-10-19 00:06 | 1m02s | 9.2k | 149 | F | 0 | NA | NA |
| 108 | [MiniMax-M3.1-Flash](minimaxm31flash-202610201027/index.html) | 428B-A23B | openrouter | pi-agent | 2026-10-20 10:27 | 16m48s | 66.3k | 157 | F | 0 | NA | NA |
| 109 | [Solar Mini 4](solarmini4-202610241645/index.html) | 35B-A3B | nous | hermes-agent | 2026-10-24 16:45 | 51m07s | 280.5k | 108 | F | 0 | NA | NA |
| 110 | [Laguna-XS-2.1](lagunaxs21-202610241729/index.html) | 33B-A3B | nous | hermes-agent | 2026-10-24 17:29 | 1m44s | 6.7k | 65 | F | 0 | NA | NA |
| 111 | [Muse-Glimmer-30B](museglimmer-202610280451/index.html) | 30B | llama.cpp | pi-agent | 2026-10-28 04:51 | 4m23s | 6.3k | 24 | F | 0 | NA | NA |
| 112 | [Step-3.7-Flash](step37flash-202610282328/index.html) | 198B-A11B | llama.cpp | pi-agent | 2026-10-28 23:28 | 9m10s | 10.5k | 19 | F | 0 | NA | NA |
| 113 | [Nemotron-3.5-Bolt-74B-A9B](nemotronbolt-202610282335/index.html) | 74B-A9B | llama.cpp | pi-agent | 2026-10-28 23:35 | 6m23s | 16.0k | 42 | F | 0 | NA | NA |
| 114 | [claude-opus-4-8](opus48-202611101348/index.html) | - | anthropic | claude-code | 2026-11-10 13:48 | 6m07s | 30.1k | 82 | F | 0 | NA | NA |
| 115 | [Nemotron-3.5-Lightning](nemotron35lightning-202611141825/index.html) ([tetris.js](nemotron35lightning-202611141825/tetris.js)) | 30B-A3B | opencode | opencode | 2026-11-14 18:25 | 1m33s | 13.2k | 142 | F | 0 | NA | NA |
| 116 | [Nemotron-3-Nano-Omni](nemotron3nanoomni-202611151233/index.html) | 30B-A3B | openrouter | pi-agent | 2026-11-15 12:33 | 1m18s | 7.8k | 99 | F | 0 | NA | NA |
| 117 | [LFM3-1.7B](lfm317b-202611151248/index.html) | 1.7B | openrouter | pi-agent | 2026-11-15 12:48 | 0m34s | 4.3k | 148 | F | 0 | NA | NA |
| 118 | [Tidepool-Alpha (stealth)](tidepoolalpha-202611220814/index.html) | - | opencode | opencode | 2026-11-22 08:14 | 41m07s | 323.3k | 131 | F | 0 | NA | NA |
| 119 | [Flint v1.1 (40B)](flintv11-202612051805/index.html) | 40B-A2.5B | openrouter | pi-agent | 2026-12-05 18:05 | 50m14s | 77.0k | 26 | F | 0 | NA | NA |
| 120 | [Qwen4-35B-A3B](qwen435ba3b-202612160138/index.html) | 56B-A3B | llama.cpp | pi-agent | 2026-12-16 01:38 | 42m01s | 98.7k | 40 | F | 0 | NA | NA |
| 121 | [GLM-5.3](glm53-202612171020/index.html) | 744B-A40B | openrouter | pi-agent | 2026-12-17 10:20 | 2m54s | 8.2k | 54 | F | 0 | NA | NA |
| 122 | [INTELLECT-4](intellect4-202612192011/index.html) | 284B-A13B | openrouter | pi-agent | 2026-12-19 20:11 | 3m28s | 20.7k | 120 | F | 0 | NA | NA |
<!-- index:end -->

Run `build_index.py` before committing / pushing.
For GitHub Pages, set Settings → Pages → Source to **Deploy from a branch** with branch `master` / `/ (root)`; the site is then served at `https://<user>.github.io/aitest/`.
