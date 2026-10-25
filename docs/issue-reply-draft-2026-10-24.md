# GitHub issue #10 reply draft — 2026-10-24

**Historical private draft only; not posted.** It was prepared for an in-place v1.5.9 update and is superseded by `docs/issue-reply-draft-2026-10-24-v1.5.10.md`. Recheck the issue thread before any reply.

> Thanks for the report. I found why the Export button could be missing when following up from Brave Search results into Ask: the published v1.5.9 script matched only the `/ask` route, but Brave can switch to Ask within the same page without a full reload. I prepared a correction for the existing v1.5.9 release that matches all pages on the standard Brave Search and Safe Search hosts, so the script is active before that transition. The Export button may be visible on search-result pages before Ask opens; that is intentional. No refresh should be needed.
>
> I tested the updated v1.5.9 script on both supported hosts, including search-to-Ask, direct Ask, Back/Forward, an older sidebar conversation, and a new conversation. The initial and follow-up answers and their Sources matched where available, and only one Export button appeared. Once the updated v1.5.9 files are available, could you try the search-results follow-up again and confirm whether it works for you? Please omit credentials, session headers, and private conversation content.
