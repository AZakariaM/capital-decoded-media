# A/B analysis: voice x style (updated 20 Dec 2026, 23:47 run)

Data: ig/experiments.csv, fresh Windsor pull (cache age 0) on 20 Dec 23:50 UTC.
Test Reels measured: reel-011 to reel-019 (9 Reels; 019 is ~24 h old). 020-022 count next time.
All test Reels are normal posts (Trial refused: account below the follower minimum).

## By voice
| voice | n | watch_ratio | avg_watch_s | reach | shares |
|---|---|---|---|---|---|
| bm_george | 2 | 0.61 | 5.08 | 7.5 | 0 |
| am_michael | 2 | 0.59 | 5.49 | 8.0 | 0 |
| af_heart | 2 | 0.35 | 2.71 | 23.0 | 0 |
| am_fenrir | 3 | 0.34 | 2.67 | 4.3 | 0 |

## By style
| style | n | watch_ratio | avg_watch_s | reach | shares |
|---|---|---|---|---|---|
| chat | 3 | 0.59 | 4.20 | 5.0 | 0 |
| kinetic | 3 | 0.52 | 4.61 | 16.3 | 0 |
| story | 3 | 0.28 | 2.71 | 8.7 | 0 |

## By combination (1 Reel each)
| combo | reel | watch_ratio | avg_watch_s | reach |
|---|---|---|---|---|
| fenrir + story | 011 | 0.36 | 3.25 | 6 |
| heart + chat | 012 | 0.36 | 2.38 | 5 |
| michael + kinetic | 013 | 0.89 | 8.16 | 7 |
| george + story | 014 | 0.19 | 2.08 | 11 |
| fenrir + chat | 015 | 0.36 | 2.12 | 6 |
| heart + kinetic | 016 | 0.35 | 3.03 | 41 |
| michael + story | 017 | 0.30 | 2.81 | 9 |
| george + chat | 018 | 1.04 | 8.09 | 4 |
| fenrir + kinetic | 019 | 0.31 | 2.65 | 1 |

Baseline (old am_adam kinetic Reels 001-010): avg_watch_s ~3.7.

## Findings
1. Story is last in every way that matters: 3 Reels, all between 0.19 and 0.36 (avg 0.28), and it is also the longest style (9-11 s). This is the first result with 3 Reels per variant.
2. Chat (0.59) and kinetic (0.52) are close, and each is pulled up by one Reel (018 at 1.04, 013 at 0.89) watched by only 4-7 people. Not a clear winner yet.
3. Voices: George and Michael lead (~0.6) but only on 2 Reels each, both lifted by those same two outliers. Fenrir (3 Reels) is steady at ~0.34. No voice verdict. Reach (1-41) and zero shares remain the real bottleneck.

## Decision
Phase 2 is NOT triggered: no single voice + style leads clearly on >= 3 Reels. Keep the rotation for a second cycle (reel-023 to reel-034) so each voice and each style reaches 3+ Reels. Watch story closely: if it stays under 0.35 after 2 more Reels, propose dropping it or making it shorter (8-9 s).
