# Miraaz for Android

The APK is a phone client for the Miraaz server. It includes the public sample cookbook for offline browsing. The connected screen uses the real server UI, same-origin HTTP API and WebSocket. The computer runs Whisper, Strands and Qwen and holds the cookbook. Those models are not part of the APK.

## Choose the APK

- **Miraaz-test.apk** installs on Android 8.0 or newer. Use a current Android System WebView for microphone and audio worklet support. This is a test signature. Use a separate release key under your control for distribution.
- **Miraaz-unsigned.apk** is the aligned package for signing. Android will reject an unsigned installation. Keep the same signing key across updates.

Use **Explore sample recipes** immediately, even offline. The bundled public demo is read-only apart from temporary edits. Its recipes reset when you leave. Use either connection below for real recording, imports, saved recipes and PDFs.

## Connect a phone to the laptop

1. Run the matching server build on a trusted computer. In a prepared checkout, start the server from the project root with the command below. On a fresh machine use the [installer instructions](../deploy/README.md) first. Wait for the server to finish the disposable recipe trial and start listening on port 8765.
2. Install [Android SDK Platform-Tools](https://developer.android.com/tools/releases/platform-tools) on the computer and add that directory to PATH. Enable USB debugging in Developer options on the phone. Connect a data cable and approve the displayed computer only if you trust it. Use one phone, or supply `--serial DEVICE_SERIAL`.
3. Install the signed APK on your phone, then run the second command in another terminal. Alternatively pass `--install PATH_TO_SIGNED_APK` to the connector for installation through ADB.
4. On the phone tap **Connect to laptop via USB**. Keep both terminals open. This uses ADB reverse forwarding to 127.0.0.1:8765. No router, firewall, account or public backend changes are required.
5. When you finish, save, leave the cookbook via Android Back and press Enter in the connector window. Unplug the cable and turn off USB debugging. Any app on the phone that can access the forwarded port could reach the shared cookbook during the session. Only connect a trusted phone.

| Terminal | Windows PowerShell | Linux |
|---|---|---|
| Server | `.\.venv\Scripts\python.exe -m scripts.launch --mode full` | `.venv/bin/python -m scripts.launch --mode full` |
| Phone | `.\.venv\Scripts\python.exe scripts/connect_android.py` | `.venv/bin/python scripts/connect_android.py` |

**Windows shortcuts.** On a prepared installation with the default data directory, double-click `android/Start-Windows.cmd`. When the server is ready, open `android/Connect-Windows.cmd`. The connector also recognizes Android Studio’s usual platform-tools location or a platform-tools folder extracted next to the shortcuts. The APK must already be installed. For custom storage use the terminal commands above with your usual data path.

If a busy CPU causes repeated agent timeouts, test a smaller thread count. In PowerShell run `$env:LLAMA_ARG_THREADS = "2"` before the server command. In Bash prefix the server command with `LLAMA_ARG_THREADS=2`. Measure on the target machine. This helped on the four-CPU Linux test host while it was also emulating Android.

For a previously installed laptop, update the checkout to the mobile release before starting. Keep your original `--data` setting for existing recipes. The matching web files add the Android PDF handoff and explain storage on the connected computer. Older server pages can show inaccurate device labels or use browser-only downloads.

If you already have a running server, only the phone terminal is needed. The connector requires a ready service with the normal Miraaz response headers. It refuses to replace a pre-existing mapping. Inspect `adb reverse --list` if the port is occupied. The direct equivalent for manual operation is `adb reverse tcp:8765 tcp:8765` followed by `adb reverse --remove tcp:8765` when finished.

## If Android System WebView stops

Update Android System WebView and reopen Miraaz. If the renderer stops during a connected session, the app offers **Open in browser** for the same server. This starts a new page and keeps downloads in the browser. Check your recipe book for any incomplete drafts. An interrupted recording cannot be resumed automatically. For USB you can also open <http://127.0.0.1:8765/#miraaz-android> on the phone while the connector is running. The offline sample requires a working WebView.

## Private HTTPS

Use **Use a private HTTPS server** only with a trusted, already deployed Miraaz service. Enter the HTTPS origin without a path or credentials. Anyone running that server can see the cookbook and processed recordings. The client requires a valid certificate and a direct 204 response to GET /readyz. The web root, protected API, session cookie and /ws WebSocket must work together at that same origin. The app does not disable certificate checks or supply an AWS login.

The public CloudFront sample has no such backend. The stock backend is loopback-only. The [private AWS pilot](../deploy/aws/README.md) can use the USB connection through the operator’s local Session Manager tunnel on 8765. Use a cloud-marked server package for this case. Do not publish the household API or expose the model port.

## Phone acceptance

- **Record a recipe** opens the live microphone option. Grant audio permission only when ready. Try pause, resume and stop with permissioned speech. Review the transcript and held phrases before saving.
- **Import a recording** opens the Android document picker. Choose a voice note, select the spoken language and choose whether to keep the voice clips. See [recording limits](../docs/RECORDINGS.md).
- Save and reopen a recipe. Try **Download PDF** and choose a destination in the Android file picker. Exported files persist independently of the cookbook.
- Disconnect the USB cable and confirm the next connection reports the unavailable server. Reconnect and check the recipe book for unfinished drafts. A sample replay does not test microphone quality.

## Build and sign

Use Linux, Bash, Git, a modular JDK 17 or 21, Android SDK platform 35, build-tools 35.0.0 and `ANDROID_HOME`. Build from the repository root. The build checks the exact digest of the single sample page from the project's `miraaz-demo` branch, fetching that branch if missing. No third-party app libraries or embedded secrets are needed.

~~~bash
android/build.sh
tools="$ANDROID_HOME/build-tools/35.0.0"
"$tools/apksigner" sign --ks "$RELEASE_KEYSTORE" \
  --out android/out/Miraaz-signed.apk android/out/Miraaz-unsigned.apk
"$tools/apksigner" verify --verbose android/out/Miraaz-signed.apk
"$tools/zipalign" -c 4 android/out/Miraaz-signed.apk
~~~

Keep the keystore outside Git. Never share the signing key with the APK. Run the origin and download-routing checks with a JDK.

~~~bash
classes=$(mktemp -d)
javac -d "$classes" android/src/in/miraaz/mobile/Endpoint.java android/tests/EndpointTest.java
java -ea -cp "$classes" in.miraaz.mobile.EndpointTest
~~~
