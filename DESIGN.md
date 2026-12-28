---
name: phone-remote
mode: operate
colors:
  bg-canvas: { light: "#f5f5f6", dark: "#141414" }
  bg-surface: { light: "#ffffff", dark: "#1a1a1a" }
  bg-recessed: { light: "#f1f1f3", dark: "#181818" }
  bg-control: { light: "rgba(20,20,20,0.06)", dark: "rgba(255,255,255,0.07)" }
  border-hairline: { light: "rgba(20,20,20,0.075)", dark: "rgba(255,255,255,0.065)" }
  border-strong: { light: "rgba(20,20,20,0.13)", dark: "rgba(255,255,255,0.11)" }
  text-primary: { light: "#1c1c1e", dark: "#f2f2f2" }
  text-secondary: { light: "#5f5f64", dark: "#a3a3a7" }
  text-faint: { light: "#6c6c71", dark: "#8c8c91" }
  action-primary: { light: "#1a1a1a", dark: "#f0f0f0" }
  action-primary-ink: { light: "#ffffff", dark: "#141414" }
  accent: { light: "#0062cc", dark: "#2f8fff" }
  ok: { light: "#17703c", dark: "#4cc38a" }
  warn: { light: "#9a4d00", dark: "#e8a13d" }
  danger: { light: "#bf2a23", dark: "#ff6b63" }
typography:
  body: "-apple-system, BlinkMacSystemFont, 'SF Pro Text', 'Segoe UI', system-ui, sans-serif"
  mono: "ui-monospace, 'SF Mono', Menlo, monospace"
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
- **Chrome (95%)**: one neutral ramp per theme (light canvas `#f5f5f6`, surface `#ffffff`; dark canvas `#141414`, surface `#1a1a1a`), hairlines 6.5-13 % opacity, zero shadow on dark controls, primary action solid neutral.
- **Moment signature**: the live phone mirror with its dark bezel and the keypad overlay; clipboard and state pills only use ok/warn/danger for real state.

## Token Intent (when to use / never)
- `action-primary`: one solid action per surface (Pair, Retry, Pair a phone). Secondary actions stay outlined or ghost.
- `accent`: links, focus ring, active control or open keyboard, selected picker option. Never a wash on cards or the page.
- `ok` / `warn` / `danger`: real live state only (connected, connecting/offline, error), as dot plus quiet tinted pill or text.
- `mono`: never on regular labels; only paths or tokens if they appear.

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
