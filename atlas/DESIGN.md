---
name: PQ Atlas (ENS post-quantum readiness audit)
description: A bound reference book for audit findings. One card per topic, plain sans type, grays everywhere, color only where a named party acts.
colors:
  paper: "#f4f6f7"
  desk: "#e9edee"
  rule: "#cfd6d8"
  muted: "#9aa3a6"
  slate: "#4e575a"
  ink-soft: "#1c2123"
  ink: "#14191b"
  edge: "#7f888b"
  stamp-red: "#a03d33"
  search-hit: "#fbefc4"
  gate-ens-blue: "#0080BC"
  gate-dao-green: "#007C23"
  gate-ethereum: "#011A25"
  gate-multi-brown: "#674D49"
  gate-other-gray: "#4A5C63"
  noir-desk: "#000000"
  noir-paper: "#121212"
  noir-raised: "#1c1c1c"
  noir-rule: "#2b2b2b"
  noir-muted: "#5a5a5a"
  noir-slate: "#a0a0a0"
  noir-ink-soft: "#d6d6d6"
  noir-ink: "#f2f2f2"
typography:
  body:
    fontFamily: "ui-sans-serif, system-ui, -apple-system, 'Segoe UI', sans-serif"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.6
  index-item:
    fontFamily: "ui-sans-serif, system-ui, -apple-system, 'Segoe UI', sans-serif"
    fontSize: "0.8125rem"
    lineHeight: 1.35
  margin-note:
    fontFamily: "ui-sans-serif, system-ui, -apple-system, 'Segoe UI', sans-serif"
    fontSize: "0.75rem"
    lineHeight: 1.45
  chip:
    fontFamily: "ui-sans-serif, system-ui, -apple-system, 'Segoe UI', sans-serif"
    fontSize: "0.6875rem"
    lineHeight: 1
  file-path:
    fontFamily: "ui-monospace, 'SF Mono', SFMono-Regular, Menlo, monospace"
    fontSize: "0.8125rem"
rounded:
  chip: "3px"
  card: "8px"
spacing:
  card-pad: "clamp(1.5rem, 3.2vw, 2.75rem)"
  page-gap: "1rem"
  index-width: "15.5rem"
  card-width: "46rem"
components:
  card:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    rounded: "{rounded.card}"
    padding: "{spacing.card-pad}"
  chip-gate-ens:
    backgroundColor: "{colors.gate-ens-blue}"
    textColor: "{colors.paper}"
    rounded: "{rounded.chip}"
    padding: "0.28rem 0.45rem"
  chip-gate-dao:
    backgroundColor: "{colors.gate-dao-green}"
    textColor: "{colors.paper}"
    rounded: "{rounded.chip}"
    padding: "0.28rem 0.45rem"
  chip-gate-ethereum:
    backgroundColor: "{colors.gate-ethereum}"
    textColor: "{colors.paper}"
    rounded: "{rounded.chip}"
    padding: "0.28rem 0.45rem"
  chip-gate-multi:
    backgroundColor: "{colors.gate-multi-brown}"
    textColor: "{colors.paper}"
    rounded: "{rounded.chip}"
    padding: "0.28rem 0.45rem"
  chip-gate-other:
    backgroundColor: "{colors.gate-other-gray}"
    textColor: "{colors.paper}"
    rounded: "{rounded.chip}"
    padding: "0.28rem 0.45rem"
  chip-plain:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.slate}"
    padding: "0.28rem 0.45rem"
---

# Design System: PQ Atlas

## Overview

**Creative North Star: "The Field Ledger"**

A plain reference book for people who must trust the numbers. The page is a ledger: ruled tables, one serious sans, a card per topic, an index bound to the card's edge like a spine. Nothing decorates. Every mark on a card says something about the code on it.

The mood is sober, exact and quiet. Gray carries nearly all of the page. Color is spent in one place: the gate chips that name the party who has to act. The reader should be able to scan down a file table and see, from color alone, whether ENS can move or must wait.

It rejects the look of a dashboard (no KPI tiles, gradients or icon rows), of marketing pages, and of process screens. A reader page shows content only: no process labels, no nudges, no review chrome.

**Key Characteristics:**
- Cards on a gray desk; the index is the binding and always ends where the card ends.
- One sans family for text, one monospace family for file paths.
- Color means who acts; everything else is gray.
- Every chip in a column has the same width and height.
- Everything is left-aligned except the words inside chips.
- Light and a true-black "noir" theme, switched by one bulb button.

## Colors

A cool-gray paper palette with five reserved gate colors and one stamp red.

### Neutral
- **Desk** (#e9edee): the page background behind the card and index.
- **Paper** (#f4f6f7): the card surface and chip text on dark gates.
- **Rule** (#cfd6d8): card border, table rules, index guide line.
- **Slate** (#4e575a): secondary text, index items, margin notes.
- **Ink** (#14191b): body and headings. **Ink Soft** (#1c2123) for strong text.
- **Edge** (#7f888b): input and control borders.
- **Search Hit** (#fbefc4): highlight for search matches.

### Gate colors (the only bright color on a card)
- **ENS Blue** (#0080BC): ENS maintainers, ENS multisig, service operator. ENS acts.
- **DAO Green** (#007C23): ENS DAO. ENS acts.
- **Ethereum** (#011A25): Ethereum. ENS waits.
- **Multi Brown** (#674D49): several outside parties. ENS waits.
- **Other Gray** (#4A5C63): any other outside party. ENS waits.

### Signal
- **Stamp Red** (#a03d33): the "Broken by a CRQC" stamp, the square tick in the index, the left rule on margin notes. Nothing else.

### Noir theme
Black desk (#000000), near-black card (#121212), raised (#1c1c1c), rule (#2b2b2b), muted (#5a5a5a), text (#a0a0a0 secondary, #f2f2f2 primary). Gate chips keep their light-theme fills; the Ethereum chip gets a light outline so it does not vanish on black.

### Named Rules
**The Who-Acts Rule.** Bright color means ENS can act; dark color means ENS waits. A chip color never means status, severity or priority.
**The Gray Default Rule.** If a mark is not a gate chip or the stamp, it is gray.

## Typography

**Text font:** the system sans stack (ui-sans-serif, system-ui, -apple-system, Segoe UI). **Path font:** the system monospace stack, for file paths only. No web fonts are loaded.

### Hierarchy
- **Card title** (system sans, strong, large): the topic name. The only large type on the page.
- **Body** (400, 1rem, line-height 1.6): card text, one column at 46rem.
- **Index item** (0.8125rem, line-height 1.35): card names in the index, wrapped at camel-case and dot joints with `<wbr>`.
- **Margin note** (0.75rem, line-height 1.45): footnotes shown beside the card on wide screens, below the paragraph on narrow ones.
- **Chip** (0.6875rem, line-height 1): labels in the table, centered inside the chip.
- **File path** (monospace, 0.8125rem): directory part in a lighter tone, file name darker; breaks only at `/`, `_` and camel-case joints.

Section labels sit left of their paragraph in small uppercase gray; column titles in the file table are left-aligned.

## Layout

A two-column grid: a **15.5rem index** and a **card at most 46rem wide**, 1rem apart, centered. At 80rem and wider the grid becomes three columns so margin notes can sit to the right of the card (left: card edge + 4.25rem, 14.5rem wide); notes that would overlap are pushed down with a 16px gap. Card padding is `clamp(1.5rem, 3.2vw, 2.75rem)`.

Breakpoints in use: 1400px (margin notes move inline), 900px (index stacks above the card), 760px, and 600px (the file table becomes a stack: path on top, chips in one line under it).

### Named Rules
**The Binding Rule.** The index is exactly as tall as the card. Its list scrolls inside; it never runs past the card's bottom edge.

## Elevation & Depth

Flat with one soft lift: the card carries a three-layer shadow (`0 1px 1px rgb(16 35 67 / .04), 0 4px 8px -2px rgb(16 35 67 / .07), 0 16px 32px -12px rgb(16 35 67 / .14)`); popups use `0 4px 18px rgba(0,0,0,.08)`. Nothing else casts a shadow. In noir, depth comes from tone (#000 desk, #121212 card), not shadow.

## Shapes

Gentle: the card has an 8px radius and a 1px rule border; chips have a 3px radius. Index items have no box. The map of cards at the foot is a row of small squares. Gate chips are filled; other chips have no outline and no fill.

## Components

### Card
The page of the book: paper surface, 1px rule border, 8px radius. Holds a title, a stamp at the top right, labeled paragraphs, and the file table. Prev/next links are not shown; arrow keys move between cards.

### Condition stamp
"Broken by a CRQC": stamp red, outlined, small, top right of the card. It appears only on cards that describe code a quantum computer breaks.

### File table
Rows are a file path plus three fields: exposure, update path and gate. Plain fields are text with no box. The gate is the only chip. Chip columns have one width; the words inside are centered; column titles stay left. A red square tick marks files that need new cryptography. "Show more files" opens the rest of the list.

### Gate chip
Filled, white text, 3px radius, 0.6875rem. ENS Blue, DAO Green, Ethereum, Multi Brown or Other Gray. "no gate" is lowercase plain text, not a chip.

### Index (the binding)
Sticky list of layers and cards, one line of text per card with a small left tick: a red square for cards that carry the stamp. The search icon and the theme bulb sit together at the top right of the index header. Search opens an input under the header.

### Progress bar
A 2px line fixed at the very top of the window, ink-colored, filled left to right as the reader scrolls through the current card. It restarts on each card.

### Theme bulb
One light-bulb icon button beside the search icon (18px, 1.75px stroke, round caps). Switches between light and noir; the first visit follows the system setting; the choice is remembered.

## Do's and Don'ts

### Do:
- **Do** keep every column of chips the same width and height.
- **Do** left-align everything except the words inside chips.
- **Do** spend color only on gate chips and the stamp (#a03d33).
- **Do** make the index exactly the card's height, with its own scroll.
- **Do** break long paths at `/`, `_` and camel-case joints, never in the middle of a word.
- **Do** write chip and field labels in lowercase plain words ("no gate", "wallet upgrade").
- **Do** keep reader pages to content only.

### Don't:
- **Don't** center column titles.
- **Don't** add prev/next links, "Card N of M" strips, layer-name strips or process labels to a card.
- **Don't** outline plain fields or give them a fill.
- **Don't** use gate colors for anything but a gate.
- **Don't** add a settings panel; the only control is the theme bulb.
- **Don't** add shadows, gradients or icons beyond the search icon and the bulb.
