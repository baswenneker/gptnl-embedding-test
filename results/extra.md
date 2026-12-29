# Hybrid search (reciprocal rank fusion with BM25, k = 60)

## generated_nl, all (n = 300)

| Model | hit@5 | hybrid | change | hit@1 change |
|---|---|---|---|---|
| bge-m3 | 95.0 | 89.7 | -5.3 (-9.0 to -1.7) | -3.7 (-7.7 to +0.3) |
| e5-nl-small | 92.0 | 88.7 | -3.3 (-6.0 to -0.7) | +0.7 (-4.0 to +5.3) |
| gptnl-e5-small | 93.9 | 88.8 | -5.1 (-8.0 to -2.4) | -2.8 (-6.9 to +1.3) |
| gptnl-robbert-2026 | 93.4 | 90.4 | -3.0 (-6.3 to +0.1) | +2.2 (-2.6 to +6.9) |
| gte-multilingual-base | 88.3 | 88.0 | -0.3 (-3.7 to +3.3) | +5.0 (+0.0 to +10.0) |
| minilm-l12-multilingual | 55.0 | 72.3 | +17.3 (+12.7 to +22.0) | +17.0 (+11.7 to +22.3) |
| multilingual-e5-large | 94.0 | 89.3 | -4.7 (-7.7 to -1.7) | -5.3 (-10.0 to -0.7) |
| multilingual-e5-small | 91.3 | 88.0 | -3.3 (-5.7 to -1.0) | +1.3 (-3.3 to +6.0) |
| qwen3-embedding-0.6b | 90.3 | 88.7 | -1.7 (-5.0 to +1.3) | +3.3 (-1.0 to +7.7) |
| robbert-2026-retrieval | 80.0 | 87.3 | +7.3 (+2.7 to +12.0) | +9.0 (+3.7 to +14.0) |
| snowflake-arctic-l-v2 | 95.7 | 89.3 | -6.3 (-10.0 to -2.7) | -6.7 (-11.0 to -2.3) |

gptnl-e5-small, weight of the keyword list: 0.1 -> 93.1, 0.25 -> 92.1, 0.5 -> 90.3, 1.0 -> 88.8

## generated_nl, register:formeel (n = 101)

| Model | hit@5 | hybrid | change | hit@1 change |
|---|---|---|---|---|
| bge-m3 | 99.0 | 100.0 | +1.0 (+0.0 to +3.0) | -1.0 (-6.9 to +5.0) |
| e5-nl-small | 100.0 | 100.0 | +0.0 (+0.0 to +0.0) | +9.9 (+2.0 to +18.8) |
| gptnl-e5-small | 100.0 | 100.0 | +0.0 (+0.0 to +0.0) | -1.0 (-6.9 to +4.6) |
| gptnl-robbert-2026 | 98.0 | 99.5 | +1.5 (+0.0 to +4.0) | +4.3 (-3.1 to +11.9) |
| gte-multilingual-base | 98.0 | 100.0 | +2.0 (+0.0 to +5.0) | +8.9 (+2.0 to +16.8) |
| minilm-l12-multilingual | 65.3 | 87.1 | +21.8 (+13.9 to +29.7) | +16.8 (+8.9 to +25.7) |
| multilingual-e5-large | 99.0 | 100.0 | +1.0 (+0.0 to +3.0) | +2.0 (-5.0 to +8.9) |
| multilingual-e5-small | 100.0 | 100.0 | +0.0 (+0.0 to +0.0) | +2.0 (-5.9 to +9.9) |
| qwen3-embedding-0.6b | 97.0 | 100.0 | +3.0 (+0.0 to +6.9) | +6.9 (+0.0 to +14.9) |
| robbert-2026-retrieval | 90.1 | 99.0 | +8.9 (+4.0 to +14.9) | +5.0 (-4.0 to +13.9) |
| snowflake-arctic-l-v2 | 98.0 | 100.0 | +2.0 (+0.0 to +5.0) | -3.0 (-9.9 to +3.0) |

gptnl-e5-small, weight of the keyword list: 0.1 -> 100.0, 0.25 -> 100.0, 0.5 -> 100.0, 1.0 -> 100.0

## generated_nl, register:spreektaal (n = 100)

| Model | hit@5 | hybrid | change | hit@1 change |
|---|---|---|---|---|
| bge-m3 | 89.0 | 71.0 | -18.0 (-27.0 to -9.0) | -8.0 (-17.0 to +1.0) |
| e5-nl-small | 81.0 | 69.0 | -12.0 (-20.0 to -5.0) | -10.0 (-18.0 to -2.0) |
| gptnl-e5-small | 84.7 | 69.3 | -15.3 (-23.3 to -8.0) | -9.0 (-17.0 to -0.7) |
| gptnl-robbert-2026 | 86.2 | 73.5 | -12.7 (-21.3 to -4.2) | -0.2 (-10.2 to +10.0) |
| gte-multilingual-base | 76.0 | 68.0 | -8.0 (-17.0 to +1.0) | -4.0 (-14.0 to +6.0) |
| minilm-l12-multilingual | 40.0 | 51.0 | +11.0 (+2.0 to +20.0) | +9.0 (+0.0 to +18.0) |
| multilingual-e5-large | 88.0 | 72.0 | -16.0 (-24.0 to -8.0) | -16.0 (-26.0 to -6.0) |
| multilingual-e5-small | 77.0 | 67.0 | -10.0 (-17.0 to -3.0) | -4.0 (-12.0 to +5.0) |
| qwen3-embedding-0.6b | 78.0 | 68.0 | -10.0 (-18.0 to -2.0) | +0.0 (-9.0 to +9.0) |
| robbert-2026-retrieval | 62.0 | 67.0 | +5.0 (-6.0 to +16.0) | +11.0 (+1.0 to +21.0) |
| snowflake-arctic-l-v2 | 91.0 | 70.0 | -21.0 (-31.0 to -12.0) | -13.0 (-23.0 to -3.0) |

gptnl-e5-small, weight of the keyword list: 0.1 -> 82.3, 0.25 -> 79.3, 0.5 -> 74.0, 1.0 -> 69.3

## generated_nl, register:jargon (n = 99)

| Model | hit@5 | hybrid | change | hit@1 change |
|---|---|---|---|---|
| bge-m3 | 97.0 | 98.0 | +1.0 (-3.0 to +5.1) | -2.0 (-8.1 to +3.0) |
| e5-nl-small | 94.9 | 97.0 | +2.0 (+0.0 to +5.1) | +2.0 (-5.1 to +9.1) |
| gptnl-e5-small | 97.0 | 97.0 | +0.0 (+0.0 to +0.0) | +1.7 (-5.1 to +8.8) |
| gptnl-robbert-2026 | 96.0 | 98.1 | +2.2 (+0.0 to +5.2) | +2.5 (-4.4 to +9.4) |
| gte-multilingual-base | 90.9 | 96.0 | +5.1 (+1.0 to +10.1) | +10.1 (+2.0 to +18.2) |
| minilm-l12-multilingual | 59.6 | 78.8 | +19.2 (+11.1 to +27.3) | +25.3 (+16.2 to +34.3) |
| multilingual-e5-large | 94.9 | 96.0 | +1.0 (+0.0 to +3.0) | -2.0 (-8.1 to +4.0) |
| multilingual-e5-small | 97.0 | 97.0 | +0.0 (+0.0 to +0.0) | +6.1 (-2.0 to +14.1) |
| qwen3-embedding-0.6b | 96.0 | 98.0 | +2.0 (-2.0 to +6.1) | +3.0 (-3.0 to +9.1) |
| robbert-2026-retrieval | 87.9 | 96.0 | +8.1 (+3.0 to +14.1) | +11.1 (+2.0 to +20.2) |
| snowflake-arctic-l-v2 | 98.0 | 98.0 | +0.0 (-3.0 to +3.0) | -4.0 (-10.1 to +2.0) |

gptnl-e5-small, weight of the keyword list: 0.1 -> 97.0, 0.25 -> 97.0, 0.5 -> 97.0, 1.0 -> 97.0

## generated_en, all (n = 300)

| Model | hit@5 | hybrid | change | hit@1 change |
|---|---|---|---|---|
| bge-m3 | 95.0 | 73.3 | -21.7 (-26.7 to -16.7) | -40.7 (-47.0 to -34.3) |
| e5-nl-small | 87.7 | 68.0 | -19.7 (-25.0 to -14.3) | -33.3 (-39.7 to -26.7) |
| gptnl-e5-small | 92.9 | 73.9 | -19.0 (-23.8 to -14.4) | -34.0 (-40.3 to -27.6) |
| gptnl-robbert-2026 | 78.7 | 66.1 | -12.6 (-17.4 to -7.7) | -16.9 (-22.5 to -11.3) |
| gte-multilingual-base | 88.0 | 70.0 | -18.0 (-23.3 to -12.7) | -22.7 (-29.3 to -15.7) |
| minilm-l12-multilingual | 49.0 | 56.3 | +7.3 (+1.3 to +13.3) | +2.0 (-4.0 to +8.0) |
| multilingual-e5-large | 94.7 | 69.3 | -25.3 (-30.3 to -20.0) | -37.0 (-43.3 to -31.0) |
| multilingual-e5-small | 84.3 | 63.3 | -21.0 (-26.3 to -15.7) | -30.7 (-36.7 to -24.7) |
| qwen3-embedding-0.6b | 94.3 | 75.0 | -19.3 (-24.3 to -14.3) | -35.0 (-41.3 to -29.0) |
| robbert-2026-retrieval | 69.7 | 66.0 | -3.7 (-9.0 to +2.0) | -5.0 (-11.0 to +1.0) |
| snowflake-arctic-l-v2 | 96.7 | 75.7 | -21.0 (-25.7 to -16.3) | -43.7 (-49.7 to -37.3) |

gptnl-e5-small, weight of the keyword list: 0.1 -> 92.6, 0.25 -> 91.7, 0.5 -> 87.7, 1.0 -> 73.9

## generated_en, register:formeel (n = 101)

| Model | hit@5 | hybrid | change | hit@1 change |
|---|---|---|---|---|
| bge-m3 | 98.0 | 67.3 | -30.7 (-40.6 to -21.8) | -49.5 (-60.4 to -38.6) |
| e5-nl-small | 90.1 | 65.3 | -24.8 (-34.7 to -14.9) | -35.6 (-46.5 to -23.8) |
| gptnl-e5-small | 95.7 | 70.0 | -25.7 (-34.7 to -17.2) | -35.3 (-46.2 to -24.1) |
| gptnl-robbert-2026 | 87.0 | 66.3 | -20.6 (-29.9 to -11.7) | -21.5 (-32.0 to -11.2) |
| gte-multilingual-base | 95.0 | 68.3 | -26.7 (-35.6 to -17.8) | -26.7 (-38.6 to -14.9) |
| minilm-l12-multilingual | 53.5 | 58.4 | +5.0 (-5.9 to +16.8) | +5.9 (-4.0 to +15.8) |
| multilingual-e5-large | 99.0 | 65.3 | -33.7 (-43.6 to -24.8) | -36.6 (-47.5 to -25.7) |
| multilingual-e5-small | 85.1 | 60.4 | -24.8 (-34.7 to -14.9) | -33.7 (-44.6 to -22.8) |
| qwen3-embedding-0.6b | 98.0 | 72.3 | -25.7 (-34.7 to -16.8) | -39.6 (-49.5 to -29.7) |
| robbert-2026-retrieval | 78.2 | 67.3 | -10.9 (-19.8 to -2.0) | -10.9 (-22.8 to +0.0) |
| snowflake-arctic-l-v2 | 99.0 | 74.3 | -24.8 (-33.7 to -16.8) | -48.5 (-59.4 to -37.6) |

gptnl-e5-small, weight of the keyword list: 0.1 -> 95.7, 0.25 -> 94.4, 0.5 -> 87.1, 1.0 -> 70.0

## generated_en, register:spreektaal (n = 100)

| Model | hit@5 | hybrid | change | hit@1 change |
|---|---|---|---|---|
| bge-m3 | 89.0 | 65.0 | -24.0 (-33.0 to -16.0) | -37.0 (-48.0 to -25.0) |
| e5-nl-small | 82.0 | 56.0 | -26.0 (-36.0 to -17.0) | -36.0 (-48.0 to -24.0) |
| gptnl-e5-small | 87.0 | 65.0 | -22.0 (-30.7 to -14.0) | -37.0 (-47.3 to -26.0) |
| gptnl-robbert-2026 | 64.3 | 50.0 | -14.3 (-22.3 to -6.7) | -13.3 (-21.7 to -5.3) |
| gte-multilingual-base | 76.0 | 57.0 | -19.0 (-29.0 to -9.0) | -28.0 (-39.0 to -18.0) |
| minilm-l12-multilingual | 40.0 | 42.0 | +2.0 (-8.0 to +12.0) | -7.0 (-16.0 to +3.0) |
| multilingual-e5-large | 87.0 | 63.0 | -24.0 (-34.0 to -14.0) | -39.0 (-50.0 to -28.0) |
| multilingual-e5-small | 80.0 | 50.0 | -30.0 (-40.0 to -20.0) | -33.0 (-43.0 to -22.0) |
| qwen3-embedding-0.6b | 88.0 | 65.0 | -23.0 (-33.0 to -14.0) | -36.0 (-47.0 to -25.0) |
| robbert-2026-retrieval | 53.0 | 48.0 | -5.0 (-15.0 to +5.0) | +1.0 (-8.0 to +11.0) |
| snowflake-arctic-l-v2 | 92.0 | 66.0 | -26.0 (-35.0 to -18.0) | -39.0 (-49.0 to -28.0) |

gptnl-e5-small, weight of the keyword list: 0.1 -> 86.7, 0.25 -> 85.3, 0.5 -> 82.7, 1.0 -> 65.0

## generated_en, register:jargon (n = 99)

| Model | hit@5 | hybrid | change | hit@1 change |
|---|---|---|---|---|
| bge-m3 | 98.0 | 87.9 | -10.1 (-17.2 to -3.0) | -35.4 (-46.5 to -24.2) |
| e5-nl-small | 90.9 | 82.8 | -8.1 (-16.2 to +0.0) | -28.3 (-39.4 to -18.2) |
| gptnl-e5-small | 96.0 | 86.9 | -9.1 (-15.8 to -2.4) | -29.6 (-40.7 to -18.9) |
| gptnl-robbert-2026 | 84.8 | 82.2 | -2.7 (-10.8 to +5.1) | -15.8 (-25.4 to -6.6) |
| gte-multilingual-base | 92.9 | 84.8 | -8.1 (-16.2 to +0.0) | -13.1 (-25.3 to -1.0) |
| minilm-l12-multilingual | 53.5 | 68.7 | +15.2 (+6.1 to +25.3) | +7.1 (-3.0 to +17.2) |
| multilingual-e5-large | 98.0 | 79.8 | -18.2 (-26.3 to -11.1) | -35.4 (-46.5 to -25.3) |
| multilingual-e5-small | 87.9 | 79.8 | -8.1 (-16.2 to +0.0) | -25.3 (-36.4 to -14.1) |
| qwen3-embedding-0.6b | 97.0 | 87.9 | -9.1 (-16.2 to -2.0) | -29.3 (-40.4 to -19.2) |
| robbert-2026-retrieval | 77.8 | 82.8 | +5.1 (-4.0 to +14.1) | -5.1 (-16.2 to +6.1) |
| snowflake-arctic-l-v2 | 99.0 | 86.9 | -12.1 (-19.2 to -5.1) | -43.4 (-53.5 to -33.3) |

gptnl-e5-small, weight of the keyword list: 0.1 -> 95.3, 0.25 -> 95.3, 0.5 -> 93.3, 1.0 -> 86.9

## kamervragen_nl, all (n = 471)

| Model | hit@5 | hybrid | change | hit@1 change |
|---|---|---|---|---|
| bge-m3 | 87.5 | 86.8 | -0.6 (-3.6 to +2.3) | -0.4 (-3.8 to +3.0) |
| e5-nl-small | 84.5 | 84.1 | -0.4 (-3.0 to +2.1) | +4.5 (+1.1 to +8.1) |
| gptnl-e5-small | 84.7 | 86.0 | +1.3 (-1.4 to +4.0) | +2.8 (-0.5 to +6.2) |
| gptnl-robbert-2026 | 86.7 | 88.2 | +1.5 (-1.2 to +4.1) | -0.2 (-3.6 to +3.1) |
| gte-multilingual-base | 77.5 | 84.1 | +6.6 (+3.4 to +9.8) | +6.8 (+3.0 to +10.6) |
| minilm-l12-multilingual | 63.3 | 80.5 | +17.2 (+13.2 to +21.4) | +14.9 (+11.3 to +18.7) |
| multilingual-e5-large | 87.7 | 86.8 | -0.8 (-3.6 to +1.9) | +3.2 (-0.6 to +7.0) |
| multilingual-e5-small | 79.6 | 83.0 | +3.4 (+0.2 to +6.6) | +5.5 (+2.1 to +8.9) |
| qwen3-embedding-0.6b | 82.2 | 85.1 | +3.0 (-0.2 to +6.2) | +4.7 (+1.3 to +8.1) |
| robbert-2026-retrieval | 80.7 | 86.0 | +5.3 (+2.1 to +8.5) | +10.0 (+5.9 to +13.8) |
| snowflake-arctic-l-v2 | 88.3 | 87.9 | -0.4 (-3.2 to +2.3) | -0.2 (-3.4 to +3.2) |

gptnl-e5-small, weight of the keyword list: 0.1 -> 86.0, 0.25 -> 86.6, 0.5 -> 86.6, 1.0 -> 86.0

## bedrijf_nl, all (n = 635)

| Model | hit@5 | hybrid | change | hit@1 change |
|---|---|---|---|---|
| bge-m3 | 86.9 | 87.1 | +0.2 (-2.8 to +3.3) | -2.8 (-6.9 to +1.1) |
| e5-nl-small | 81.9 | 84.7 | +2.8 (-0.2 to +5.8) | +1.1 (-2.5 to +4.7) |
| gptnl-e5-small | 88.0 | 87.8 | -0.2 (-2.8 to +2.3) | +1.4 (-2.2 to +4.9) |
| gptnl-robbert-2026 | 78.3 | 84.6 | +6.4 (+3.7 to +9.1) | +8.0 (+4.6 to +11.2) |
| gte-multilingual-base | 76.5 | 82.8 | +6.3 (+3.1 to +9.4) | +8.0 (+4.3 to +12.0) |
| minilm-l12-multilingual | 38.6 | 62.0 | +23.5 (+20.0 to +27.1) | +15.3 (+12.0 to +18.6) |
| multilingual-e5-large | 89.6 | 87.6 | -2.0 (-4.7 to +0.8) | -2.5 (-6.3 to +1.4) |
| multilingual-e5-small | 83.8 | 85.5 | +1.7 (-1.1 to +4.6) | +2.7 (-1.1 to +6.6) |
| qwen3-embedding-0.6b | 75.7 | 81.3 | +5.5 (+2.0 to +8.8) | +6.1 (+2.7 to +9.8) |
| robbert-2026-retrieval | 65.2 | 77.8 | +12.6 (+9.3 to +16.1) | +15.6 (+12.0 to +19.4) |
| snowflake-arctic-l-v2 | 90.6 | 87.1 | -3.5 (-6.1 to -0.8) | -5.7 (-9.4 to -1.9) |

gptnl-e5-small, weight of the keyword list: 0.1 -> 88.9, 0.25 -> 90.0, 0.5 -> 89.8, 1.0 -> 87.8

## bedrijf_nl, register:formeel (n = 213)

| Model | hit@5 | hybrid | change | hit@1 change |
|---|---|---|---|---|
| bge-m3 | 86.9 | 93.9 | +7.0 (+2.8 to +11.7) | +0.5 (-5.6 to +7.0) |
| e5-nl-small | 80.3 | 89.2 | +8.9 (+3.8 to +14.1) | +7.0 (+0.9 to +13.6) |
| gptnl-e5-small | 89.0 | 93.7 | +4.7 (+0.8 to +8.8) | +3.9 (-1.4 to +9.5) |
| gptnl-robbert-2026 | 83.6 | 91.0 | +7.4 (+3.8 to +11.1) | +10.8 (+4.9 to +16.5) |
| gte-multilingual-base | 73.7 | 85.0 | +11.3 (+6.6 to +16.0) | +8.5 (+2.3 to +14.6) |
| minilm-l12-multilingual | 43.7 | 68.1 | +24.4 (+18.8 to +30.5) | +15.0 (+9.4 to +21.1) |
| multilingual-e5-large | 90.6 | 93.0 | +2.3 (-0.9 to +6.1) | +5.2 (-1.4 to +11.7) |
| multilingual-e5-small | 83.6 | 89.7 | +6.1 (+1.4 to +11.3) | +5.6 (-0.5 to +11.7) |
| qwen3-embedding-0.6b | 77.9 | 86.9 | +8.9 (+4.2 to +13.6) | +8.9 (+2.8 to +15.5) |
| robbert-2026-retrieval | 73.7 | 85.9 | +12.2 (+7.0 to +17.4) | +18.3 (+12.2 to +24.4) |
| snowflake-arctic-l-v2 | 91.1 | 93.0 | +1.9 (-1.9 to +5.6) | +0.9 (-5.6 to +7.0) |

gptnl-e5-small, weight of the keyword list: 0.1 -> 89.5, 0.25 -> 91.9, 0.5 -> 92.8, 1.0 -> 93.7

## bedrijf_nl, register:spreektaal (n = 211)

| Model | hit@5 | hybrid | change | hit@1 change |
|---|---|---|---|---|
| bge-m3 | 85.3 | 76.3 | -9.0 (-15.2 to -2.8) | -13.3 (-21.3 to -4.7) |
| e5-nl-small | 74.4 | 71.1 | -3.3 (-9.0 to +2.8) | -3.8 (-10.4 to +2.8) |
| gptnl-e5-small | 79.1 | 74.2 | -4.9 (-10.6 to +0.8) | -3.9 (-10.7 to +2.8) |
| gptnl-robbert-2026 | 65.2 | 70.3 | +5.1 (-1.0 to +11.4) | +2.9 (-2.7 to +8.7) |
| gte-multilingual-base | 73.9 | 73.0 | -0.9 (-7.1 to +5.2) | +3.3 (-4.3 to +10.9) |
| minilm-l12-multilingual | 27.0 | 49.3 | +22.3 (+16.6 to +28.4) | +12.3 (+7.6 to +18.0) |
| multilingual-e5-large | 83.4 | 74.4 | -9.0 (-15.2 to -3.3) | -13.7 (-21.3 to -6.2) |
| multilingual-e5-small | 74.9 | 73.0 | -1.9 (-7.6 to +3.8) | +2.4 (-4.3 to +9.5) |
| qwen3-embedding-0.6b | 69.2 | 68.2 | -0.9 (-8.1 to +6.2) | +0.0 (-6.2 to +6.2) |
| robbert-2026-retrieval | 52.1 | 62.6 | +10.4 (+3.8 to +17.1) | +6.6 (+0.5 to +12.8) |
| snowflake-arctic-l-v2 | 88.2 | 73.9 | -14.2 (-19.9 to -8.5) | -18.0 (-25.1 to -10.9) |

gptnl-e5-small, weight of the keyword list: 0.1 -> 80.9, 0.25 -> 80.7, 0.5 -> 79.3, 1.0 -> 74.2

## bedrijf_nl, register:jargon (n = 211)

| Model | hit@5 | hybrid | change | hit@1 change |
|---|---|---|---|---|
| bge-m3 | 88.6 | 91.0 | +2.4 (-2.4 to +7.1) | +4.3 (-1.9 to +10.4) |
| e5-nl-small | 91.0 | 93.8 | +2.8 (-1.4 to +7.1) | +0.0 (-5.7 to +5.2) |
| gptnl-e5-small | 95.7 | 95.3 | -0.5 (-3.6 to +2.7) | +4.1 (-2.4 to +10.3) |
| gptnl-robbert-2026 | 85.9 | 92.6 | +6.6 (+2.9 to +10.4) | +10.2 (+4.4 to +15.8) |
| gte-multilingual-base | 82.0 | 90.5 | +8.5 (+3.3 to +13.7) | +12.3 (+5.2 to +19.0) |
| minilm-l12-multilingual | 45.0 | 68.7 | +23.7 (+17.5 to +29.9) | +18.5 (+12.8 to +24.2) |
| multilingual-e5-large | 94.8 | 95.3 | +0.5 (-3.8 to +4.7) | +0.9 (-4.7 to +6.6) |
| multilingual-e5-small | 92.9 | 93.8 | +0.9 (-2.4 to +4.3) | +0.0 (-6.2 to +6.2) |
| qwen3-embedding-0.6b | 80.1 | 88.6 | +8.5 (+3.3 to +13.7) | +9.5 (+3.3 to +15.6) |
| robbert-2026-retrieval | 69.7 | 84.8 | +15.2 (+9.5 to +20.9) | +21.8 (+15.2 to +28.4) |
| snowflake-arctic-l-v2 | 92.4 | 94.3 | +1.9 (-2.4 to +6.2) | +0.0 (-6.2 to +5.7) |

gptnl-e5-small, weight of the keyword list: 0.1 -> 96.2, 0.25 -> 97.5, 0.5 -> 97.2, 1.0 -> 95.3

## bedrijf_en, all (n = 635)

| Model | hit@5 | hybrid | change | hit@1 change |
|---|---|---|---|---|
| bge-m3 | 83.1 | 54.3 | -28.8 (-33.1 to -24.6) | -25.8 (-30.2 to -21.6) |
| e5-nl-small | 71.0 | 49.4 | -21.6 (-25.5 to -17.6) | -15.0 (-18.7 to -11.2) |
| gptnl-e5-small | 78.5 | 52.5 | -26.0 (-30.0 to -22.1) | -19.1 (-23.0 to -15.2) |
| gptnl-robbert-2026 | 51.1 | 43.1 | -8.0 (-11.6 to -4.4) | -7.6 (-10.8 to -4.5) |
| gte-multilingual-base | 76.5 | 54.2 | -22.4 (-26.6 to -18.3) | -19.2 (-23.5 to -14.8) |
| minilm-l12-multilingual | 39.5 | 46.3 | +6.8 (+2.5 to +11.0) | +1.1 (-2.7 to +4.7) |
| multilingual-e5-large | 88.5 | 55.9 | -32.6 (-36.9 to -28.5) | -32.1 (-36.7 to -27.6) |
| multilingual-e5-small | 67.1 | 48.0 | -19.1 (-23.1 to -15.0) | -12.9 (-16.9 to -9.1) |
| qwen3-embedding-0.6b | 73.2 | 51.3 | -21.9 (-26.0 to -17.8) | -18.3 (-22.5 to -14.2) |
| robbert-2026-retrieval | 37.5 | 36.5 | -0.9 (-4.4 to +2.7) | -0.6 (-3.8 to +2.5) |
| snowflake-arctic-l-v2 | 87.6 | 56.4 | -31.2 (-35.1 to -27.2) | -31.5 (-36.1 to -26.9) |

gptnl-e5-small, weight of the keyword list: 0.1 -> 77.8, 0.25 -> 74.3, 0.5 -> 65.0, 1.0 -> 52.5

## bedrijf_en, register:formeel (n = 213)

| Model | hit@5 | hybrid | change | hit@1 change |
|---|---|---|---|---|
| bge-m3 | 84.5 | 58.2 | -26.3 (-33.3 to -19.2) | -28.2 (-35.7 to -20.7) |
| e5-nl-small | 72.3 | 50.7 | -21.6 (-28.6 to -15.0) | -13.1 (-19.7 to -6.6) |
| gptnl-e5-small | 80.4 | 52.0 | -28.5 (-35.2 to -21.9) | -20.7 (-27.7 to -13.9) |
| gptnl-robbert-2026 | 54.9 | 44.1 | -10.7 (-17.3 to -4.5) | -4.3 (-10.0 to +1.3) |
| gte-multilingual-base | 74.6 | 54.5 | -20.2 (-27.7 to -12.7) | -9.9 (-17.8 to -1.9) |
| minilm-l12-multilingual | 41.3 | 50.2 | +8.9 (+1.4 to +16.4) | +0.0 (-6.6 to +6.6) |
| multilingual-e5-large | 90.1 | 56.3 | -33.8 (-40.9 to -26.8) | -32.9 (-40.8 to -24.9) |
| multilingual-e5-small | 69.5 | 47.9 | -21.6 (-28.6 to -15.0) | -11.3 (-17.4 to -4.7) |
| qwen3-embedding-0.6b | 73.2 | 52.6 | -20.7 (-27.2 to -14.6) | -17.4 (-24.4 to -10.3) |
| robbert-2026-retrieval | 39.0 | 39.4 | +0.5 (-6.6 to +7.0) | +2.8 (-3.3 to +8.5) |
| snowflake-arctic-l-v2 | 88.7 | 58.2 | -30.5 (-37.6 to -23.9) | -31.9 (-39.9 to -24.4) |

gptnl-e5-small, weight of the keyword list: 0.1 -> 78.4, 0.25 -> 75.1, 0.5 -> 65.7, 1.0 -> 52.0

## bedrijf_en, register:spreektaal (n = 211)

| Model | hit@5 | hybrid | change | hit@1 change |
|---|---|---|---|---|
| bge-m3 | 79.1 | 45.0 | -34.1 (-41.2 to -27.0) | -25.1 (-32.7 to -17.5) |
| e5-nl-small | 65.4 | 42.7 | -22.7 (-29.9 to -15.6) | -17.5 (-23.7 to -11.4) |
| gptnl-e5-small | 70.6 | 44.7 | -25.9 (-32.5 to -18.8) | -19.9 (-26.2 to -13.6) |
| gptnl-robbert-2026 | 41.9 | 34.4 | -7.4 (-13.3 to -1.5) | -8.9 (-13.7 to -4.1) |
| gte-multilingual-base | 75.8 | 47.4 | -28.4 (-35.5 to -21.3) | -26.5 (-33.6 to -19.4) |
| minilm-l12-multilingual | 33.6 | 38.9 | +5.2 (-2.4 to +12.8) | -1.4 (-7.1 to +4.3) |
| multilingual-e5-large | 84.8 | 47.4 | -37.4 (-44.5 to -30.3) | -31.8 (-39.3 to -23.7) |
| multilingual-e5-small | 57.8 | 38.4 | -19.4 (-26.5 to -12.3) | -13.7 (-19.9 to -7.1) |
| qwen3-embedding-0.6b | 71.1 | 43.1 | -28.0 (-35.1 to -20.4) | -19.0 (-26.1 to -11.8) |
| robbert-2026-retrieval | 31.3 | 27.5 | -3.8 (-9.5 to +1.9) | -3.3 (-8.1 to +1.4) |
| snowflake-arctic-l-v2 | 85.8 | 47.4 | -38.4 (-45.5 to -31.3) | -32.2 (-39.8 to -24.2) |

gptnl-e5-small, weight of the keyword list: 0.1 -> 70.3, 0.25 -> 66.7, 0.5 -> 56.9, 1.0 -> 44.7

## bedrijf_en, register:jargon (n = 211)

| Model | hit@5 | hybrid | change | hit@1 change |
|---|---|---|---|---|
| bge-m3 | 85.8 | 59.7 | -26.1 (-33.2 to -19.0) | -24.2 (-32.2 to -16.1) |
| e5-nl-small | 75.4 | 55.0 | -20.4 (-27.0 to -13.7) | -14.2 (-21.3 to -7.1) |
| gptnl-e5-small | 84.4 | 60.8 | -23.5 (-29.9 to -17.4) | -16.6 (-23.7 to -9.5) |
| gptnl-robbert-2026 | 56.6 | 50.9 | -5.8 (-11.7 to +0.2) | -9.5 (-15.1 to -3.9) |
| gte-multilingual-base | 79.1 | 60.7 | -18.5 (-25.1 to -11.4) | -21.3 (-28.4 to -14.2) |
| minilm-l12-multilingual | 43.6 | 49.8 | +6.2 (-0.5 to +12.8) | +4.7 (-2.4 to +11.8) |
| multilingual-e5-large | 90.5 | 64.0 | -26.5 (-33.2 to -19.9) | -31.8 (-39.8 to -23.7) |
| multilingual-e5-small | 73.9 | 57.8 | -16.1 (-23.2 to -9.0) | -13.7 (-20.9 to -6.6) |
| qwen3-embedding-0.6b | 75.4 | 58.3 | -17.1 (-24.2 to -10.0) | -18.5 (-25.6 to -11.4) |
| robbert-2026-retrieval | 42.2 | 42.7 | +0.5 (-5.7 to +6.6) | -1.4 (-6.6 to +3.8) |
| snowflake-arctic-l-v2 | 88.2 | 63.5 | -24.6 (-30.8 to -18.5) | -30.3 (-38.4 to -22.3) |

gptnl-e5-small, weight of the keyword list: 0.1 -> 84.8, 0.25 -> 81.2, 0.5 -> 72.4, 1.0 -> 60.8

# Blind rewrite, ovh (n = 98), hit@5

| Model | original | rewritten | change | both | hybrid | rewritten + hybrid | change |
|---|---|---|---|---|---|---|---|
| bge-m3 | 88.8 | 91.2 | +2.4 (-1.4 to +6.5) | 90.1 | 70.4 | 83.7 | -5.1 (-12.2 to +2.0) |
| bm25 | 60.2 | 71.1 | +10.9 (+4.4 to +17.7) | 63.6 | | | |
| e5-nl-small | 80.6 | 82.7 | +2.0 (-4.1 to +8.2) | 81.6 | 68.4 | 81.6 | +1.0 (-6.5 to +8.8) |
| gptnl-e5-small | 84.4 | 90.2 | +5.9 (+1.8 to +10.4) | 88.0 | 68.7 | 81.4 | -2.9 (-10.0 to +4.0) |
| gptnl-robbert-2026 | 85.9 | 90.0 | +4.1 (-0.0 to +9.0) | 89.8 | 73.0 | 82.9 | -2.9 (-10.6 to +4.5) |
| gte-multilingual-base | 75.5 | 78.9 | +3.4 (-0.3 to +7.8) | 78.6 | 67.3 | 82.0 | +6.5 (-2.4 to +15.6) |
| minilm-l12-multilingual | 38.8 | 45.2 | +6.5 (+1.0 to +12.2) | 44.2 | 50.0 | 62.6 | +23.8 (+15.3 to +33.0) |
| multilingual-e5-large | 87.8 | 87.1 | -0.7 (-5.8 to +4.4) | 88.4 | 71.4 | 79.9 | -7.8 (-15.3 to -0.3) |
| multilingual-e5-small | 76.5 | 79.6 | +3.1 (-2.4 to +8.5) | 77.2 | 66.3 | 79.9 | +3.4 (-4.4 to +11.2) |
| qwen3-embedding-0.6b | 77.6 | 83.3 | +5.8 (-0.0 to +11.9) | 83.3 | 67.3 | 79.6 | +2.0 (-5.4 to +9.9) |
| robbert-2026-retrieval | 61.2 | 72.8 | +11.6 (+4.8 to +19.0) | 70.1 | 66.3 | 81.6 | +20.4 (+10.2 to +31.0) |
| snowflake-arctic-l-v2 | 90.8 | 89.8 | -1.0 (-4.1 to +1.4) | 90.1 | 69.4 | 81.3 | -9.5 (-17.3 to -2.0) |

# Blind rewrite, bed (n = 211), hit@5

| Model | original | rewritten | change | both | hybrid | rewritten + hybrid | change |
|---|---|---|---|---|---|---|---|
| bge-m3 | 85.3 | 83.3 | -2.1 (-5.5 to +1.1) | 85.9 | 76.3 | 77.7 | -7.6 (-13.0 to -1.9) |
| bm25 | 54.0 | 60.5 | +6.5 (+1.9 to +11.2) | 57.7 | | | |
| e5-nl-small | 74.4 | 77.7 | +3.3 (-0.5 to +7.1) | 78.0 | 71.1 | 76.6 | +2.2 (-2.8 to +7.4) |
| gptnl-e5-small | 79.1 | 80.7 | +1.6 (-1.8 to +4.9) | 81.8 | 74.2 | 79.4 | +0.2 (-4.7 to +5.3) |
| gptnl-robbert-2026 | 65.2 | 72.6 | +7.4 (+3.6 to +11.4) | 71.6 | 70.3 | 76.3 | +11.2 (+5.2 to +17.2) |
| gte-multilingual-base | 73.9 | 71.4 | -2.5 (-7.1 to +2.2) | 74.9 | 73.0 | 75.4 | +1.4 (-5.1 to +7.9) |
| minilm-l12-multilingual | 27.0 | 38.2 | +11.2 (+7.1 to +15.6) | 34.3 | 49.3 | 57.0 | +30.0 (+24.2 to +36.2) |
| multilingual-e5-large | 83.4 | 86.9 | +3.5 (+0.2 to +6.8) | 86.9 | 74.4 | 79.9 | -3.5 (-9.2 to +2.2) |
| multilingual-e5-small | 74.9 | 79.0 | +4.1 (-0.3 to +8.7) | 78.8 | 73.0 | 76.9 | +2.1 (-3.5 to +7.6) |
| qwen3-embedding-0.6b | 69.2 | 70.3 | +1.1 (-3.9 to +6.0) | 70.8 | 68.2 | 71.9 | +2.7 (-3.3 to +8.8) |
| robbert-2026-retrieval | 52.1 | 58.5 | +6.3 (+1.3 to +11.4) | 56.7 | 62.6 | 70.5 | +18.3 (+11.7 to +25.1) |
| snowflake-arctic-l-v2 | 88.2 | 88.0 | -0.2 (-3.0 to +2.7) | 89.1 | 73.9 | 79.0 | -9.2 (-13.7 to -4.7) |
