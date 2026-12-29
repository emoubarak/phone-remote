<div align="center">

# phone-remote

**Control any Android phone directly from a browser tab: `scrcpy` over ADB, H.264 decoded in-browser via WebCodecs, touch, keyboard, and clipboard.**

[![License: MIT](https://img.shields.io/badge/license-MIT-3a9bff)](LICENSE)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3a9bff)
![WebCodecs](https://img.shields.io/badge/video-H.264%20WebCodecs-30d158)

<p>
  <a href="#install">Quick Start</a> ·
  <a href="#requirements">Requirements</a>
</p>

</div>

---

- **Full touch, keyboard & clipboard:** taps, multi-touch, desktop keyboard, and two-way clipboard sync over a single WebSocket.
- **PIN unlock overlay:** Android blanks the PIN screen on capture; `phone-remote` renders an interactive keypad overlay so you can still unlock remotely.
- **Minimal setup:** one Python file, `websockets`, and `adb`. The `scrcpy` server binary is fetched and pushed automatically.

Runs [scrcpy](https://github.com/Genymobile/scrcpy)'s server on the phone, relays H.264 over WebSocket, and decodes natively in the browser with WebCodecs.

## Install

```sh
git clone https://github.com/mahdidaemon/phone-remote && cd phone-remote
uv sync                           # or: python3 -m venv .venv && .venv/bin/pip install websockets
mkdir -p ~/.local/bin
ln -s "$PWD/phone-remote" ~/.local/bin/phone-remote
phone-remote doctor
```

```text
$ phone-remote doctor
[ok] python: 3.14
[ok] websockets: installed
[ok] config: defaults (no file)
[ok] adb: /usr/bin/adb
[ok] tailscale: /usr/bin/tailscale
```

```sh
phone-remote install --enable     # user service on http://127.0.0.1:8460
```

`phone-remote install` alone writes the config and the unit and starts nothing. With `--tailscale` (or `tailscale = true` in the config), `install --enable` also runs `tailscale serve` on ports 8460 and 8461. `phone-remote uninstall` removes the unit it wrote.

## Requirements

- Linux, Python 3.11 or later with `websockets` (tested with Python 3.14 and websockets 17.4)
- `adb` (package `android-tools` or `adb`)
- An Android phone with USB debugging or wireless debugging (Android 11+) enabled
- A browser with `VideoDecoder` (WebCodecs)
- Optional: Tailscale, to reach the page and the phones from other machines

## Features

- Touch, drag, long press, multi-touch, wheel scroll, Ctrl+drag pinch
- Physical keyboard and on-screen keyboard input, clipboard in both directions
- Back, Home, Apps, notifications, quick settings, volume, lock, rotate, screen off
- Android hides the PIN screen from capture (it shows black). The page reads the keypad layout with `uiautomator` and draws it again on top
- Several phones: pick one from a menu, pair a new one with the wireless debugging code
- Reconnects on its own; re-enables adb over TCP port 5555 when wireless debugging comes back after a phone restart
- Installable as a web app
- Optional: embeddable in a dashboard of yours that sets its theme (`HUB_ORIGIN`)

## Use

```sh
./phone-remote                 # or `serve`, then open http://127.0.0.1:8460
./phone-remote status          # from a second terminal
./phone-remote pair 123456 --wifi IP:PORT   # code and address shown by the phone
```

The scrcpy server (version 5.0.1) is downloaded from the scrcpy GitHub releases on first connection, into `~/.local/share/phone-remote/`.

WebCodecs needs a secure context, so from another machine the page must be served over HTTPS. Use Tailscale, or your own reverse proxy and pass its address with `--public-url` (or `PHONE_REMOTE_URL`). Read "Security" first.

If the page is also reached under other host names (a second reverse proxy, a per-app Tailscale name), list them with `--allow-host` or `PHONE_REMOTE_HOSTS` (comma separated). Other names are redirected to the public address.

To show the page inside a dashboard, set `HUB_ORIGIN` to the dashboard's origin (for example `https://dash.example.com`; several are separated by spaces). Framed, the page then hides its title and install button, sends `{hub: "ready"}` to the parent and applies `{hub: "theme", theme: "light" | "dark" | null}` messages from that origin. Unset, nothing changes.

Other options: `--device`, `--wifi`, `--port`, `--fps`, `--bitrate`, `--max-size`, `--linger`, `--https-port`.

## Configuration

`~/.config/phone-remote/config.toml` (`PHONE_REMOTE_HOME` moves the folder, with `phones.json`; `PHONE_REMOTE_CONFIG` names the file). Keys: `port`, `https_port`, `fps`, `bitrate`, `max_size`, `linger`, `public_url`, `allow_host`, `hub_origin`, `tailscale`. Command line options win over environment variables, which win over the file.

## Security

- **There is no login.** Anyone who can open the page controls the phone, including its unlock screen. The server listens on 127.0.0.1 only; anything that exposes it (Tailscale, a proxy) must restrict who can reach it.
- The server rejects unknown `Host` names and cross-origin WebSockets.
- adb TCP mode (port 5555) stays on until the phone restarts. Devices on the same network can try to connect; Android still asks to authorise unknown keys.
- The scrcpy server is downloaded over HTTPS without a checksum.

### Keep wireless debugging on

Android turns wireless debugging off after a reboot or a Wi-Fi change. [`watchdog/`](watchdog/README.md) is a small optional Android app that turns it back on, for a phone dedicated to automation.

## Scope

- Owns: showing and controlling your Android phones in a web page.
- Does not: stream audio, control iPhones, or authenticate users. The server listens on 127.0.0.1 only; `install --enable --tailscale` publishes it on your tailnet.

## Data sources

External pages checked 2026-12-24.

- Screen, input, clipboard and keypad layout: your phone, through [adb](https://developer.android.com/tools/adb) and the [scrcpy](https://github.com/Genymobile/scrcpy) server.
- Phones on your tailnet (optional): `tailscale status` on this computer.
- The scrcpy server itself: downloaded from its GitHub releases on first connection. No other external data.

## Works with

- Works with Tailscale if present: `install --enable --tailscale` sets up `tailscale serve`, and phones on your tailnet are found with `tailscale status`; without it, use the page locally or put your own authenticated HTTPS proxy in front.
- Works inside a dashboard frame if `HUB_ORIGIN` is set; without it, the page stands alone.

## Tests

```sh
python3 -m unittest discover -s tests -v
```

adb is mocked: the tests cover how wireless connections are recognised, that the device loop survives an adb failure, and the `Host` check. They do not cover video, input or a real phone.

## Design choices

- **WebCodecs, no transcoding.** The phone already encodes H.264; the computer only relays packets. The cost is the HTTPS requirement and a browser with `VideoDecoder`.
- **Slow viewers drop, they do not queue.** Each page has its own bounded queue; when it fills, it is emptied and a new keyframe is requested.
- **The phone is used only while someone watches.** The session stops 30 seconds (`--linger`) after the last page closes.
- **Single file.** Server, page, icons and service worker are in `phone-remote`, so copying one file installs it. The file is long as a result.

## Known limits

- No audio
- Pattern unlock cannot be drawn on top (draw it from memory); PIN keypad detection depends on the Android lock screen layout
- Lock screen messages are recognised in English and French only
- One phone streams at a time, shared by all open pages
- `install` expects systemd

## License

MIT. The scrcpy server is a separate program (Apache 2.0), downloaded at run time and not included here.
