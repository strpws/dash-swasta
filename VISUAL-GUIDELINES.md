# Visual Guidelines — Editorial Data-Story System

A reusable design system for data-journalism / scrollytelling pieces.
Editorial, trustworthy, analytical, quietly dramatic — closer to a premium
newspaper visual feature than a corporate dashboard. Inspired by Kompas.id
longform interactives.

---

## 1. Typography

Two families only. Load from Google Fonts:

```html
<link href="https://fonts.googleapis.com/css2?family=Lora:ital,wght@0,400;0,500;0,600;0,700;1,400&family=PT+Sans:wght@400;700&display=swap" rel="stylesheet">
```

| Role | Typeface | Weight | Case | Notes |
| --- | --- | --- | --- | --- |
| Kicker / keyword | PT Sans | 700 | ALL CAPS | Color = red `#c92b2c`. **letter-spacing: 0** (do NOT expand/track) |
| Main title | Lora | 700 | Title Case | Tight leading (~1.18), slight negative letter-spacing (-.01em) |
| Body text | Lora | 400 | Sentence case | line-height ~1.7 |
| Pull-quote | Lora | 500 | Sentence case | Larger, set between rules |
| Chart / infographic labels | PT Sans | 400 | — | Axis labels, captions, notes |
| Chart emphasized labels | PT Sans | 700 | — | End labels, annotations, chip values |

Font stacks:
```css
--serif: 'Lora', Georgia, serif;
--sans:  'PT Sans', -apple-system, Segoe UI, Roboto, sans-serif;
```

Responsive sizing — use `clamp()` so type scales mobile→desktop, e.g.
`font-size: clamp(1.9rem, 3.8vw, 2.9rem)` for headings.

---

## 2. Color palette

### Base
| Token | Hex | Use |
| --- | --- | --- |
| Background | `#ffffff` | Page background, always white |
| Main text | `#161616` | Body / headings (near-black, not pure black) |
| Muted text | `#5b5b5b` | Captions, axis labels, secondary notes |
| Rule / hairline | `#e3e3e3` | Thin borders, gridlines |

### Accents
| Token | Hex | Use |
| --- | --- | --- |
| Blue (primary) | `#00599A` | **Dominant data color.** Lines, primary series, PTN |
| Red (emphasis) | `#c92b2c` | Kickers + narrative highlights ONLY. Never as a data fill |
| Gold (annotation) | `#F3C727` | Sparingly — milestones, hover emphasis |
| Gold (deep) | `#C49314` | Gold used for text/lines that need contrast on white |

### Data series tones
Blue dominates; the secondary category is a warm gold-tinted neutral.
When a category subdivides, split it into two shades of the SAME hue.

| Series | Hex | Notes |
| --- | --- | --- |
| Primary category (e.g. PTN) | `#00599A` | Blue |
| Secondary category (e.g. PTS) | `#E3CA76` | Lighter gold-tinted neutral |
| Sub-category dark (e.g. PTNBH) | `#013E66` | Deep blue |
| Sub-category light (e.g. other) | `#6BA0C6` | Light blue |
| Neutral / "off" element | `#ededed` | Empty grid blocks |

CSS custom properties block:
```css
:root{
  --blue:#00599A; --red:#c92b2c; --gold:#F3C727; --gold-deep:#C49314;
  --ink:#161616; --muted:#5b5b5b; --bg:#ffffff; --rule:#e3e3e3;
}
```

**Color rules**
- Blue is the workhorse — most data lives here.
- Red is for *words*, not data: kickers and inline narrative emphasis.
- Gold is a spotlight — annotations, milestones, hover states. Use rarely.
- Differentiate categories by clearly distinct shades; subdivide a category
  by two tones of its own hue, not by introducing a new color.
- Avoid saturated dashboard palettes. Restrained > vivid.

---

## 3. Layout & rhythm

- Centered content column, `max-width` ~1180px, side padding 24px.
- Generous vertical breathing room — chapters use ~14vh top padding.
- Measure: body text capped at ~54–56ch, headings ~18–20ch.
- Thin 1px hairlines (`--rule`) for structure; a 2px solid `--ink` rule to
  open a pull-quote.
- Hierarchy through space and weight, not boxes and shadows.

---

## 4. Scrollytelling pattern

- **Sticky graphic + scrolling text steps.** One unified technique:
  ```
  .scrolly__graphic { position:sticky; top:0; height:100vh; }
  .scrolly__steps   { margin-top:-100vh; }   /* steps overlay the graphic */
  .step             { min-height:100vh; }
  ```
- Desktop: step cards float to one side (graphic visible beside them).
  Mobile: cards centered, translucent, overlaying the graphic.
- Step cards: translucent white (`rgba(255,255,255,.93)`), `backdrop-filter:
  blur(3px)`, 1px hairline border, 3px red left-border accent, soft shadow.
- Inactive cards dimmed to ~0.32 opacity + slight translate; active card
  fades to full opacity. The reader's focus is always one card.
- Library: [Scrollama](https://github.com/russellsamora/scrollama) for step
  detection (`offset: 0.62`). [D3](https://d3js.org/) for charts.

---

## 5. Visualization styling

- **Square-grid ("student blocks")**: dense grid of small squares, one
  square = one unit (e.g. 1,000 people). Blocks fade + scale in (staggered
  `transition-delay`) for a progressive "assemble" feel.
- **Line charts**: 3px rounded strokes, thin `--rule` gridlines, dashed
  reference lines in mid-grey, small dots on data points, bold end-labels.
  Start value axes at 0 when area-under-curve carries meaning.
- **Morph / transition**: crossfade between views (opacity + subtle scale
  .99→1). Smooth, premium, restrained — never flashy.
- **Number count-ups**: animate values with an ease-out cubic, ~1s, format
  with locale separators (`toLocaleString('id-ID')` → `1.448.993`).
- Hover/transition states: subtle, slow (.4–.7s eases), never bouncy.

---

## 6. Motion

- Easing: `cubic-bezier(.22,.61,.36,1)` (ease-out) for entrances;
  `d3.easeCubicInOut` for path draws.
- Durations: 0.4–0.7s for UI transitions, 1–1.5s for chart draws.
- Staggered delays for grids/series, capped (~600ms total spread).
- Always respect `@media (prefers-reduced-motion: reduce)` — drop
  transitions, jump count-ups straight to final values.

---

## 7. Accessibility

- Text near-black on white; muted grey only for secondary text.
- Decorative graphics get descriptive `role="img"` + `aria-label`.
- Always include the underlying data as an accessible `<table>`.
- Label everything; never rely on color alone — pair with text/legend.

---

## 8. Tone of voice

Elegant, analytical, quietly dramatic. Visually striking but restrained.
Let the data and typography carry the drama; color and motion stay minimal
and deliberate. The result should feel like an interactive newspaper
graphic, not a startup dashboard.
