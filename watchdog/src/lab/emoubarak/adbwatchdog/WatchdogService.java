package lab.emoubarak.adbwatchdog;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.Service;
import android.content.ContentResolver;
import android.content.Context;
import android.content.Intent;
import android.content.pm.ServiceInfo;
import android.database.ContentObserver;
import android.net.ConnectivityManager;
import android.net.Network;
import android.net.NetworkCapabilities;
import android.net.NetworkRequest;
import android.os.Handler;
import android.os.IBinder;
import android.os.Looper;
import android.os.SystemClock;
import android.provider.Settings;
import android.util.Log;

import java.util.ArrayDeque;

/**
 * Sets adb_wifi_enabled back to 1 when it drops to 0 (reboot, Wi-Fi loss), only while Wi-Fi is up: Android turns
 * wireless debugging off when the network changes, and a 1 written without Wi-Fi would be reset to 0. Wi-Fi is
 * followed with a TRANSPORT_WIFI request: with an always-on VPN the default network is the VPN and says nothing
 * about Wi-Fi.
 */
public class WatchdogService extends Service {
    private static final String TAG = "AdbWatchdog";
    private static final String KEY = "adb_wifi_enabled";
    private static final int MAX_WRITES = 12;             // per window: never fight the system in a loop
    private static final long WINDOW_MS = 10 * 60_000L;
    private static final long WIFI_SETTLE_MS = 12_000L;   // lets the system recognise the network
    private static final long CHANGE_DELAY_MS = 3_000L;
    private static final long PERIODIC_MS = 60_000L;

    private Handler handler;
    private ContentResolver resolver;
    private int wifiNetworks = 0;
    private boolean started = false;
    private int fails = 0;
    private long lastWrite = 0;
    private final ArrayDeque<Long> writes = new ArrayDeque<>();

    private final Runnable check = this::check;

    @Override
    public void onCreate() {
        super.onCreate();
        handler = new Handler(Looper.getMainLooper());
        resolver = getContentResolver();
    }

    @Override
    public int onStartCommand(Intent intent, int flags, int startId) {
        startAsForeground();
        if (!started) {
            started = true;
            Log.i(TAG, "start, " + KEY + "=" + current());
            resolver.registerContentObserver(Settings.Global.getUriFor(KEY), false, new ContentObserver(handler) {
                @Override
                public void onChange(boolean selfChange) {
                    Log.i(TAG, KEY + " -> " + current());
                    schedule(CHANGE_DELAY_MS);
                }
            });
            ConnectivityManager cm = getSystemService(ConnectivityManager.class);
            NetworkRequest wifi = new NetworkRequest.Builder()
                    .addTransportType(NetworkCapabilities.TRANSPORT_WIFI).build();
            cm.registerNetworkCallback(wifi, new ConnectivityManager.NetworkCallback() {
                @Override
                public void onAvailable(Network network) {
                    wifiNetworks++;
                    fails = 0;
                    lastWrite = 0;
                    Log.i(TAG, "Wi-Fi available (" + wifiNetworks + ")");
                    schedule(WIFI_SETTLE_MS);
                }

                @Override
                public void onLost(Network network) {
                    wifiNetworks = Math.max(0, wifiNetworks - 1);
                    Log.i(TAG, "Wi-Fi lost (" + wifiNetworks + ")");
                }
            }, handler);
            schedule(2_000L);
        }
        return START_STICKY;
    }

    private void startAsForeground() {
        NotificationManager nm = getSystemService(NotificationManager.class);
        nm.createNotificationChannel(new NotificationChannel("watchdog", "Watchdog", NotificationManager.IMPORTANCE_MIN));
        Notification n = new Notification.Builder(this, "watchdog")
                .setSmallIcon(android.R.drawable.ic_lock_idle_lock)
                .setContentTitle("Wireless debugging kept on")
                .build();
        startForeground(1, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_SPECIAL_USE);
    }

    private int current() {
        return Settings.Global.getInt(resolver, KEY, 0);
    }

    private void schedule(long delayMs) {
        handler.removeCallbacks(check);
        handler.postDelayed(check, delayMs);
    }

    /** Wait before the next write after n failures in a row: 3 s, 12 s, 48 s, 3 min, then 5 min. */
    private static long backoff(int failures) {
        return Math.min(300_000L, 3_000L << Math.min(2 * failures, 20));
    }

    private void check() {
        long now = SystemClock.elapsedRealtime();
        if (current() == 1) {
            fails = 0;
            schedule(PERIODIC_MS);
            return;
        }
        if (wifiNetworks == 0) {
            Log.i(TAG, KEY + "=0 but no Wi-Fi: waiting for the network");
            schedule(PERIODIC_MS);
            return;
        }
        // An access point never approved (another BSSID of the router) makes the system reset the setting to 0:
        // space the tries out, the phone often ends up on the approved one.
        long wait = lastWrite == 0 ? 0 : lastWrite + backoff(fails) - now;
        if (wait > 0) {
            schedule(wait);
            return;
        }
        while (!writes.isEmpty() && now - writes.peekFirst() > WINDOW_MS) writes.pollFirst();
        if (writes.size() >= MAX_WRITES) {
            Log.w(TAG, "too many writes in 10 min, leaving the system alone");
            schedule(PERIODIC_MS);
            return;
        }
        if (lastWrite != 0 && now - lastWrite < 120_000L) fails++; // the last write was undone
        try {
            Settings.Global.putInt(resolver, KEY, 1);
            writes.addLast(now);
            lastWrite = now;
            Log.i(TAG, KEY + " set back to 1 (try " + (fails + 1) + ", next one in at least "
                    + backoff(fails) / 1000 + " s)");
            schedule(backoff(fails));
        } catch (SecurityException e) {
            Log.e(TAG, "WRITE_SECURE_SETTINGS missing: adb shell pm grant " + getPackageName()
                    + " android.permission.WRITE_SECURE_SETTINGS", e);
            schedule(PERIODIC_MS);
        }
    }

    @Override
    public IBinder onBind(Intent intent) {
        return null;
    }
}
