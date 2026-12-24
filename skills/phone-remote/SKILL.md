---
name: phone-remote
description: Control the user's Android phones from a web page on Linux (screen, touch, keyboard, clipboard) over adb and scrcpy. Use to install, start, diagnose or check phone-remote, or to pair a phone.
---

# phone-remote

- Is it set up: `phone-remote doctor --json`, then `phone-remote status`.
- Install: `phone-remote install` (writes config and unit), `phone-remote install --enable` (starts it);
  add `--tailscale` only if the user asks to reach it from other machines.
- Settings: `phone-remote config`, `phone-remote config --path`.
- In a terminal: `phone-remote serve`, page on http://127.0.0.1:8460.
- Pair a phone: `phone-remote pair CODE --wifi IP:PORT` (both shown by the phone).

There is no login and the page controls the phone, unlock screen included: never expose it without the user asking.
