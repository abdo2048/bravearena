# GitHub issue reply drafts — 2026-10-21

**Historical private working drafts. Nothing below has been posted.** The Issue #10 draft is superseded by `docs/issue-reply-draft-2026-10-24.md`; verify the current issue state before posting any reply. Do not include user credentials, private prompts, HAR headers/cookies, or raw session data.

## [Issue #8](https://github.com/abdo2048/Ask-Brave-Chat-Exporter/issues/8) — Firefox saves a `.part` file

> Thanks for testing this further and reporting the result. It is helpful that the same v1.5.2 script stopped producing the `.part` file after switching from Fedora's Firefox Flatpak to the Flathub build, and that the updated script also worked there. That points to a difference in the Firefox packaging/download environment rather than a confirmed general exporter defect, though it does not establish the exact cause. Since it is working for you now, I'll leave this closed. If it returns, please reopen with the Firefox package/build and userscript-manager versions; no conversation content or credentials are needed.

## [Issue #9](https://github.com/abdo2048/Ask-Brave-Chat-Exporter/issues/9) — Answers mixed between conversations

> Thanks for retesting with v1.5.5 on two new conversations and confirming that each export contained the correct thread. I'll leave this closed. If the issue returns, please reopen with a minimal, sanitized reproduction and the script/browser/manager versions; please do not post private conversation text.

## [Issue #10](https://github.com/abdo2048/Ask-Brave-Chat-Exporter/issues/10) — Export button missing until refresh

> Thanks for the report and the trace. I don't see a final confirmation yet on whether the v1.5.6 test build fixed the missing-button behavior, so I'm leaving this open. When convenient, could you confirm whether the test build showed the Export button without a refresh? If it still occurs, a short sequence of what you clicked before the button disappeared and the browser/userscript-manager versions would help. Please omit credentials, session headers, and private conversation content.

## [Issue #11](https://github.com/abdo2048/Ask-Brave-Chat-Exporter/issues/11) — Long prompts with “Show More” lose text

> Thanks for reporting this and for trying the v1.5.5 test build. The v1.5.5 change normalizes the full question text and removes the “Show more” affordance from the question used for matching. Could you confirm whether that test build fixed the export for you? If not, please share a short, sanitized reproduction and say whether the full question appears in the exported file; no private prompt text is needed.
