## Who answered each prompt

| prompt | deserves | fixed: model, ms | rules: model, ms | model: model, ms |
|---|---|---|---|---|
| capital | small | big ✗, 5869 | qwen2.5:0.5b, 3019 | qwen2.5:1.5b ✗, 1872 |
| unit | small | big ✗, 1198 | qwen2.5:0.5b, 578 | qwen2.5:1.5b ✗, 1557 |
| dns | big | big, 7273 | qwen2.5:0.5b ✗, 2161 | qwen2.5:1.5b, 5482 |
| sql-index | big | big, 14689 | qwen2.5:1.5b, 10240 | qwen2.5:1.5b, 19230 |
| payments | big | big, 19265 | qwen2.5:0.5b ✗, 4046 | qwen2.5:1.5b, 15606 |
| migration | big | big, 12819 | qwen2.5:1.5b, 8742 | qwen2.5:1.5b, 8336 |

| run | right-sized | total ms | answer spend $ | classifier spend $ |
|---|---|---|---|---|
| fixed | 4/6 | 61113 | 0.001897 | 0.000000 |
| rules | 4/6 | 28786 | 0.001173 | 0.000000 |
| model | 4/6 | 52083 | 0.001876 | 0.000307 |

## What the gateway logged for bench-key (from /spend/logs, the data behind the Admin UI's Logs page)

| time (UTC) | asked for | served by | tier | cause | signals | spend $ |
|---|---|---|---|---|---|---|
| 07:17:58 | big | ollama_chat/qwen2.5:1.5b |  |  |  | 0.0000306 |
| 07:18:04 | big | ollama_chat/qwen2.5:1.5b |  |  |  | 0.0000572 |
| 07:18:05 | big | ollama_chat/qwen2.5:1.5b |  |  |  | 0.0003038 |
| 07:18:12 | big | ollama_chat/qwen2.5:1.5b |  |  |  | 0.0004976 |
| 07:18:27 | big | ollama_chat/qwen2.5:1.5b |  |  |  | 0.0005032 |
| 07:18:46 | big | ollama_chat/qwen2.5:1.5b |  |  |  | 0.0005048 |
| 07:18:59 | rules-router | ollama_chat/qwen2.5:0.5b | SIMPLE | heuristic_scorer | short (10 tokens), simple (what is) | 0.0000083 |
| 07:19:02 | rules-router | ollama_chat/qwen2.5:0.5b | SIMPLE | heuristic_scorer | short (8 tokens), simple (how many) | 0.0000141 |
| 07:19:03 | rules-router | ollama_chat/qwen2.5:0.5b | SIMPLE | heuristic_scorer |  | 0.0000436 |
| 07:19:05 | rules-router | ollama_chat/qwen2.5:1.5b | MEDIUM | heuristic_scorer | code (database) | 0.0004976 |
| 07:19:15 | rules-router | ollama_chat/qwen2.5:0.5b | SIMPLE | heuristic_scorer |  | 0.0001047 |
| 07:19:19 | rules-router | ollama_chat/qwen2.5:1.5b | MEDIUM | heuristic_scorer | reasoning (step by step) | 0.0005048 |
| 07:19:28 | small | ollama_chat/qwen2.5:0.5b |  |  |  | 0.0000497 |
| 07:19:29 | model-router | ollama_chat/qwen2.5:1.5b | COMPLEX | llm_classifier | llm-classifier:COMPLEX | 0.0000306 |
| 07:19:30 | small | ollama_chat/qwen2.5:0.5b |  |  |  | 0.0000495 |
| 07:19:30 | model-router | ollama_chat/qwen2.5:1.5b | COMPLEX | llm_classifier | llm-classifier:COMPLEX | 0.0000572 |
| 07:19:31 | small | ollama_chat/qwen2.5:0.5b |  |  |  | 0.0000514 |
| 07:19:32 | model-router | ollama_chat/qwen2.5:1.5b | MEDIUM | llm_classifier | llm-classifier:MEDIUM | 0.0002828 |
| 07:19:37 | small | ollama_chat/qwen2.5:0.5b |  |  |  | 0.0000504 |
| 07:19:38 | model-router | ollama_chat/qwen2.5:1.5b | COMPLEX | llm_classifier | llm-classifier:COMPLEX | 0.0004976 |
| 07:19:56 | small | ollama_chat/qwen2.5:0.5b |  |  |  | 0.0000531 |
| 07:19:57 | model-router | ollama_chat/qwen2.5:1.5b | COMPLEX | llm_classifier | llm-classifier:COMPLEX | 0.0005032 |
| 07:20:12 | small | ollama_chat/qwen2.5:0.5b |  |  |  | 0.0000531 |
| 07:20:12 | model-router | ollama_chat/qwen2.5:1.5b | COMPLEX | llm_classifier | llm-classifier:COMPLEX | 0.0005048 |

bench-key has spent $0.005254 of its $1.0 budget.
