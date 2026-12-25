# adb watchdog

A small Android app (12 KB, no internet permission) that keeps **wireless debugging** on, so that phone-remote can
still reach a phone after a reboot or a Wi-Fi change. Optional: phone-remote works without it.

Android turns wireless debugging off when the phone restarts and when Wi-Fi drops or changes, and does not turn it
back on. The app watches `adb_wifi_enabled` and sets it back to 1 while Wi-Fi is up. If the system resets it at once,
the tries are spaced out (3 s, 12 s, 48 s, 3 min, 5 min), with at most 12 writes per 10 minutes.

## Install

Needs the Android SDK (`ANDROID_HOME`, build tools and one platform), a JDK and `zip`. No Gradle.

```sh
./build.sh
adb install -r build/adb-watchdog.apk
adb shell pm grant lab.emoubarak.adbwatchdog android.permission.WRITE_SECURE_SETTINGS
adb shell am start -n lab.emoubarak.adbwatchdog/.MainActivity        # once: Android then lets it start at boot
adb shell cmd deviceidle whitelist +lab.emoubarak.adbwatchdog        # Samsung freezes background apps
adb shell cmd appops set lab.emoubarak.adbwatchdog RUN_ANY_IN_BACKGROUND allow
adb shell settings put global adb_allowed_connection_time 0          # adb keys do not expire after 7 days
```

The signing key is created on the first build in `../instance/watchdog-secrets/`, which git ignores (`WATCHDOG_KEYS`
moves it). Keep it: without the same key an update needs an uninstall first.

Read what it does with `adb shell logcat -s AdbWatchdog`.

## Approve each access point once

Android approves wireless debugging per access point (BSSID), not per network name. A router with a 2.4 GHz and a
5 GHz radio counts as two: choose "Always allow" once on each.

## Turn it off

It would turn wireless debugging back on, so stop it first: `adb shell pm disable-user --user 0
lab.emoubarak.adbwatchdog`. To resume: `adb shell pm enable lab.emoubarak.adbwatchdog`.

Only use it on a phone you dedicate to automation, on a network you trust: wireless debugging gives full control to
any computer the phone has approved.
