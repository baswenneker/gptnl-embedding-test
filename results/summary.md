## defensie_en (105 queries)

| model | class | params | hit@5 (95% interval) | seeds | hit@1 | nDCG@10 | register:formeel | register:jargon | register:spreektaal |
|---|---|---|---|---|---|---|---|---|---|
| gptnl-e5-small | small | 118M | 94.0 (89.5–97.8) | 93.3–94.3 | 68.3 | 83.3 | 97.2 | 100.0 | 84.8 |
| e5-nl-small | small | 41M | 93.3 (87.6–97.2) |  | 61.9 | 80.0 | 97.2 | 97.1 | 85.7 |
| multilingual-e5-small | small | 118M | 91.4 (85.7–96.2) |  | 61.0 | 78.3 | 97.2 | 91.2 | 85.7 |
| minilm-l12-multilingual | small | 118M | 56.2 (46.7–65.7) |  | 27.6 | 44.6 | 75.0 | 61.8 | 31.4 |
| gte-multilingual-base | medium | 305M | 83.8 (76.2–90.5) |  | 45.7 | 68.5 | 91.7 | 88.2 | 71.4 |
| gptnl-robbert-2026 | medium | 237M | 62.5 (53.8–71.1) | 61.0–64.8 | 36.3 | 52.3 | 75.9 | 71.1 | 40.5 |
| robbert-2026-retrieval | medium | 237M | 59.0 (49.5–68.6) |  | 30.5 | 47.3 | 77.8 | 67.6 | 31.4 |
| snowflake-arctic-l-v2 | large | 568M | 95.2 (90.5–99.0) |  | 69.5 | 84.4 | 97.2 | 100.0 | 88.6 |
| bge-m3 | large | 568M | 92.4 (86.7–97.1) |  | 72.4 | 85.0 | 94.4 | 100.0 | 82.9 |
| multilingual-e5-large | large | 560M | 92.4 (86.7–97.1) |  | 70.5 | 83.2 | 100.0 | 97.1 | 80.0 |
| qwen3-embedding-0.6b | large | 596M | 87.6 (81.0–93.3) |  | 57.1 | 76.2 | 91.7 | 94.1 | 77.1 |
| bm25 | baseline |  | 13.3 (7.6–20.0) |  | 6.7 | 11.4 | 8.3 | 23.5 | 8.6 |

## defensie_nl (105 queries)

| model | class | params | hit@5 (95% interval) | seeds | hit@1 | nDCG@10 | register:formeel | register:jargon | register:spreektaal |
|---|---|---|---|---|---|---|---|---|---|
| gptnl-e5-small | small | 118M | 98.1 (95.2–100.0) | 98.1–98.1 | 74.0 | 86.7 | 100.0 | 100.0 | 94.3 |
| e5-nl-small | small | 41M | 94.3 (89.5–98.1) |  | 69.5 | 83.8 | 100.0 | 97.1 | 85.7 |
| multilingual-e5-small | small | 118M | 92.4 (86.7–97.1) |  | 71.4 | 84.6 | 100.0 | 100.0 | 77.1 |
| minilm-l12-multilingual | small | 118M | 60.0 (50.5–69.5) |  | 34.3 | 50.1 | 83.3 | 50.0 | 45.7 |
| gptnl-robbert-2026 | medium | 237M | 92.1 (86.8–96.7) | 91.4–92.4 | 70.6 | 83.2 | 97.2 | 89.7 | 89.0 |
| gte-multilingual-base | medium | 305M | 83.8 (76.2–90.5) |  | 56.2 | 73.5 | 91.7 | 88.2 | 71.4 |
| robbert-2026-retrieval | medium | 237M | 82.9 (75.2–89.5) |  | 47.6 | 68.8 | 94.4 | 88.2 | 65.7 |
| snowflake-arctic-l-v2 | large | 568M | 96.2 (92.4–99.0) |  | 78.1 | 88.0 | 100.0 | 100.0 | 88.6 |
| bge-m3 | large | 568M | 95.2 (90.5–99.0) |  | 75.2 | 87.0 | 97.2 | 100.0 | 88.6 |
| multilingual-e5-large | large | 560M | 94.3 (89.5–98.1) |  | 75.2 | 85.5 | 100.0 | 97.1 | 85.7 |
| qwen3-embedding-0.6b | large | 596M | 86.7 (80.0–92.4) |  | 57.1 | 74.7 | 94.4 | 94.1 | 71.4 |
| bm25 | baseline |  | 85.7 (79.0–92.4) |  | 71.4 | 78.7 | 97.2 | 97.1 | 62.9 |

## generated_en (300 queries)

| model | class | params | hit@5 (95% interval) | seeds | hit@1 | nDCG@10 | defensie | register:formeel | register:jargon | register:spreektaal |
|---|---|---|---|---|---|---|---|---|---|---|
| gptnl-e5-small | small | 118M | 92.9 (89.9–95.6) | 92.3–93.7 | 69.9 | 83.1 | 89.9 | 95.7 | 96.0 | 87.0 |
| e5-nl-small | small | 41M | 87.7 (84.0–91.3) |  | 66.0 | 78.8 | 95.7 | 90.1 | 90.9 | 82.0 |
| multilingual-e5-small | small | 118M | 84.3 (80.3–88.3) |  | 61.3 | 75.8 | 95.7 | 85.1 | 87.9 | 80.0 |
| minilm-l12-multilingual | small | 118M | 49.0 (43.3–54.7) |  | 25.0 | 39.3 | 56.5 | 53.5 | 53.5 | 40.0 |
| gte-multilingual-base | medium | 305M | 88.0 (84.3–91.3) |  | 56.7 | 75.8 | 87.0 | 95.0 | 92.9 | 76.0 |
| gptnl-robbert-2026 | medium | 237M | 78.7 (74.4–82.8) | 77.3–80.0 | 50.0 | 66.8 | 76.1 | 87.0 | 84.8 | 64.3 |
| robbert-2026-retrieval | medium | 237M | 69.7 (64.7–75.0) |  | 39.0 | 57.5 | 73.9 | 78.2 | 77.8 | 53.0 |
| snowflake-arctic-l-v2 | large | 568M | 96.7 (94.7–98.3) |  | 78.3 | 88.9 | 91.3 | 99.0 | 99.0 | 92.0 |
| bge-m3 | large | 568M | 95.0 (92.3–97.3) |  | 74.0 | 86.1 | 91.3 | 98.0 | 98.0 | 89.0 |
| multilingual-e5-large | large | 560M | 94.7 (92.0–97.0) |  | 72.0 | 85.2 | 87.0 | 99.0 | 98.0 | 87.0 |
| qwen3-embedding-0.6b | large | 596M | 94.3 (91.7–96.7) |  | 68.3 | 83.8 | 91.3 | 98.0 | 97.0 | 88.0 |
| bm25 | baseline |  | 22.0 (17.3–26.7) |  | 9.7 | 18.4 | 17.4 | 21.8 | 34.3 | 10.0 |

## generated_nl (300 queries)

| model | class | params | hit@5 (95% interval) | seeds | hit@1 | nDCG@10 | defensie | register:formeel | register:jargon | register:spreektaal |
|---|---|---|---|---|---|---|---|---|---|---|
| gptnl-e5-small | small | 118M | 93.9 (91.2–96.4) | 93.3–94.3 | 75.4 | 86.0 | 95.7 | 100.0 | 97.0 | 84.7 |
| e5-nl-small | small | 41M | 92.0 (88.7–95.0) |  | 67.0 | 81.7 | 87.0 | 100.0 | 94.9 | 81.0 |
| multilingual-e5-small | small | 118M | 91.3 (88.0–94.3) |  | 68.3 | 81.8 | 82.6 | 100.0 | 97.0 | 77.0 |
| minilm-l12-multilingual | small | 118M | 55.0 (49.3–60.7) |  | 32.0 | 46.0 | 60.9 | 65.3 | 59.6 | 40.0 |
| gptnl-robbert-2026 | medium | 237M | 93.4 (90.6–95.8) | 92.7–94.0 | 70.1 | 83.0 | 94.2 | 98.0 | 96.0 | 86.2 |
| gte-multilingual-base | medium | 305M | 88.3 (84.7–91.7) |  | 63.7 | 78.4 | 87.0 | 98.0 | 90.9 | 76.0 |
| robbert-2026-retrieval | medium | 237M | 80.0 (75.7–84.7) |  | 51.7 | 68.8 | 82.6 | 90.1 | 87.9 | 62.0 |
| snowflake-arctic-l-v2 | large | 568M | 95.7 (93.3–97.7) |  | 77.0 | 87.7 | 91.3 | 98.0 | 98.0 | 91.0 |
| bge-m3 | large | 568M | 95.0 (92.3–97.3) |  | 75.7 | 86.5 | 91.3 | 99.0 | 97.0 | 89.0 |
| multilingual-e5-large | large | 560M | 94.0 (91.3–96.7) |  | 75.7 | 86.1 | 91.3 | 99.0 | 94.9 | 88.0 |
| qwen3-embedding-0.6b | large | 596M | 90.3 (87.0–93.3) |  | 64.3 | 80.0 | 87.0 | 97.0 | 96.0 | 78.0 |
| bm25 | baseline |  | 85.3 (81.3–89.3) |  | 66.0 | 76.9 | 87.0 | 99.0 | 96.0 | 61.0 |

## kamervragen_nl (471 queries)

| model | class | params | hit@5 (95% interval) | seeds | hit@1 | nDCG@10 | defensie |
|---|---|---|---|---|---|---|---|
| gptnl-e5-small | small | 118M | 84.7 (81.5–87.9) | 84.3–84.9 | 56.2 | 73.4 | 78.9 |
| e5-nl-small | small | 41M | 84.5 (81.3–87.7) |  | 55.2 | 72.2 | 68.4 |
| multilingual-e5-small | small | 118M | 79.6 (76.0–83.2) |  | 52.7 | 68.2 | 68.4 |
| minilm-l12-multilingual | small | 118M | 63.3 (58.8–67.5) |  | 36.1 | 53.0 | 52.6 |
| gptnl-robbert-2026 | medium | 237M | 86.7 (83.7–89.6) | 86.4–87.0 | 60.6 | 75.5 | 79.8 |
| robbert-2026-retrieval | medium | 237M | 80.7 (77.1–84.3) |  | 45.9 | 66.2 | 73.7 |
| gte-multilingual-base | medium | 305M | 77.5 (73.7–81.3) |  | 49.7 | 66.8 | 57.9 |
| snowflake-arctic-l-v2 | large | 568M | 88.3 (85.4–91.3) |  | 58.8 | 75.9 | 68.4 |
| multilingual-e5-large | large | 560M | 87.7 (84.7–90.7) |  | 56.9 | 74.9 | 89.5 |
| bge-m3 | large | 568M | 87.5 (84.3–90.4) |  | 58.8 | 75.2 | 73.7 |
| qwen3-embedding-0.6b | large | 596M | 82.2 (78.6–85.6) |  | 52.4 | 69.7 | 63.2 |
| bm25 | baseline |  | 79.6 (75.8–83.2) |  | 53.5 | 68.9 | 63.2 |

## variant_formeel_nl (98 queries)

| model | class | params | hit@5 (95% interval) | seeds | hit@1 | nDCG@10 | defensie |
|---|---|---|---|---|---|---|---|
| gptnl-e5-small | small | 118M | 99.0 (96.9–100.0) | 99.0–99.0 | 82.0 | 90.6 | 100.0 |
| e5-nl-small | small | 41M | 96.9 (92.9–100.0) |  | 78.6 | 88.4 | 87.5 |
| multilingual-e5-small | small | 118M | 96.9 (92.9–100.0) |  | 79.6 | 89.1 | 87.5 |
| minilm-l12-multilingual | small | 118M | 67.3 (58.2–76.5) |  | 42.9 | 56.1 | 75.0 |
| gptnl-robbert-2026 | medium | 237M | 98.0 (94.9–100.0) | 98.0–98.0 | 77.2 | 88.4 | 87.5 |
| gte-multilingual-base | medium | 305M | 93.9 (88.8–98.0) |  | 73.5 | 84.4 | 75.0 |
| robbert-2026-retrieval | medium | 237M | 91.8 (85.7–96.9) |  | 65.3 | 78.6 | 87.5 |
| bge-m3 | large | 568M | 98.0 (94.9–100.0) |  | 82.7 | 90.4 | 87.5 |
| snowflake-arctic-l-v2 | large | 568M | 98.0 (94.9–100.0) |  | 80.6 | 89.6 | 100.0 |
| multilingual-e5-large | large | 560M | 96.9 (92.9–100.0) |  | 81.6 | 89.9 | 87.5 |
| qwen3-embedding-0.6b | large | 596M | 96.9 (92.9–100.0) |  | 77.6 | 88.4 | 100.0 |
| bm25 | baseline |  | 99.0 (96.9–100.0) |  | 87.8 | 93.9 | 100.0 |

## variant_spreektaal_nl (98 queries)

| model | class | params | hit@5 (95% interval) | seeds | hit@1 | nDCG@10 | defensie |
|---|---|---|---|---|---|---|---|
| gptnl-e5-small | small | 118M | 84.4 (77.2–90.8) | 82.7–85.7 | 52.0 | 69.6 | 87.5 |
| e5-nl-small | small | 41M | 80.6 (72.4–88.8) |  | 52.0 | 68.2 | 62.5 |
| multilingual-e5-small | small | 118M | 76.5 (67.3–84.7) |  | 50.0 | 66.0 | 50.0 |
| minilm-l12-multilingual | small | 118M | 38.8 (29.6–49.0) |  | 21.4 | 32.0 | 37.5 |
| gptnl-robbert-2026 | medium | 237M | 85.9 (79.3–92.0) | 83.7–87.8 | 49.0 | 69.4 | 83.3 |
| gte-multilingual-base | medium | 305M | 75.5 (66.3–83.7) |  | 48.0 | 65.2 | 62.5 |
| robbert-2026-retrieval | medium | 237M | 61.2 (51.0–70.4) |  | 26.5 | 48.5 | 50.0 |
| snowflake-arctic-l-v2 | large | 568M | 90.8 (84.7–95.9) |  | 58.2 | 76.1 | 75.0 |
| bge-m3 | large | 568M | 88.8 (82.7–93.9) |  | 57.1 | 73.9 | 75.0 |
| multilingual-e5-large | large | 560M | 87.8 (80.6–93.9) |  | 61.2 | 76.2 | 75.0 |
| qwen3-embedding-0.6b | large | 596M | 77.6 (69.4–85.7) |  | 45.9 | 65.7 | 62.5 |
| bm25 | baseline |  | 60.2 (50.0–69.4) |  | 30.6 | 47.4 | 62.5 |

## variant_tussen_nl (98 queries)

| model | class | params | hit@5 (95% interval) | seeds | hit@1 | nDCG@10 | defensie |
|---|---|---|---|---|---|---|---|
| gptnl-e5-small | small | 118M | 96.6 (92.9–99.7) | 95.9–96.9 | 66.0 | 83.2 | 100.0 |
| e5-nl-small | small | 41M | 94.9 (89.8–99.0) |  | 65.3 | 82.6 | 87.5 |
| multilingual-e5-small | small | 118M | 93.9 (88.8–98.0) |  | 67.3 | 82.6 | 87.5 |
| minilm-l12-multilingual | small | 118M | 50.0 (39.8–60.2) |  | 28.6 | 41.3 | 75.0 |
| gptnl-robbert-2026 | medium | 237M | 94.0 (89.8–97.6) | 92.9–95.9 | 61.1 | 79.7 | 89.6 |
| gte-multilingual-base | medium | 305M | 90.8 (84.7–95.9) |  | 61.2 | 78.3 | 62.5 |
| robbert-2026-retrieval | medium | 237M | 77.6 (68.4–85.7) |  | 40.8 | 61.8 | 75.0 |
| snowflake-arctic-l-v2 | large | 568M | 98.0 (94.9–100.0) |  | 72.4 | 86.2 | 100.0 |
| multilingual-e5-large | large | 560M | 96.9 (92.9–100.0) |  | 67.3 | 83.4 | 87.5 |
| bge-m3 | large | 568M | 95.9 (91.8–99.0) |  | 73.5 | 86.4 | 87.5 |
| qwen3-embedding-0.6b | large | 596M | 94.9 (89.8–99.0) |  | 63.3 | 81.4 | 75.0 |
| bm25 | baseline |  | 92.9 (87.8–96.9) |  | 63.3 | 80.3 | 100.0 |

## Same passages, other wording: change in hit@5 against the colloquial question (percentage points, 95% interval)

| model | wording | change |
|---|---|---|
| bge-m3 | tussen | +7.1 (+2.0 to +12.2) |
| bge-m3 | formeel | +9.2 (+4.1 to +15.3) |
| bm25 | tussen | +32.7 (+23.5 to +41.8) |
| bm25 | formeel | +38.8 (+29.6 to +48.0) |
| e5-nl-small | tussen | +14.3 (+6.1 to +22.4) |
| e5-nl-small | formeel | +16.3 (+9.2 to +24.5) |
| gptnl-e5-small | tussen | +12.2 (+6.5 to +18.4) |
| gptnl-e5-small | formeel | +14.6 (+8.5 to +21.1) |
| gptnl-robbert-2026 | tussen | +8.2 (+2.9 to +13.8) |
| gptnl-robbert-2026 | formeel | +12.1 (+6.1 to +18.9) |
| gte-multilingual-base | tussen | +15.3 (+8.2 to +22.4) |
| gte-multilingual-base | formeel | +18.4 (+11.2 to +26.5) |
| minilm-l12-multilingual | tussen | +11.2 (+5.1 to +18.4) |
| minilm-l12-multilingual | formeel | +28.6 (+19.4 to +38.8) |
| multilingual-e5-large | tussen | +9.2 (+4.1 to +15.3) |
| multilingual-e5-large | formeel | +9.2 (+4.1 to +15.3) |
| multilingual-e5-small | tussen | +17.3 (+8.2 to +26.5) |
| multilingual-e5-small | formeel | +20.4 (+12.2 to +29.6) |
| qwen3-embedding-0.6b | tussen | +17.3 (+10.2 to +25.5) |
| qwen3-embedding-0.6b | formeel | +19.4 (+10.2 to +28.6) |
| robbert-2026-retrieval | tussen | +16.3 (+8.2 to +24.5) |
| robbert-2026-retrieval | formeel | +30.6 (+21.4 to +39.8) |
| snowflake-arctic-l-v2 | tussen | +7.1 (+2.0 to +12.2) |
| snowflake-arctic-l-v2 | formeel | +7.1 (+2.0 to +12.2) |

## Paired difference in hit@5 (percentage points, 95% interval)

| set | subset | model | versus | difference |
|---|---|---|---|---|
| defensie_en | all | gptnl-e5-small | multilingual-e5-small | +2.5 (-2.2 to +7.9) |
| defensie_en | register:formeel | gptnl-e5-small | multilingual-e5-small | -0.0 (-6.5 to +7.4) |
| defensie_en | register:jargon | gptnl-e5-small | multilingual-e5-small | +8.8 (+0.0 to +20.6) |
| defensie_en | register:spreektaal | gptnl-e5-small | multilingual-e5-small | -1.0 (-9.5 to +7.6) |
| defensie_en | all | gptnl-e5-small | e5-nl-small | +0.6 (-2.5 to +4.1) |
| defensie_en | register:formeel | gptnl-e5-small | e5-nl-small | -0.0 (-6.5 to +7.4) |
| defensie_en | register:jargon | gptnl-e5-small | e5-nl-small | +2.9 (+0.0 to +8.8) |
| defensie_en | register:spreektaal | gptnl-e5-small | e5-nl-small | -1.0 (-5.7 to +2.9) |
| defensie_en | all | gptnl-robbert-2026 | robbert-2026-retrieval | +3.5 (-4.1 to +11.0) |
| defensie_en | register:formeel | gptnl-robbert-2026 | robbert-2026-retrieval | -1.9 (-13.0 to +10.2) |
| defensie_en | register:jargon | gptnl-robbert-2026 | robbert-2026-retrieval | +3.4 (-9.8 to +16.2) |
| defensie_en | register:spreektaal | gptnl-robbert-2026 | robbert-2026-retrieval | +9.0 (-4.8 to +22.9) |
| defensie_en | all | gptnl-e5-small | bge-m3 | +1.6 (-2.2 to +5.7) |
| defensie_en | register:formeel | gptnl-e5-small | bge-m3 | +2.8 (-4.6 to +13.0) |
| defensie_en | register:jargon | gptnl-e5-small | bge-m3 | +0.0 (+0.0 to +0.0) |
| defensie_en | register:spreektaal | gptnl-e5-small | bge-m3 | +1.9 (-6.7 to +10.5) |
| defensie_en | all | gptnl-e5-small | snowflake-arctic-l-v2 | -1.3 (-4.8 to +1.9) |
| defensie_en | register:formeel | gptnl-e5-small | snowflake-arctic-l-v2 | -0.0 (-6.5 to +7.4) |
| defensie_en | register:jargon | gptnl-e5-small | snowflake-arctic-l-v2 | +0.0 (+0.0 to +0.0) |
| defensie_en | register:spreektaal | gptnl-e5-small | snowflake-arctic-l-v2 | -3.8 (-11.4 to +1.9) |
| defensie_en | all | gptnl-robbert-2026 | gte-multilingual-base | -21.3 (-30.6 to -11.7) |
| defensie_en | register:formeel | gptnl-robbert-2026 | gte-multilingual-base | -15.7 (-30.1 to -1.4) |
| defensie_en | register:jargon | gptnl-robbert-2026 | gte-multilingual-base | -17.2 (-35.8 to +0.5) |
| defensie_en | register:spreektaal | gptnl-robbert-2026 | gte-multilingual-base | -31.0 (-47.6 to -14.8) |
| defensie_en | all | gptnl-robbert-2026 | bge-m3 | -29.8 (-38.9 to -21.4) |
| defensie_en | register:formeel | gptnl-robbert-2026 | bge-m3 | -18.5 (-33.8 to -3.2) |
| defensie_en | register:jargon | gptnl-robbert-2026 | bge-m3 | -28.9 (-43.6 to -15.7) |
| defensie_en | register:spreektaal | gptnl-robbert-2026 | bge-m3 | -42.4 (-58.1 to -27.1) |
| defensie_en | all | gptnl-e5-small | bm25 | +80.6 (+73.0 to +87.6) |
| defensie_en | register:formeel | gptnl-e5-small | bm25 | +88.9 (+78.7 to +97.2) |
| defensie_en | register:jargon | gptnl-e5-small | bm25 | +76.5 (+61.8 to +91.2) |
| defensie_en | register:spreektaal | gptnl-e5-small | bm25 | +76.2 (+61.9 to +88.6) |
| defensie_en | all | gptnl-robbert-2026 | bm25 | +49.2 (+39.8 to +58.3) |
| defensie_en | register:formeel | gptnl-robbert-2026 | bm25 | +67.6 (+53.2 to +81.0) |
| defensie_en | register:jargon | gptnl-robbert-2026 | bm25 | +47.5 (+30.4 to +65.2) |
| defensie_en | register:spreektaal | gptnl-robbert-2026 | bm25 | +31.9 (+18.1 to +46.7) |
| defensie_nl | all | gptnl-e5-small | multilingual-e5-small | +5.7 (+1.9 to +10.5) |
| defensie_nl | register:formeel | gptnl-e5-small | multilingual-e5-small | +0.0 (+0.0 to +0.0) |
| defensie_nl | register:jargon | gptnl-e5-small | multilingual-e5-small | +0.0 (+0.0 to +0.0) |
| defensie_nl | register:spreektaal | gptnl-e5-small | multilingual-e5-small | +17.1 (+5.7 to +31.4) |
| defensie_nl | all | gptnl-e5-small | e5-nl-small | +3.8 (+1.0 to +7.6) |
| defensie_nl | register:formeel | gptnl-e5-small | e5-nl-small | +0.0 (+0.0 to +0.0) |
| defensie_nl | register:jargon | gptnl-e5-small | e5-nl-small | +2.9 (+0.0 to +8.8) |
| defensie_nl | register:spreektaal | gptnl-e5-small | e5-nl-small | +8.6 (+0.0 to +20.0) |
| defensie_nl | all | gptnl-robbert-2026 | robbert-2026-retrieval | +9.2 (+2.9 to +16.2) |
| defensie_nl | register:formeel | gptnl-robbert-2026 | robbert-2026-retrieval | +2.8 (-5.6 to +13.9) |
| defensie_nl | register:jargon | gptnl-robbert-2026 | robbert-2026-retrieval | +1.5 (-7.4 to +10.3) |
| defensie_nl | register:spreektaal | gptnl-robbert-2026 | robbert-2026-retrieval | +23.3 (+10.0 to +38.1) |
| defensie_nl | all | gptnl-e5-small | bge-m3 | +2.9 (+0.0 to +6.7) |
| defensie_nl | register:formeel | gptnl-e5-small | bge-m3 | +2.8 (+0.0 to +8.3) |
| defensie_nl | register:jargon | gptnl-e5-small | bge-m3 | +0.0 (+0.0 to +0.0) |
| defensie_nl | register:spreektaal | gptnl-e5-small | bge-m3 | +5.7 (+0.0 to +14.3) |
| defensie_nl | all | gptnl-e5-small | snowflake-arctic-l-v2 | +1.9 (-1.9 to +5.7) |
| defensie_nl | register:formeel | gptnl-e5-small | snowflake-arctic-l-v2 | +0.0 (+0.0 to +0.0) |
| defensie_nl | register:jargon | gptnl-e5-small | snowflake-arctic-l-v2 | +0.0 (+0.0 to +0.0) |
| defensie_nl | register:spreektaal | gptnl-e5-small | snowflake-arctic-l-v2 | +5.7 (-5.7 to +17.1) |
| defensie_nl | all | gptnl-robbert-2026 | gte-multilingual-base | +8.3 (+1.1 to +15.4) |
| defensie_nl | register:formeel | gptnl-robbert-2026 | gte-multilingual-base | +5.6 (-5.6 to +16.7) |
| defensie_nl | register:jargon | gptnl-robbert-2026 | gte-multilingual-base | +1.5 (-11.8 to +14.7) |
| defensie_nl | register:spreektaal | gptnl-robbert-2026 | gte-multilingual-base | +17.6 (+6.7 to +30.5) |
| defensie_nl | all | gptnl-robbert-2026 | bge-m3 | -3.2 (-7.1 to +0.0) |
| defensie_nl | register:formeel | gptnl-robbert-2026 | bge-m3 | +0.0 (+0.0 to +0.0) |
| defensie_nl | register:jargon | gptnl-robbert-2026 | bge-m3 | -10.3 (-20.6 to -1.5) |
| defensie_nl | register:spreektaal | gptnl-robbert-2026 | bge-m3 | +0.5 (-3.3 to +5.2) |
| defensie_nl | all | gptnl-e5-small | bm25 | +12.4 (+6.7 to +19.0) |
| defensie_nl | register:formeel | gptnl-e5-small | bm25 | +2.8 (+0.0 to +8.3) |
| defensie_nl | register:jargon | gptnl-e5-small | bm25 | +2.9 (+0.0 to +8.8) |
| defensie_nl | register:spreektaal | gptnl-e5-small | bm25 | +31.4 (+17.1 to +48.6) |
| defensie_nl | all | gptnl-robbert-2026 | bm25 | +6.3 (-0.8 to +13.7) |
| defensie_nl | register:formeel | gptnl-robbert-2026 | bm25 | +0.0 (-8.3 to +8.3) |
| defensie_nl | register:jargon | gptnl-robbert-2026 | bm25 | -7.4 (-16.2 to +0.0) |
| defensie_nl | register:spreektaal | gptnl-robbert-2026 | bm25 | +26.2 (+10.0 to +42.9) |
| generated_en | all | gptnl-e5-small | multilingual-e5-small | +8.6 (+5.4 to +12.1) |
| generated_en | defensie | gptnl-e5-small | multilingual-e5-small | -5.8 (-14.5 to +0.0) |
| generated_en | register:formeel | gptnl-e5-small | multilingual-e5-small | +10.6 (+4.6 to +17.2) |
| generated_en | register:jargon | gptnl-e5-small | multilingual-e5-small | +8.1 (+3.0 to +14.1) |
| generated_en | register:spreektaal | gptnl-e5-small | multilingual-e5-small | +7.0 (+2.3 to +12.7) |
| generated_en | all | gptnl-e5-small | e5-nl-small | +5.2 (+2.8 to +8.0) |
| generated_en | defensie | gptnl-e5-small | e5-nl-small | -5.8 (-14.5 to +0.0) |
| generated_en | register:formeel | gptnl-e5-small | e5-nl-small | +5.6 (+1.3 to +10.9) |
| generated_en | register:jargon | gptnl-e5-small | e5-nl-small | +5.1 (+1.0 to +10.1) |
| generated_en | register:spreektaal | gptnl-e5-small | e5-nl-small | +5.0 (+1.0 to +9.7) |
| generated_en | all | gptnl-robbert-2026 | robbert-2026-retrieval | +9.1 (+4.4 to +13.8) |
| generated_en | defensie | gptnl-robbert-2026 | robbert-2026-retrieval | +2.2 (-10.1 to +14.5) |
| generated_en | register:formeel | gptnl-robbert-2026 | robbert-2026-retrieval | +8.7 (+1.0 to +16.5) |
| generated_en | register:jargon | gptnl-robbert-2026 | robbert-2026-retrieval | +7.1 (+0.5 to +14.1) |
| generated_en | register:spreektaal | gptnl-robbert-2026 | robbert-2026-retrieval | +11.3 (+2.2 to +20.8) |
| generated_en | all | gptnl-e5-small | bge-m3 | -2.1 (-5.3 to +1.0) |
| generated_en | defensie | gptnl-e5-small | bge-m3 | -1.4 (-8.7 to +4.3) |
| generated_en | register:formeel | gptnl-e5-small | bge-m3 | -2.3 (-6.9 to +2.3) |
| generated_en | register:jargon | gptnl-e5-small | bge-m3 | -2.0 (-7.1 to +3.0) |
| generated_en | register:spreektaal | gptnl-e5-small | bge-m3 | -2.0 (-9.0 to +4.7) |
| generated_en | all | gptnl-e5-small | snowflake-arctic-l-v2 | -3.8 (-6.7 to -1.0) |
| generated_en | defensie | gptnl-e5-small | snowflake-arctic-l-v2 | -1.4 (-8.7 to +4.3) |
| generated_en | register:formeel | gptnl-e5-small | snowflake-arctic-l-v2 | -3.3 (-7.6 to +0.7) |
| generated_en | register:jargon | gptnl-e5-small | snowflake-arctic-l-v2 | -3.0 (-8.1 to +1.0) |
| generated_en | register:spreektaal | gptnl-e5-small | snowflake-arctic-l-v2 | -5.0 (-11.0 to +0.3) |
| generated_en | all | gptnl-robbert-2026 | gte-multilingual-base | -9.3 (-14.3 to -4.3) |
| generated_en | defensie | gptnl-robbert-2026 | gte-multilingual-base | -10.9 (-28.3 to +5.8) |
| generated_en | register:formeel | gptnl-robbert-2026 | gte-multilingual-base | -8.1 (-15.3 to -1.0) |
| generated_en | register:jargon | gptnl-robbert-2026 | gte-multilingual-base | -8.1 (-16.0 to +0.0) |
| generated_en | register:spreektaal | gptnl-robbert-2026 | gte-multilingual-base | -11.7 (-22.3 to -1.0) |
| generated_en | all | gptnl-robbert-2026 | bge-m3 | -16.3 (-20.7 to -12.1) |
| generated_en | defensie | gptnl-robbert-2026 | bge-m3 | -15.2 (-30.4 to -2.9) |
| generated_en | register:formeel | gptnl-robbert-2026 | bge-m3 | -11.1 (-17.8 to -4.3) |
| generated_en | register:jargon | gptnl-robbert-2026 | bge-m3 | -13.1 (-20.7 to -5.9) |
| generated_en | register:spreektaal | gptnl-robbert-2026 | bge-m3 | -24.7 (-33.0 to -16.8) |
| generated_en | all | gptnl-e5-small | bm25 | +70.9 (+65.8 to +76.0) |
| generated_en | defensie | gptnl-e5-small | bm25 | +72.5 (+53.6 to +88.4) |
| generated_en | register:formeel | gptnl-e5-small | bm25 | +73.9 (+65.3 to +82.5) |
| generated_en | register:jargon | gptnl-e5-small | bm25 | +61.6 (+52.5 to +70.7) |
| generated_en | register:spreektaal | gptnl-e5-small | bm25 | +77.0 (+68.7 to +85.0) |
| generated_en | all | gptnl-robbert-2026 | bm25 | +56.7 (+50.9 to +62.4) |
| generated_en | defensie | gptnl-robbert-2026 | bm25 | +58.7 (+35.5 to +79.7) |
| generated_en | register:formeel | gptnl-robbert-2026 | bm25 | +65.2 (+55.8 to +74.3) |
| generated_en | register:jargon | gptnl-robbert-2026 | bm25 | +50.5 (+40.6 to +60.9) |
| generated_en | register:spreektaal | gptnl-robbert-2026 | bm25 | +54.3 (+44.5 to +64.0) |
| generated_nl | all | gptnl-e5-small | multilingual-e5-small | +2.6 (+0.6 to +4.8) |
| generated_nl | defensie | gptnl-e5-small | multilingual-e5-small | +13.0 (+0.0 to +26.2) |
| generated_nl | register:formeel | gptnl-e5-small | multilingual-e5-small | +0.0 (+0.0 to +0.0) |
| generated_nl | register:jargon | gptnl-e5-small | multilingual-e5-small | +0.0 (+0.0 to +0.0) |
| generated_nl | register:spreektaal | gptnl-e5-small | multilingual-e5-small | +7.7 (+1.7 to +14.0) |
| generated_nl | all | gptnl-e5-small | e5-nl-small | +1.9 (-0.1 to +4.1) |
| generated_nl | defensie | gptnl-e5-small | e5-nl-small | +8.7 (+0.0 to +21.7) |
| generated_nl | register:formeel | gptnl-e5-small | e5-nl-small | +0.0 (+0.0 to +0.0) |
| generated_nl | register:jargon | gptnl-e5-small | e5-nl-small | +2.0 (+0.0 to +5.1) |
| generated_nl | register:spreektaal | gptnl-e5-small | e5-nl-small | +3.7 (-2.0 to +9.7) |
| generated_nl | all | gptnl-robbert-2026 | robbert-2026-retrieval | +13.4 (+9.3 to +17.5) |
| generated_nl | defensie | gptnl-robbert-2026 | robbert-2026-retrieval | +11.6 (-0.7 to +26.8) |
| generated_nl | register:formeel | gptnl-robbert-2026 | robbert-2026-retrieval | +7.9 (+2.3 to +14.2) |
| generated_nl | register:jargon | gptnl-robbert-2026 | robbert-2026-retrieval | +8.1 (+2.0 to +14.1) |
| generated_nl | register:spreektaal | gptnl-robbert-2026 | robbert-2026-retrieval | +24.2 (+16.0 to +32.8) |
| generated_nl | all | gptnl-e5-small | bge-m3 | -1.1 (-3.7 to +1.4) |
| generated_nl | defensie | gptnl-e5-small | bge-m3 | +4.3 (+0.0 to +13.0) |
| generated_nl | register:formeel | gptnl-e5-small | bge-m3 | +1.0 (+0.0 to +3.0) |
| generated_nl | register:jargon | gptnl-e5-small | bge-m3 | +0.0 (-4.0 to +4.0) |
| generated_nl | register:spreektaal | gptnl-e5-small | bge-m3 | -4.3 (-10.7 to +1.7) |
| generated_nl | all | gptnl-e5-small | snowflake-arctic-l-v2 | -1.8 (-4.3 to +0.8) |
| generated_nl | defensie | gptnl-e5-small | snowflake-arctic-l-v2 | +4.3 (-8.7 to +17.4) |
| generated_nl | register:formeel | gptnl-e5-small | snowflake-arctic-l-v2 | +2.0 (+0.0 to +5.0) |
| generated_nl | register:jargon | gptnl-e5-small | snowflake-arctic-l-v2 | -1.0 (-3.0 to +0.0) |
| generated_nl | register:spreektaal | gptnl-e5-small | snowflake-arctic-l-v2 | -6.3 (-13.7 to +0.3) |
| generated_nl | all | gptnl-robbert-2026 | gte-multilingual-base | +5.1 (+1.8 to +8.4) |
| generated_nl | defensie | gptnl-robbert-2026 | gte-multilingual-base | +7.2 (+0.0 to +16.7) |
| generated_nl | register:formeel | gptnl-robbert-2026 | gte-multilingual-base | +0.0 (-3.5 to +3.8) |
| generated_nl | register:jargon | gptnl-robbert-2026 | gte-multilingual-base | +5.1 (+0.0 to +10.1) |
| generated_nl | register:spreektaal | gptnl-robbert-2026 | gte-multilingual-base | +10.2 (+2.3 to +18.2) |
| generated_nl | all | gptnl-robbert-2026 | bge-m3 | -1.6 (-4.9 to +1.6) |
| generated_nl | defensie | gptnl-robbert-2026 | bge-m3 | +2.9 (-1.4 to +9.4) |
| generated_nl | register:formeel | gptnl-robbert-2026 | bge-m3 | -1.0 (-4.0 to +2.1) |
| generated_nl | register:jargon | gptnl-robbert-2026 | bge-m3 | -1.0 (-6.1 to +4.0) |
| generated_nl | register:spreektaal | gptnl-robbert-2026 | bge-m3 | -2.8 (-10.5 to +5.0) |
| generated_nl | all | gptnl-e5-small | bm25 | +8.6 (+5.1 to +12.2) |
| generated_nl | defensie | gptnl-e5-small | bm25 | +8.7 (+0.0 to +21.7) |
| generated_nl | register:formeel | gptnl-e5-small | bm25 | +1.0 (+0.0 to +3.0) |
| generated_nl | register:jargon | gptnl-e5-small | bm25 | +1.0 (-2.0 to +4.0) |
| generated_nl | register:spreektaal | gptnl-e5-small | bm25 | +23.7 (+14.3 to +33.0) |
| generated_nl | all | gptnl-robbert-2026 | bm25 | +8.1 (+4.1 to +12.2) |
| generated_nl | defensie | gptnl-robbert-2026 | bm25 | +7.2 (-0.7 to +18.8) |
| generated_nl | register:formeel | gptnl-robbert-2026 | bm25 | -1.0 (-3.5 to +1.0) |
| generated_nl | register:jargon | gptnl-robbert-2026 | bm25 | +0.0 (-4.0 to +4.0) |
| generated_nl | register:spreektaal | gptnl-robbert-2026 | bm25 | +25.2 (+14.5 to +36.0) |
| kamervragen_nl | all | gptnl-e5-small | multilingual-e5-small | +5.1 (+1.9 to +8.2) |
| kamervragen_nl | defensie | gptnl-e5-small | multilingual-e5-small | +10.5 (-10.5 to +31.6) |
| kamervragen_nl | all | gptnl-e5-small | e5-nl-small | +0.2 (-2.1 to +2.5) |
| kamervragen_nl | defensie | gptnl-e5-small | e5-nl-small | +10.5 (+0.0 to +26.3) |
| kamervragen_nl | all | gptnl-robbert-2026 | robbert-2026-retrieval | +6.0 (+3.1 to +9.0) |
| kamervragen_nl | defensie | gptnl-robbert-2026 | robbert-2026-retrieval | +6.1 (-2.6 to +19.3) |
| kamervragen_nl | all | gptnl-e5-small | bge-m3 | -2.8 (-5.9 to +0.4) |
| kamervragen_nl | defensie | gptnl-e5-small | bge-m3 | +5.3 (-10.5 to +21.1) |
| kamervragen_nl | all | gptnl-e5-small | snowflake-arctic-l-v2 | -3.6 (-6.7 to -0.6) |
| kamervragen_nl | defensie | gptnl-e5-small | snowflake-arctic-l-v2 | +10.5 (+0.0 to +26.3) |
| kamervragen_nl | all | gptnl-robbert-2026 | gte-multilingual-base | +9.2 (+5.6 to +12.8) |
| kamervragen_nl | defensie | gptnl-robbert-2026 | gte-multilingual-base | +21.9 (+2.6 to +44.7) |
| kamervragen_nl | all | gptnl-robbert-2026 | bge-m3 | -0.8 (-3.9 to +2.3) |
| kamervragen_nl | defensie | gptnl-robbert-2026 | bge-m3 | +6.1 (-6.1 to +21.9) |
| kamervragen_nl | all | gptnl-e5-small | bm25 | +5.1 (+1.6 to +8.8) |
| kamervragen_nl | defensie | gptnl-e5-small | bm25 | +15.8 (-5.3 to +36.8) |
| kamervragen_nl | all | gptnl-robbert-2026 | bm25 | +7.1 (+3.5 to +10.8) |
| kamervragen_nl | defensie | gptnl-robbert-2026 | bm25 | +16.7 (-6.2 to +40.4) |
| variant_formeel_nl | all | gptnl-e5-small | multilingual-e5-small | +2.0 (+0.0 to +5.1) |
| variant_formeel_nl | defensie | gptnl-e5-small | multilingual-e5-small | +12.5 (+0.0 to +37.5) |
| variant_formeel_nl | all | gptnl-e5-small | e5-nl-small | +2.0 (+0.0 to +5.1) |
| variant_formeel_nl | defensie | gptnl-e5-small | e5-nl-small | +12.5 (+0.0 to +37.5) |
| variant_formeel_nl | all | gptnl-robbert-2026 | robbert-2026-retrieval | +6.1 (+2.0 to +11.2) |
| variant_formeel_nl | defensie | gptnl-robbert-2026 | robbert-2026-retrieval | +0.0 (+0.0 to +0.0) |
| variant_formeel_nl | all | gptnl-e5-small | bge-m3 | +1.0 (-2.0 to +4.1) |
| variant_formeel_nl | defensie | gptnl-e5-small | bge-m3 | +12.5 (+0.0 to +37.5) |
| variant_formeel_nl | all | gptnl-e5-small | snowflake-arctic-l-v2 | +1.0 (+0.0 to +3.1) |
| variant_formeel_nl | defensie | gptnl-e5-small | snowflake-arctic-l-v2 | +0.0 (+0.0 to +0.0) |
| variant_formeel_nl | all | gptnl-robbert-2026 | gte-multilingual-base | +4.1 (+1.0 to +8.2) |
| variant_formeel_nl | defensie | gptnl-robbert-2026 | gte-multilingual-base | +12.5 (+0.0 to +37.5) |
| variant_formeel_nl | all | gptnl-robbert-2026 | bge-m3 | +0.0 (-3.1 to +3.1) |
| variant_formeel_nl | defensie | gptnl-robbert-2026 | bge-m3 | +0.0 (+0.0 to +0.0) |
| variant_formeel_nl | all | gptnl-e5-small | bm25 | +0.0 (+0.0 to +0.0) |
| variant_formeel_nl | defensie | gptnl-e5-small | bm25 | +0.0 (+0.0 to +0.0) |
| variant_formeel_nl | all | gptnl-robbert-2026 | bm25 | -1.0 (-3.1 to +0.0) |
| variant_formeel_nl | defensie | gptnl-robbert-2026 | bm25 | -12.5 (-37.5 to +0.0) |
| variant_spreektaal_nl | all | gptnl-e5-small | multilingual-e5-small | +7.8 (+1.7 to +14.6) |
| variant_spreektaal_nl | defensie | gptnl-e5-small | multilingual-e5-small | +37.5 (+12.5 to +75.0) |
| variant_spreektaal_nl | all | gptnl-e5-small | e5-nl-small | +3.7 (-1.7 to +9.9) |
| variant_spreektaal_nl | defensie | gptnl-e5-small | e5-nl-small | +25.0 (+0.0 to +50.0) |
| variant_spreektaal_nl | all | gptnl-robbert-2026 | robbert-2026-retrieval | +24.7 (+16.3 to +33.5) |
| variant_spreektaal_nl | defensie | gptnl-robbert-2026 | robbert-2026-retrieval | +33.3 (+2.1 to +68.8) |
| variant_spreektaal_nl | all | gptnl-e5-small | bge-m3 | -4.4 (-10.9 to +1.7) |
| variant_spreektaal_nl | defensie | gptnl-e5-small | bge-m3 | +12.5 (+0.0 to +37.5) |
| variant_spreektaal_nl | all | gptnl-e5-small | snowflake-arctic-l-v2 | -6.5 (-13.3 to +0.7) |
| variant_spreektaal_nl | defensie | gptnl-e5-small | snowflake-arctic-l-v2 | +12.5 (-25.0 to +50.0) |
| variant_spreektaal_nl | all | gptnl-robbert-2026 | gte-multilingual-base | +10.4 (+2.7 to +18.5) |
| variant_spreektaal_nl | defensie | gptnl-robbert-2026 | gte-multilingual-base | +20.8 (+2.1 to +43.8) |
| variant_spreektaal_nl | all | gptnl-robbert-2026 | bge-m3 | -2.9 (-10.7 to +4.8) |
| variant_spreektaal_nl | defensie | gptnl-robbert-2026 | bge-m3 | +8.3 (-4.2 to +27.1) |
| variant_spreektaal_nl | all | gptnl-e5-small | bm25 | +24.1 (+14.6 to +33.7) |
| variant_spreektaal_nl | defensie | gptnl-e5-small | bm25 | +25.0 (+0.0 to +50.0) |
| variant_spreektaal_nl | all | gptnl-robbert-2026 | bm25 | +25.7 (+14.8 to +36.2) |
| variant_spreektaal_nl | defensie | gptnl-robbert-2026 | bm25 | +20.8 (-2.1 to +47.9) |
| variant_tussen_nl | all | gptnl-e5-small | multilingual-e5-small | +2.7 (-2.0 to +8.2) |
| variant_tussen_nl | defensie | gptnl-e5-small | multilingual-e5-small | +12.5 (+0.0 to +37.5) |
| variant_tussen_nl | all | gptnl-e5-small | e5-nl-small | +1.7 (-2.0 to +6.1) |
| variant_tussen_nl | defensie | gptnl-e5-small | e5-nl-small | +12.5 (+0.0 to +37.5) |
| variant_tussen_nl | all | gptnl-robbert-2026 | robbert-2026-retrieval | +16.5 (+10.0 to +23.8) |
| variant_tussen_nl | defensie | gptnl-robbert-2026 | robbert-2026-retrieval | +14.6 (+0.0 to +39.6) |
| variant_tussen_nl | all | gptnl-e5-small | bge-m3 | +0.7 (-4.4 to +5.8) |
| variant_tussen_nl | defensie | gptnl-e5-small | bge-m3 | +12.5 (+0.0 to +37.5) |
| variant_tussen_nl | all | gptnl-e5-small | snowflake-arctic-l-v2 | -1.4 (-4.8 to +1.4) |
| variant_tussen_nl | defensie | gptnl-e5-small | snowflake-arctic-l-v2 | +0.0 (+0.0 to +0.0) |
| variant_tussen_nl | all | gptnl-robbert-2026 | gte-multilingual-base | +3.2 (-2.4 to +9.4) |
| variant_tussen_nl | defensie | gptnl-robbert-2026 | gte-multilingual-base | +27.1 (+2.1 to +62.5) |
| variant_tussen_nl | all | gptnl-robbert-2026 | bge-m3 | -1.9 (-6.3 to +2.7) |
| variant_tussen_nl | defensie | gptnl-robbert-2026 | bge-m3 | +2.1 (+0.0 to +6.2) |
| variant_tussen_nl | all | gptnl-e5-small | bm25 | +3.7 (-1.0 to +8.8) |
| variant_tussen_nl | defensie | gptnl-e5-small | bm25 | +0.0 (+0.0 to +0.0) |
| variant_tussen_nl | all | gptnl-robbert-2026 | bm25 | +1.2 (-5.1 to +7.8) |
| variant_tussen_nl | defensie | gptnl-robbert-2026 | bm25 | -10.4 (-31.2 to +0.0) |
