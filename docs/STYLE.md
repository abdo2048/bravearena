# Style guide — the HTML export

How the exported document is designed, and why. This is the source of truth for approved visual decisions; proposals that still need owner approval are clearly marked and linked to `docs/plans/`.

**Rule zero:** change this document before changing a visual rule. If a decision is still a proposal, do not implement it as though approved.

---

## 1. Design principles

1. **It is a reading document first.** Everything serves someone reading a conversation, possibly for an hour or on paper. Decoration loses to legibility.
2. **Defaults follow measured Ask Brave type where available.** The user can enlarge or reduce them via saved sliders; do not impose a large-type default on every user.
3. **Light and dark are equal citizens.** Every visual change is verified in both themes and at mobile widths.
4. **Do not invent source roles.** Match measured Brave sizes where it has the role. h1/h4 are document-only roles and use the owner-approved 2px ladder.
5. **Screen and paper are different media.** Print uses its own CSS profile; all saved type controls continue to affect it.
6. **One mechanism, not three.** Content sizes use `rem`/shared tokens so the master slider and role sliders compose rather than drifting.
7. **No broad redesign without a plan and owner approval.** The code palette and targeted contrast roles are selected; the broader Nord-inspired UI palette proposal remains out of scope in `docs/plans/theme-consistency.md`.

---

## 2. Type

### 2.1 Units and controls

Use `rem`-based role tokens for content sizes. The master slider sets the root size; group sliders are multipliers. Avoid fixed `px` or parent-relative `em` overrides that detach an element from its slider. Save settings for future exports.

### 2.2 Approved screen scale

Root/master default is **16px**. The sizes below are defaults at that setting.

| Role | Default | Rem | Notes |
|---|---:|---:|---|
| Body / answer | 16px | `1rem` | Brave answer-body size |
| h1 | 24px | `1.5rem` | document-only; owner-approved ladder |
| h2 | 22px | `1.375rem` | measured from Brave |
| h3 | 20px | `1.25rem` | measured from Brave |
| h4 | 18px | `1.125rem` | document-only; owner-approved ladder |
| Question | 16px, semibold | `1rem` | owner-approved weight 600; 700 made long questions harder to read |
| Inline code | 12.48px | `0.78rem` | current owner-approved default |
| Code block | 12.48px | `0.78rem` | same size as inline code; shared Code slider |
| Table | 14.4px | `0.9rem` | Brave measurement |
| TOC link | 14px | `0.875rem` | current plan default |

The **Code slider controls inline and block code together**. Brave uses an equal size for both (14px DM Mono). The earlier 12px JetBrains Mono trial is superseded by the current owner-approved `0.78rem` default: 12.48px at the 16px master size. Both code styles follow the shared Code and Master sliders.

### 2.3 Print scale

Default print body is **12.48px (about 9.36pt)**; the master slider adjusts it. The print-friendly profile applies the selected `0.92` code coefficient to the current `0.78rem` screen-code default, giving **11.48px** (about 8.61pt) at a 16px base. This coefficient was visually reviewed in a generated PDF and remains tied to the shared Code and Master sliders; see `docs/plans/type-system.md`.

| Role | Screen default | Print target / check |
|---|---:|---:|
| Body | 16px | 12.48px (9.36pt), factor `.78` |
| h1 | 24px | 18.72px (14.04pt), factor `.78` |
| h2 | 22px | 17.16px (12.87pt), factor `.78` |
| h3 | 20px | 15.60px (11.70pt), factor `.78` |
| h4 | 18px | 14.04px (10.53pt), factor `.78` |
| Question | 16px semibold (600) | 12.48px semibold (9.36pt), factor `.78` |
| Code | 12.48px | 11.48px (8.61pt), factor `.92` |

Keep body leading near 1.38 in print and the print measure near 68ch. Do not add a separate print-size slider yet.

---

## 3. Colour

### 3.1 Current page-level palette (still in the release)

| Token | Light | Dark | Use |
|---|---|---|---|
| `--bg-body` | `#f8fafc` | `#0f172a` | page canvas |
| `--bg-surface` | `#ffffff` | `#1e293b` | content/sidebar surfaces |
| `--text-primary` | `#0f172a` | `#f1f5f9` | body and content headings |
| `--text-secondary` | `#475569` | `#cbd5e1` | metadata, labels, TOC, notes |
| `--primary` | `#4f46e5` | `#818cf8` | primary fills, focus, active accents |
| `--accent` | `#0C6E7B` | `#88C0D0` | theme-aware h1 gradient endpoint |
| `--text-accent` | `#4F46E5` | `#A5B4FC` | readable text links on tinted surfaces |
| `--text-on-primary` | `#FFFFFF` | `#0F172A` | contrast on primary fills |
| `--text-table-head` | `#FFFFFF` | `#0F172A` | table header foreground |
| `--border-color` | `#e2e8f0` | `#334155` | separators and borders |

### 3.2 Selected code surfaces — implemented in the current draft

- **Light:** both inline and block code use Nord5 `#E5E9F0`.
- **Dark:** both inline and block code use Nord0 `#2E3440`.
- Inline code uses the theme’s base code foreground; fenced code blocks use contrast-adjusted Nord-derived syntax tokens.
- Highlight.js 11.11.1 tokenizes supported languages at export time; unknown grammars remain escaped, readable plain text.
- Code palette and implementation details: `docs/plans/theme-consistency.md` and `docs/plans/print-and-pdf.md`.

### 3.3 Targeted contrast fixes — implemented; preserve the wider UI

The current draft adds theme-aware text roles without replacing the existing Slate/Indigo layout:

- Dark table headers use `#0F172A` on the existing Indigo `#818CF8` fill (5.98:1); light headers retain white text on `#4F46E5`.
- The h1 gradient endpoints use light `#0C6E7B` and dark `#88C0D0`, each with readable contrast on its header surface.
- `.print-tip` uses the theme-aware `--bg-primary-soft` token.
- Dark citation/active text uses `#A5B4FC`; on the existing slate surface `#334155` this is 5.19:1.

A broader Nord-inspired UI palette refresh remains unapproved and is not part of this change. Keep page surfaces, layout, shadows, and component behavior unchanged unless separately approved; see `docs/plans/theme-consistency.md`.

### 3.4 Contrast and visual validation

For normal-size text, target at least 4.5:1 foreground/background contrast; for 12px syntax tokens, aim nearer 5:1 where feasible. Surface-to-surface contrast is a separate visual-boundary question. Inspect light and dark screenshots as well as calculating ratios; a ratio alone cannot guarantee a balanced palette.

---

## 4. Layout and spacing

- Preserve the existing two-column/sidebar structure and mobile layout.
- Current content uses a 1000px outer max width with a 16px body default. An approximately 68–72ch cap for prose may improve reading, but remains a separate proposal and should not shrink tables or code wrappers.
- Tables keep their responsive inner horizontal scroller; code must not create page-wide overflow on mobile.
- Section rhythm comes from heading margins, not filler elements.
- Dividers between questions remain hidden in print; the questions have `Q1:`/`Q2:` labels.

---

## 5. Components

| Component | Rule |
|---|---|
| **Question** | Keep the quoted treatment, left border, label, and existing visual distinction. Size 16px semibold (600); not a heading. |
| **Answer** | Body copy at the master/base size. |
| **Headings** | Inherit primary text color; sizes from the approved tokens only. |
| **Tables** | Repeat headers in print; avoid row splits where possible; dark header text must contrast with the Indigo fill. Nested `strong` inherits the header's 600 weight so all labels match. |
| **Code block** | Nord5 light / Nord0 dark, contrast-adjusted syntax when supported; use readable plain text otherwise. |
| **Inline code** | Same surface as blocks per theme; 12.48px (`0.78rem`) at base, shared Code slider. |
| **Citations / Sources** | Numbered list, muted label heading, favicons optional. Link text is the title; the URL is the target. |
| **TOC** | Screen sidebar plus a styled clickable print-contents page; PDF anchors are retained. |
| **Chat URL** | Display the current URL under the label “Chat URL”; preserve query parameters and fragment; do not add expiry timing. |
| **Theme toggle** | Floating Light/Dark control; initial unset/legacy-auto state may follow OS preference; persisted explicit choice; hidden in print. |

---

## 6. Print and PDF

- Always prints **light**, regardless of reader theme or toggle; `@page` requests 0.5in margins.
- Interactive UI (sidebar, theme control, copy buttons, menus) is hidden. Export date/capture metadata is hidden, the title prints as crisp selectable text, and the header line/border is removed.
- A styled contents page is shown before the conversation. Its question and section anchors are clickable in exported HTML and generated Chromium/Firefox PDFs; browser-generated outlines/bookmarks are not promised.
- In the **Reading PDF**, the print-only Contents nav sits outside `.main-content`, so give it the same outer reader gutter: `1.25rem` at the top and `1.4rem` on each side, retaining its existing `0.45rem` bottom padding. This is Reading-only; keep the 0.5in page margin and Print-friendly output unchanged.
- The PDF checkbox reveals **Reading** and **Print-friendly** profiles. Reading preserves sources and color; Print-friendly omits sources and flattens large fills to white. The sources-in-print checkbox applies to Ctrl+P from downloaded HTML.
- Code uses the light Nord-derived palette. The screen/Reading default is 12.48px (`0.78rem`) at a 16px base; Print-friendly code is 11.48px with the selected 0.92 coefficient. The shared Code and Master sliders remain effective.
- Link targets are printed after the text, except inside citations where the URL is already the text.
- Headings must not be orphaned at the bottom of a page. Table headers repeat; rows avoid splitting where possible. Strong-marked header text inherits the same 600 weight as sibling headers.

---

## 7. Theming

- The reader-facing control has **Light / Dark only**; Auto is not a button mode.
- On first visit or when a legacy `auto` value is saved, the initial theme follows `prefers-color-scheme`.
- An explicit Light/Dark selection persists via `localStorage`.
- **The toggle never affects print.** Print is always light.
- Broader Nord-inspired page UI changes remain out of scope; see `docs/plans/theme-consistency.md`.

---

## 8. Changing the style

Before changing anything visual:

1. State the change and **why** in prose.
2. Show measured numbers before and after (sizes, colors, contrast) — not just a description.
3. Check in **both light and dark** HTML at desktop and mobile widths.
4. Check in **print** if it affects output on paper.
5. Record the decision where the next person will find it.

Anything that changes default output needs the owner’s agreement. Do not bundle a broad restyle into a bug fix.

---

## References

- Nord palette and the nord0/nord5 swatches: <https://www.nordtheme.com/>
- Nord Highlight.js theme: <https://github.com/nordtheme/highlightjs>
- Nord Light theme port: <https://github.com/nord-light/vscode>
- Detailed code contrast and theme review: `docs/plans/theme-consistency.md`
- Print typography: Butterick, *Practical Typography*, <https://practicaltypography.com/point-size.html>
- Book typography guidance: <https://madegooddesigns.com/book-typography/>
