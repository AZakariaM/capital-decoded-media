# A/B test: voice x style (started 16 Dec 2026, at the user's request)

Each new Reel gets its voice and style from a fixed rotation, so every combination is tested:
- i = reel number - 11  (reel-011 is i = 0)
- voice = VOICES[i % 4], VOICES = [am_fenrir, af_heart, am_michael, bm_george]
- style = STYLES[i % 3],  STYLES = [story, chat, kinetic]
  - story: Sam motion-graphic story (desk / notify / chat / win), see ig/template-story.json
  - chat: screen demo only (chat ask -> chat answer -> cta)
  - kinetic: animated text (hook / stamp / compare / type / list / cta)
- 4 and 3 share no factor, so the 12 combinations appear once in reels 011-022.
- AI Fail slot: if the rotation says "chat", use "kinetic" (no invented chatbot quotes) and log what was really used.

Main metric: watch_ratio = avg_watch_s / seconds (share of the Reel watched). Also reach, shares, saves.
Known confounders, logged in the CSV: slot, format, topic, Trial vs normal. Small samples: no verdict on fewer than 3 Reels per variant, and only on Reels at least 24 h old.

Phase 2 (after reel-022, and only if one variant leads clearly on watch_ratio with >= 3 Reels): 2 of 3 Reels use the leading voice + style, 1 of 3 keeps testing.
Analysis: ig/analysis.md, rewritten by the 23:47 run every day.

## v2 from 21 Dec 2026 (user approved the new plan)
Why: 8 days, 6 followers, reach 10-164/day, 0 shares/saves/comments; story style last (watch_ratio 0.28 on 3 Reels).
- 2 Reels/day instead of 3: 13:47 = LIST Reel (15-25 s, "3 prompts / 3 formulas", save-worthy), 19:47 = SHORT Reel (7-10 s), alternating AI Fail (odd days) and Prompt=Result (even days).
- Story style dropped. Styles now: list (long), chat (short Prompt=Result), kinetic (short AI Fail).
- Voices keep rotating: voice = VOICES[(reel - 11) % 4].
- Hook rule: the first second shows the RESULT (the finished formula, the clean table, the fail), not the problem.
- Caption: full copy-paste prompt in the caption for list Reels (the user's own Reels with a full prompt in the caption reached 38-61 people vs 5-10 for ours).
- Main metrics: watch_ratio for short Reels, saves + shares for list Reels, reach for both.
