---
name: phone-remote
mode: operate
colors:
  bg-rail: { light: "#f5f5f5", dark: "#050505" }
  bg-canvas: { light: "#fcfcfc", dark: "#09090b" }
  bg-surface: { light: "#f1f1f2", dark: "#121215" }
  bg-recessed: { light: "#f2f2f4", dark: "#0e0e11" }
  bg-control: { light: "rgba(9,9,11,0.06)", dark: "#1b1b1f" }
  border-hairline: { light: "rgba(9,9,11,0.08)", dark: "rgba(255,255,255,0.08)" }
  border-strong: { light: "rgba(9,9,11,0.15)", dark: "rgba(255,255,255,0.15)" }
  text-primary: { light: "#09090b", dark: "#fafafa" }
  text-secondary: { light: "#52525b", dark: "#a1a1aa" }
  text-faint: { light: "#63636e", dark: "#82828c" }
  action-primary: { light: "#09090b", dark: "#fafafa" }
  action-primary-ink: { light: "#fafafa", dark: "#09090b" }
  focus: { light: "rgba(9,9,11,0.35)", dark: "rgba(250,250,250,0.35)" }
  ok: { light: "#15803d", dark: "#22c55e" }
  warn: { light: "#b45309", dark: "#f59e0b" }
  danger: { light: "#dc2626", dark: "#ef4444" }
typography:
  body: "'Geist', -apple-system, BlinkMacSystemFont, 'Segoe UI', system-ui, sans-serif"
  mono: "'Geist Mono', ui-monospace, 'SF Mono', SFMono-Regular, Menlo, Consolas, monospace"
  weights: [400, 500, 600]
  scale: "title 17/600, dialog title 18/600, body 14/400, control 13/500, meta 12/400-500"
spacing: [4, 8, 12, 16, 20, 24]
radii:
  control: "8px"
  tool: "10px"
  panel: "14px"
  dialog: "16px"
  phone: "34px"
icons: "inline Lucide SVG sprite · 1.6px stroke · 16px · currentColor"
---

# Design System: phone-remote

## North Star
A quiet control room around a live phone: neutral chrome recedes so the real screen, the redrawn PIN keypad and the one state pill carry all the color.

## Chrome vs Moments
- **Chrome (95%)**: Harness Design System v2.1 ("Monochrome Precision", Grok Bot style) — light canvas `#fcfcfc`, surface `#f1f1f2`; dark canvas `#09090b`, surface `#121215`, hairlines 8-15 % opacity, zero decorative blue, zero shadow on dark controls, primary action solid neutral (`#fafafa` / `#09090b` dark, `#09090b` / `#fafafa` light).
- **Moment signature**: the live phone mirror with its dark bezel and the keypad overlay; clipboard and state pills only use ok/warn/danger for real state.

## Token Intent (when to use / never)
- `action-primary`: one solid neutral action per surface (Pair, Retry, Pair a phone). Secondary actions stay outlined or ghost.
- `focus`: monochrome neutral focus ring and active control indicator (zero decorative blue).
- `ok` / `warn` / `danger`: real live state only (connected, connecting/offline, error), as dot plus quiet tinted pill or text.
- `mono`: `Geist Mono` (`tabular-nums`) for FPS counters, pairing codes, addresses and technical values; never on regular labels.

## Controls & Components
- Buttons: 32 px desktop, 44 px touch, radius 8, weight 500. Phone picker is one theme-matched listbox popover (`.pick` + `#phoneMenu`) replacing the native select; arrows, Home/End, Enter/Space, Escape, Tab.
- Tool buttons: 36 px rows in the desktop panel with grouped hairlines; 56 px bottom bar and 4-column More sheet on touch; icon 16 px above a 12 px label on touch.
- Overlays and dialogs: native `<dialog>` with Escape; overlays inside the phone carry a short title, one line of body and at most two actions. Remove asks a second click in place (unpairing cannot be undone).

## References Measured (2026-12-28)
- `emoubarak/agentdesk` `DESIGN.md` and `index.html` tokens: canvas `#f5f5f6` / `#141414`, surface `#ffffff` / `#1a1a1a`, borders `rgba(20,20,20,.075)` / `rgba(255,255,255,.065)`, action `#1a1a1a` / `#f0f0f0`, fold-out picker `.pick` + `#pickMenu`.
- `openbot-hub/openbot` `packages/brand/src/tokens.css`: neutral dark canvas, raised surfaces, neutral primary.

## Non-negotiable Don'ts
- Zero raw color or font-family outside the token blocks (`:root`, `[data-theme]`, dark media block).
- Zero Unicode glyph or emoji as a UI icon; zero native `<select>` or visible file input.
- Zero uppercase + tracked eyebrows, zero weight 800/900, zero em-dash in UI copy, no "A · B · C" chains as design.
- Zero card-in-card, zero colored left stripe, zero shadow on dark cards.
- Nothing below 12 px; muted and faint text are calibrated to at least 4.5:1 on canvas and surface in both themes.
