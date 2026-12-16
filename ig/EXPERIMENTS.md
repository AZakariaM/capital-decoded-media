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
