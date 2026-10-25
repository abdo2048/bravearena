# GitHub issue #10 reply draft — v1.5.10 — 2026-10-24

**Private draft only; not posted.** Post only after the owner publishes v1.5.10 to the intended update channels. Recheck the current issue thread first. Do not imply the release is available before publication.

> Thanks for the report. I found why the Export button could be missing when following up from Brave Search results into Ask: the previous script matched only the `/ask` route, but Brave can switch to Ask within the same page without a full reload. I prepared v1.5.10 with matches across all pages on the standard Brave Search and Safe Search hosts, so the script is active before that transition. The Export button may be visible on search-result pages before Ask opens; that is intentional. The version is bumped so userscript managers can offer the update to existing installs.
>
> I tested the Search-to-Ask flow on both supported hosts, including direct Ask, Back/Forward, an older sidebar conversation, and New Conversation. Answers and Sources matched where available, and only one Export button appeared. Once v1.5.10 is available, could you try the search-results follow-up again and confirm whether it works for you? Please omit credentials, session headers, and private conversation content.
