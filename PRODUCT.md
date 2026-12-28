# Product: phone-remote

## Surface & Mode
- Platform: web (desktop 1440, mobile 390 / touch 448, iframe in a dashboard)
- Mode: Operate (remote control: see the phone, send input, switch phones)

## Users & Job
- Primary user: a solo developer reaching an Android phone from a browser tab (home PC, phone browser on the tailnet, or a dashboard frame).
- Core job: see the phone live and act on it (tap, type, navigate, unlock, volume, clipboard) without picking up the phone.
- Day-1 experience: no phone paired shows a calm "No phone paired" screen with one Pair a phone action and a one-line USB/Wi-Fi hint; the pairing dialog walks three steps.

## Mental Model (<= 4 objects)
1. Phone screen: live H.264 canvas with touch, keyboard, clipboard and the redrawn PIN keypad.
2. Phone controls: five essentials in the bar (Unlock, Back, Home, Apps, More) plus Keyboard on touch; the rest sits in the More sheet, grouped.
3. Phones: a picker in the header when two or more are paired; Add phone opens pairing and removal.
4. Status: one pill (Connected, Connecting, Offline, No phone paired, Phone not found, Not shown here) and one overlay action when it helps.

## Real Volume & Constraints (measured 2026-12-28 on the live instance)
- 2 paired phones (Galaxy A16, Pixel 8 Pro), 1 live stream shared by every open page, 13 phone controls (5 essentials + 8 in More), up to a few viewers.
- Views: mirror, pairing/removal dialog, More sheet (mobile), PIN overlay, connection/error/unsupported states, shortcuts dialog.
- Preserved capabilities: every button, shortcut, clipboard path, pairing step, phone choice, HUB_ORIGIN theme, install, fullscreen.
- Cut or folded from primary view: less-used controls fold behind More on narrow screens; the shortcuts legend folds into one dialog; FPS stays a quiet desktop-only readout.

## Surfaces
- Standalone and iframe (`in-hub`: the dashboard owns the frame and theme; brand and install hide).
- Touch: 44 px targets, bottom bar and More sheet; keyboard: arrows/Enter in the picker, Escape closes dialogs and sends Back on the phone screen, Ctrl+V pastes.
- Themes: system light/dark plus dashboard override; neutral chrome, the phone screen is the single signature moment.
