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

### v3 update from 21 Dec 2026, 20:47 slot on (user approved "plan v3", goal 50k followers). OVERRIDES v2 and the task prompt where they differ.
Why: 34 posts, 0 shares and 0 saves in total; most Reels reach 1-10 people. Only Reels showing a very well-known brand or a universal office pain in the first second passed 40: McDonald's AI drive-thru fail (147), same email before/after (119), user's Friday status update with full prompt in caption (62), Google Bard ad (41). Fails of lesser-known names (Air Canada, MyCity, the lawyer) reached 1-4. Carousels reached 1-3. Small samples: these are leads, not proof.
- HOOK RULE (every Reel): scene 1 (<= 1.5 s) shows in big text a brand/tool everyone knows (Excel, ChatGPT, Gmail, Google, Outlook, Teams, Zoom, McDonald's, Apple...) OR a precise office pain everyone lives ("47 unread emails", "Meeting in 5 min", "Boss: need this by EOD"), plus the promised result. Never a generic line ("AI is changing work"). Check this on the contact sheet; fix it if missing.
- 13:47 = SAVE slot: LIST Reel as in v2, with the well-known tool named in scene 1.
- 20:47 = SHARE slot (7-10 s, <= 6 scenes), something you send to a coworker:
  - odd Day N: AI Fail, kinetic style, ONLY brands/tools the general public knows (McDonald's / Google level). Still real and documented (2 serious outlets or an official source).
  - even Day N: RELATABLE, chat style using compare/chat scenes: a universal, slightly funny office situation framed as a sketch ("POV: your boss at 5:59 PM", "Me before AI vs me after AI"), then the real AI fix (before/after, like the 119-reach email Reel). Always marked as a sketch (POV / Me...), never presented as a real event, no real person or real company mocked; the fix shown comes from a real answer you ran.
- No carousels until 1,000 followers. No Trial Reels until 1,000 followers (Instagram refused them on 17 and 21 Dec for too few followers).
- csv "format" column: list | fail | relatable.
- CAPTION: line 1 repeats the brand/tool or pain of scene 1. Full copy-paste prompt for list and relatable; the practical lesson for fails. Then list -> "Save this for your next workday 📌"; fail and relatable -> "Send this to a coworker who needs it 📤". Then "Comment PROMPT and I'll reply with 2 more versions 👇", "Day N/30 of AI at work", "Follow for 2 AI work hacks a day", 5 hashtags.
- COMMENTS: when someone writes PROMPT, reply publicly with 2 complete variations of the Reel's prompt that you tested yourself (never a DM).
- ANALYSIS: parts v1 (reel-011..022, frozen), v2 (reel-023, frozen), v3 (reel-024 on). Tables by format (list / fail / relatable). Track followers against milestones 1,000 / 10,000 / 50,000.
- Main metrics: shares for the 20:47 slot, saves for the 13:47 slot, reach for both.
