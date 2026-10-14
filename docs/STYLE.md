# Style guide — the HTML export

How the exported document is designed, and why. Written for two audiences:
humans changing the look, and AI assistants that must not have to reverse-
engineer intent out of a 2,200-line userscript.

**Rule zero:** these are design *decisions*, not accidents. If something here
surprises you, it is probably deliberate. Change it by changing this document
first.

---

## 1. Design principles

1. **It is a reading document first.** Everything serves someone reading a
   conversation, possibly for an hour, possibly on paper. Decoration loses to
   legibility every time.
2. **Large type is the character.** Body copy is 18px and that is intentional.
   Do not "fix" it down to conventional small web type. Small refinements are
   fine; a shrink is a design change and needs a plan.
3. **Light and dark are equal citizens.** Neither theme is an afterthought.
   Every visual change is verified in both.
4. **Never invent a hierarchy the source does not have.** If Ask Brave renders
   h2 and h3 in the same colour, so do we. The export must not editorialise.
5. **Screen and paper are different media.** Type that reads well on a monitor
   is too large and too loose on paper. The print stylesheet is not a subset of
   the screen stylesheet.
6. **One mechanism, not three.** A single unit (`rem`), a single set of tokens.
   Any second system will drift — that is not hypothetical, it already did.

---

## 2. Type

### 2.1 Units

**`rem` only.** No `em`, no `px` for content sizes.

- `rem` is root-relative, so one value (`html { font-size }`) scales the whole
  document. That is what makes the master slider work.
- `em` is parent-relative and silently differs between contexts — it is how
  inline code drifted larger than the code block once already.
- `px` cannot be scaled by the master slider at all.

### 2.2 Screen scale

Root 16px. Body is the reference.

| Token | Size | Ratio to body | Used for |
|---|---|---|---|
| `--text-scale-h1` | 38.4px (2.4rem) | 2.13 | document title |
| `--text-scale-question` | 22.4px (1.4rem) | 1.24 | the quoted question |
| `--text-scale-h2` | 24px (1.5rem) | 1.33 | section headings |
| `--text-scale-h3` | 20px (1.25rem) | 1.11 | sub-headings |
| `--text-scale-h4` | 17px (1.0625rem) | 0.94 | minor headings |
| `--text-scale-base` | 18px (1.125rem) | 1.00 | body copy |
| `--text-scale-small` | 14.4px (0.9rem) | 0.80 | tables, TOC links, metadata |
| `--text-scale-code` | 13.6px (0.85rem) | 0.76 | code blocks |
| `--text-scale-code-inline` | 12.8px (0.8rem) | 0.71 | inline code |

**The code rule:** inline code sits *below* body and *below* code blocks. Mono
type has a much larger x-height than Inter, so at equal size it reads *larger*
than the text around it. Undersizing is the correction, not the mistake.

### 2.3 Print scale

Printed type is **smaller and tighter** than screen type. This is standard
practice, not a downgrade — see the sources at the end.

| Token | Screen | Print |
|---|---|---|
| body | 18px | 12.5px (≈9.4pt) |
| h1 | 38.4px | 28px |
| h2 | 24px | 19px |
| h3 | 20px | 15.5px |
| h4 | 17px | 13px |
| question | 22.4px | 15px |
| code block | 13.6px | 10.5px |
| inline code | 12.8px | 10px |
| body leading | 1.7 | 1.38 |
| measure | container | `max-width: 68ch` |

Print targets: body 10–12pt, measure 45–75 characters (~66 ideal), leading
120–145%. Ours sits at ≈9.4pt / 68ch / 138%.

**Indent or space between paragraphs, never both.** We use space.

---

## 3. Colour

| Token | Light | Dark | It is for | It is NOT for |
|---|---|---|---|---|
| `--text-primary` | `#0f172a` | `#f1f5f9` | body, headings | — |
| `--text-secondary` | `#475569` | `#cbd5e1` | metadata, labels, TOC links, blockquotes, buttons | **content headings** |

**Headings do not carry their own `color`.** They inherit `--text-primary`.
This is a hard rule, learned the hard way: `h3` was filed under
`--text-secondary` for several releases, so every h3 rendered muted grey while
h2 was near-black — a hierarchy the source page does not have.

If a heading genuinely needs to look different (e.g. the uppercase "Sources"
label, which is a *label* and not a content heading), it must be a named
component with its own class, not a bare `h3` rule.

---

## 4. Layout and spacing

- The answer column is width-constrained; in print it becomes `68ch` (§2.3).
- Section rhythm comes from heading margins, not from filler elements.
- Dividers between questions use `───────`. They are **hidden in print** —
  questions already carry `Q1:`/`Q2:` labels, and the divider wastes ink.

---

## 5. Components

| Component | Rule |
|---|---|
| **Question** | Quoted, with a coloured left border and a `Q1:` label. Its own size token — a question is not a heading. |
| **Answer** | Body copy at `--text-scale-base`. |
| **Headings** | Inherit colour. Size from tokens only. |
| **Tables** | Header row repeats across pages. `tr` may break across pages; the **table itself never does** (it would be pushed to its own page, leaving a gap). |
| **Code block** | Dark surface, wraps (`pre-wrap`), sized from `--text-scale-code`. |
| **Inline code** | Pill background, sized from `--text-scale-code-inline` — deliberately smaller than body. |
| **Citations / Sources** | Numbered list, muted label heading, favicons optional. Link text is the title; the URL is the target. |
| **TOC** | Screen only. Hidden in print; replaced by a printed contents page. |

---

## 6. Print

- Always prints **light**, regardless of the reader's theme or any toggle.
- Interactive UI (TOC sidebar, copy buttons, table menus, toggles) is hidden.
- Code blocks print on a **light** surface when the output is meant for paper —
  dark blocks waste toner and some printers drop the fill entirely.
- Link targets are printed after the text, except inside citations (where the
  URL is already the text).
- Headings must not be orphaned at the bottom of a page.

---

## 7. Theming

- Default is the OS preference (`prefers-color-scheme`).
- A reader-facing toggle may override it, stored in `localStorage`.
- **The toggle never affects print.** Print is always light.

---

## 8. Changing the style

Before changing anything visual:

1. State the change and **why** in prose.
2. Show **measured numbers** before and after (sizes, colours) — not just a
   description.
3. Check it in **light and dark**.
4. Check it in **print** if it affects anything in §6.
5. Record the decision where the next person will find it.

Anything that changes default output needs the owner's agreement.

---

## Sources

Print typography practice is well established and is what §2.3 is based on:

- Butterick, *Practical Typography* — "Smaller on paper; bigger on screen."
  Print body 10–12pt, web 15–25px; leading 120–145%; 45–90 characters.
  <https://practicaltypography.com/point-size.html>
- Book typography guidance: body 9–11pt, measure 45–75 characters (~66 ideal),
  leading 120–145%; avoid widows and orphans; indent **or** space, never both.
  <https://madegooddesigns.com/book-typography/>
