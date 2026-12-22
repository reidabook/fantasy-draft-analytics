---
description: Run the weekly ESPN median-score override + high-score payout report
---

Run the weekly median-score override + payout report for this fantasy league.

1. From the project root, run:
   ```
   .venv/bin/python weekly_update.py $ARGUMENTS
   ```
   (`$ARGUMENTS` is empty by default — defaults to the most recently completed
   week and does a real run. Pass `--week N` to target a specific week, or
   `--dry-run` to fill the ESPN form without submitting or emailing.)
2. If the output says the saved ESPN session expired (`NoSavedSessionError`),
   tell the user to run `.venv/bin/python save_espn_session.py` to log back
   in, then re-run step 1.
3. Report back concisely: the computed median, the Fake team's override
   status (succeeded/failed and why), and the week's high scorer (the Venmo
   payout winner) with the prefilled Venmo pay link the script printed, if any. Don't just paste raw script output — summarize it.
   **Playoff weeks** (the script prints "No high score payout (regular season
   over)", i.e. week > the league's `reg_season_count`): there is no payout.
   Don't mention Venmo, a payout, or a pay link anywhere, in the report or the
   group text, even though the site's awards may still say "weekly payout".
4. weekly_update.py never sends the league group texts itself — it stages a
   plain recap draft at logs/pending_group_text.txt and the site link at
   logs/pending_group_link.txt, and prints both (unless `--dry-run` was
   passed, which skips them entirely). Don't send the recap draft as-is.
   Use it only for the week's numbers, and write a new group text:
   - **Text 1 — narrative recap.** Read the published league site (the local
     render at `../ticerado-bowl/index.html`, especially its "Last Week" and
     "This week" sections) and write a short story of the week, not a list of
     stats. Lead with the high scorer (they get the $5 payout), then the
     week's best storylines: heartbreak losses, close games, wins scored under
     the median, luck ratings, how FAKE TEAM's median did, and a teaser for
     next week's biggest matchup. The whole league reads it, so keep the
     teasing friendly. Every number and claim must come from the site or the
     script output. Point out any claim you inferred instead of reading
     directly (e.g. a record going into the week).
     **Playoff weeks: write a bracket recap instead.** The site doesn't show
     the bracket (it may still say "regular season"), so pull it from ESPN:
     `league.box_scores(week)` and `league.box_scores(week + 1)` via
     `espn_api`, using each matchup's `matchup_type` (`WINNERS_BRACKET`,
     `WINNERS_CONSOLATION_LADDER`, `LOSERS_CONSOLATION_LADDER`) and the
     teams' `standing` as seeds. A winners-bracket matchup with no away team
     is a bye. Lead with who advanced and who was eliminated (with seeds),
     then the next round's bracket matchups, then the consolation games.
     The toilet bowl (`LOSERS_CONSOLATION_LADDER`) is a race for last place:
     a team that loses there stays alive for last, and a team that wins is
     safe. Say who escaped and who is still in the running for last. Don't
     list ESPN's next-week ladder pairings as if they were elimination games.
     FAKE TEAM can't finish last: leave it out of the race for last place.
     Use scores only as supporting detail (margin of an upset, a heartbreak
     loss), not as the focus. Skip the high scorer lead, the payout, and the
     median and luck storylines, unless one of them decided a bracket game.
   - **Text 2 — the site link alone**, already staged in
     logs/pending_group_link.txt. Leave it as is.
   Show the user both texts verbatim and ask them to approve before anything
   goes out to the whole group.
5. Only if the user approves, write Text 1 to logs/pending_group_text.txt,
   then run:
   ```
   .venv/bin/python send_group_text.py
   ```
   It sends the recap, then the link, as two separate messages, and deletes
   each file once it's sent. If they want changes instead, do NOT send. Ask
   what to change, revise, and show both texts again.
