# Capacitor shell (hybrid 'c') — UNVERIFIED scaffold

Goal: replace hand-written Kotlin `android/MainActivity.kt` with **Capacitor**
while keeping **Flask backend** + **plain HTML/CSS/JS** frontend (`../www`).

**Capacitor is FOSS.** But producing an APK still needs **Android SDK + Gradle +
JDK + Node**, and **is NOT verified in this environment** (Capacitor not
installed; no Android SDK in *this* box; GitHub runner used for the Kotlin
build has SDK). **No verified Capacitor APK is claimed.**

The verified **`v1.1-kotlin`** Kotlin shell remains at `../android/` as fallback;
**not removed** until a Capacitor APK is actually built + verified.

## Build (on a machine with Android SDK + Node + FOSS tooling)

```bash
cd capacitor
npm install                     # pulls @capacitor/* (check licensing; not verified)
npx cap add android             # generates android/ native project
npx cap sync android            # copies ../www into android assets
# build with Android SDK:
cd android && ./gradlew assembleDebug   # output app-debug.apk
# OR remote-server mode instead of bundling www:
#   add "server": { "url": "http://<HOST>:5000", "cleartext": true }
```

## Keep Flask backend

Capacitor only wraps the frontend. **Flask + SQLite backend stays**
(`../app.py`, `/api/...`). Frontend calls API at same origin (browser/Flask)
or `window.COCACHELLA_API_BASE` / Capacitor `server.url` when bundled.
**Multi-user booking correctness (ACID seat-lock, payments, admin, QR) is
server-side; Capacitor does not replace it.** Step 4 pending.

## Honest status

- `capacitor.config.json`, `package.json`, this README: **scaffold only**.
- `npx cap add/sync/build`, `npm install`, Android SDK build: **not run/verified**.
- No proprietary services; **Android SDK tooling not fully FOSS-verified**.
