# A/B analysis: voice x style (updated 19 Dec 2026, 23:47 run)

Data: ig/experiments.csv. Test Reels measured at least 24 h after posting: reel-011 to reel-016 (6 Reels).
Reels 017-019 are too recent and will count in the next analysis. Windsor cache may lag up to ~21 h.
No Trial Reels: Instagram refused them (account below the follower minimum), so all test Reels are normal posts.

## By voice
| voice | n | watch_ratio | avg_watch_s | reach | shares |
|---|---|---|---|---|---|
| am_fenrir | 2 | 0.39 | 2.91 | 5.0 | 0 |
| af_heart | 2 | 0.38 | 2.82 | 22.0 | 0 |
| am_michael | 1 | 0.96 | 8.81 | 6.0 | 0 |
| bm_george | 1 | 0.18 | 2.04 | 10.0 | 0 |

## By style
| style | n | watch_ratio | avg_watch_s | reach | shares |
|---|---|---|---|---|---|
| story | 2 (011, 014) | 0.29 | 2.80 | 7.5 | 0 |
| chat | 2 (012, 015) | 0.39 | 2.42 | 4.5 | 0 |
| kinetic | 2 (013, 016) | 0.66 | 5.94 | 23.0 | 0 |

## By combination (1 Reel each so far)
| combo | reel | watch_ratio | avg_watch_s | reach |
|---|---|---|---|---|
| fenrir + story | 011 | 0.39 | 3.56 | 5 |
| heart + chat | 012 | 0.39 | 2.57 | 4 |
| michael + kinetic | 013 | 0.96 | 8.81 | 6 |
| george + story | 014 | 0.18 | 2.04 | 10 |
| fenrir + chat | 015 | 0.38 | 2.26 | 5 |
| heart + kinetic | 016 | 0.36 | 3.07 | 40 |

Baseline (old am_adam kinetic Reels 001-010): avg_watch_s 3.71, watch_ratio 0.18 (only 4 Reels have a ratio).

## Findings
1. Kinetic leads (watch_ratio 0.66), but every kinetic Reel so far is an AI Fail: style and topic are mixed up, so this may be the AI Fail format winning, not the style.
2. Samples are tiny (1-2 Reels per variant, reach 4-40). One Reel (013, 8.8 s watched by 6 people) drives most of the gap. No verdict yet (rule: at least 3 Reels per variant).
3. Story (Sam) does not beat chat yet, and the longest Reel (014, 11 s) has the lowest ratio: shorter seems safer. Reach is the real problem: 4-40 per Reel, no shares at all.

## Decision
Keep the rotation (phase 1) until reel-022. To separate style from topic, from reel-020 a Before/After or Prompt=Result slot may also use kinetic when the rotation says so (already the case), and AI Fail stays kinetic.
