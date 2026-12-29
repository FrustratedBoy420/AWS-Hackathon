package in.miraaz.mobile;

import android.Manifest;
import android.app.Activity;
import android.app.AlertDialog;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.graphics.Bitmap;
import android.net.Uri;
import android.os.Bundle;
import android.view.View;
import android.view.ViewGroup;
import android.view.inputmethod.InputMethodManager;
import android.webkit.CookieManager;
import android.webkit.PermissionRequest;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.TextView;
import android.widget.Toast;

import java.io.BufferedInputStream;
import java.io.IOException;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public final class MainActivity extends Activity {
    private static final int MIC = 10, PICK = 11, SAVE = 12;
    private final ExecutorService worker = Executors.newSingleThreadExecutor();
    private FrameLayout root;
    private View setup, remote;
    private EditText address;
    private TextView status;
    private WebView web;
    private String origin, pendingPdf;
    private int attempt;
    private PermissionRequest mic;
    private ValueCallback<Uri[]> file;
    private boolean foreground;

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        setContentView(R.layout.home);
        root = findViewById(R.id.root);
        root.setOnApplyWindowInsetsListener((v, i) -> {
            v.setPadding(i.getSystemWindowInsetLeft(), i.getSystemWindowInsetTop(),
                    i.getSystemWindowInsetRight(), i.getSystemWindowInsetBottom());
            return i.consumeSystemWindowInsets();
        });
        setup = findViewById(R.id.setup);
        status = findViewById(R.id.status);
        remote = findViewById(R.id.remote);
        address = findViewById(R.id.address);
        address.setText(getPreferences(MODE_PRIVATE).getString("server", ""));
        findViewById(R.id.usb).setOnClickListener(v -> connect(Endpoint.USB));
        findViewById(R.id.sample).setOnClickListener(v -> {
            if (web == null) open(Endpoint.SAMPLE);
        });
        findViewById(R.id.toggle).setOnClickListener(v -> {
            boolean show = remote.getVisibility() != View.VISIBLE;
            remote.setVisibility(show ? View.VISIBLE : View.GONE);
            if (show) address.requestFocus();
        });
        findViewById(R.id.connect).setOnClickListener(v -> connect(Endpoint.https(address.getText().toString())));
        address.setOnEditorActionListener((v, action, event) -> {
            connect(Endpoint.https(address.getText().toString()));
            return true;
        });
    }

    private void message(int text) {
        status.setVisibility(text == 0 ? View.GONE : View.VISIBLE);
        status.setText(text == 0 ? "" : getString(text));
        if (text != 0) status.post(() -> status.requestRectangleOnScreen(
                new android.graphics.Rect(0, 0, status.getWidth(), status.getHeight())));
    }

    private static HttpURLConnection request(String url) throws IOException {
        HttpURLConnection connection = (HttpURLConnection) new URL(url).openConnection();
        connection.setInstanceFollowRedirects(false);
        connection.setUseCaches(false);
        connection.setConnectTimeout(5000);
        connection.setReadTimeout(6000);
        return connection;
    }

    private int errorFor(String base) {
        return Endpoint.USB.equals(base) ? R.string.offline : R.string.unavailable;
    }

    private void connect(String base) {
        int id = ++attempt;
        if (base == null) {
            message(R.string.invalid);
            return;
        }
        getSystemService(InputMethodManager.class).hideSoftInputFromWindow(address.getWindowToken(), 0);
        message(R.string.checking);
        worker.execute(() -> {
            boolean ready = false;
            try {
                HttpURLConnection c = request(base + "/readyz");
                try { ready = c.getResponseCode() == 204; } finally { c.disconnect(); }
            } catch (IOException ignored) { /* Show a retryable connection error below. */ }
            final boolean ok = ready;
            runOnUiThread(() -> {
                if (id != attempt || isDestroyed() || isFinishing()) return;
                if (ok) open(base);
                else message(errorFor(base));
            });
        });
    }

    private void rendererFailed(String base) {
        if (isFinishing() || isDestroyed()) return;
        disconnect();
        message(R.string.webview_error);
        if (Endpoint.SAMPLE.equals(base)) return;
        // No cookies, recording or session identifier are handed to another app.
        new AlertDialog.Builder(this).setTitle(R.string.browser)
                .setMessage(getString(R.string.webview_error) + "\n\n" + base)
                .setNegativeButton(android.R.string.cancel, null)
                .setPositiveButton(R.string.browser, (dialog, which) -> {
                    Intent browser = new Intent(Intent.ACTION_VIEW, Uri.parse(base + "/#miraaz-android"))
                            .addCategory(Intent.CATEGORY_BROWSABLE);
                    try { startActivity(browser); }
                    catch (ActivityNotFoundException e) { message(R.string.no_browser); }
                }).show();
    }

    private void open(String base) {
        ++attempt;
        message(0);
        origin = base;
        boolean sample = Endpoint.SAMPLE.equals(base);
        if (!sample && !Endpoint.USB.equals(base))
            getPreferences(MODE_PRIVATE).edit().putString("server", base).apply();
        final WebView view;
        try { view = new WebView(this); }
        catch (RuntimeException unavailable) {
            rendererFailed(base);
            return;
        }
        web = view;
        view.setBackgroundColor(0xfffcf7ea);
        WebSettings settings = view.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        settings.setCacheMode(WebSettings.LOAD_NO_CACHE);
        settings.setUserAgentString(settings.getUserAgentString() + " MiraazAndroid/1");
        CookieManager.getInstance().setAcceptThirdPartyCookies(view, false);
        view.setWebChromeClient(new Chrome());
        view.setWebViewClient(new WebViewClient() {
            @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail detail) {
                if (v == web) {
                    // A dead renderer cannot accept callbacks or stopLoading().
                    web = null;
                    mic = null;
                    file = null;
                    root.removeView(v);
                    v.destroy();
                    rendererFailed(base);
                }
                return true;
            }

            @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
                String url = r.getUrl().toString();
                if (sample && (base + "/").equals(url)) {
                    try {
                        return new WebResourceResponse("text/html", "UTF-8", getAssets().open("sample.html"));
                    } catch (IOException ignored) { return blocked(); }
                }
                if (url.startsWith("data:") || url.startsWith("blob:")) return null;
                if (sample || !Endpoint.matches(base, url)) return blocked();
                return null;
            }

            private WebResourceResponse blocked() {
                return new WebResourceResponse("text/plain", "UTF-8", 403, "Blocked", null, null);
            }

            @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
                String url = r.getUrl().toString();
                if (v != web || !r.isForMainFrame()) return true;
                if (Endpoint.pdf(base, url) && r.hasGesture()) choosePdf(url);
                return !(base + "/").equals(url) && !url.startsWith(base + "/#");
            }

            @Override public void onPageStarted(WebView v, String url, Bitmap icon) {
                if (v == web && !Endpoint.matches(base, url)) v.stopLoading();
            }

            @Override public void onReceivedError(WebView v, WebResourceRequest r, WebResourceError error) {
                if (r.isForMainFrame()) failedPage(v, base);
            }

            @Override public void onReceivedHttpError(WebView v, WebResourceRequest r, WebResourceResponse err) {
                if (r.isForMainFrame()) failedPage(v, base);
            }
        });
        setup.setVisibility(View.GONE);
        root.addView(view, new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        view.loadUrl(base + "/");
    }

    private void failedPage(WebView v, String base) {
        root.post(() -> {
            if (v == web) {
                disconnect();
                message(errorFor(base));
            }
        });
    }

    private final class Chrome extends WebChromeClient {
        @Override public void onPermissionRequest(PermissionRequest request) {
            String[] resources = request.getResources();
            if (web == null || !foreground || mic != null || Endpoint.SAMPLE.equals(origin)
                    || !Endpoint.matches(origin, request.getOrigin().toString())
                    || !Endpoint.matches(origin, web.getUrl())
                    || resources.length != 1 || !PermissionRequest.RESOURCE_AUDIO_CAPTURE.equals(resources[0])) {
                request.deny();
                return;
            }
            mic = request;
            if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED)
                finishMic(true);
            else requestPermissions(new String[]{Manifest.permission.RECORD_AUDIO}, MIC);
        }

        @Override public void onPermissionRequestCanceled(PermissionRequest request) {
            if (mic == request) mic = null;
        }

        @Override public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> result,
                                                    FileChooserParams params) {
            if (web != v || Endpoint.SAMPLE.equals(origin) || !Endpoint.matches(origin, v.getUrl())
                    || file != null) return false;
            boolean image = false;
            for (String type : params.getAcceptTypes()) if (type.startsWith("image/")) image = true;
            Intent intent = new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE)
                    .setType(image ? "image/*" : "audio/*");
            if (!image) intent.putExtra(Intent.EXTRA_MIME_TYPES, new String[]{
                    "audio/*", "application/ogg", "video/webm", "application/octet-stream"});
            file = result;
            try { startActivityForResult(intent, PICK); }
            catch (ActivityNotFoundException e) {
                finishFile(null);
                toast(R.string.no_picker);
            }
            return true;
        }
    }

    private void finishMic(boolean allow) {
        PermissionRequest pending = mic;
        mic = null;
        if (pending == null) return;
        if (allow && web != null && Endpoint.matches(origin, pending.getOrigin().toString()))
            pending.grant(new String[]{PermissionRequest.RESOURCE_AUDIO_CAPTURE});
        else pending.deny();
    }

    @Override public void onRequestPermissionsResult(int code, String[] names, int[] grants) {
        super.onRequestPermissionsResult(code, names, grants);
        if (code == MIC) finishMic(grants.length == 1 && grants[0] == PackageManager.PERMISSION_GRANTED);
    }

    private void finishFile(Uri uri) {
        ValueCallback<Uri[]> callback = file;
        file = null;
        if (callback != null) callback.onReceiveValue(uri == null ? null : new Uri[]{uri});
    }

    private void choosePdf(String url) {
        if (pendingPdf != null) return;
        pendingPdf = url;
        Intent intent = new Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE)
                .setType("application/pdf").putExtra(Intent.EXTRA_TITLE, "Miraaz-recipe.pdf");
        try { startActivityForResult(intent, SAVE); }
        catch (ActivityNotFoundException e) {
            pendingPdf = null;
            toast(R.string.no_picker);
        }
    }

    @Override protected void onActivityResult(int code, int result, Intent data) {
        super.onActivityResult(code, result, data);
        Uri uri = (result == RESULT_OK && data != null) ? data.getData() : null;
        if (uri != null && !"content".equals(uri.getScheme())) uri = null;
        if (code == PICK) finishFile(uri);
        if (code == SAVE) {
            String link = pendingPdf;
            pendingPdf = null;
            if (uri != null && Endpoint.pdf(origin, link)) savePdf(uri, link);
        }
    }

    private void savePdf(Uri target, String link) {
        String cookie = CookieManager.getInstance().getCookie(link);
        worker.execute(() -> {
            try {
                HttpURLConnection c = request(link);
                c.setReadTimeout(60000);
                if (cookie != null) c.setRequestProperty("Cookie", cookie);
                try {
                    if (c.getResponseCode() != 200 || !"application/pdf".equals(c.getContentType()))
                        throw new IOException();
                    try (BufferedInputStream input = new BufferedInputStream(c.getInputStream());
                         OutputStream out = getContentResolver().openOutputStream(target, "w")) {
                        if (out == null) throw new IOException();
                        byte[] chunk = new byte[16384];
                        for (int count; (count = input.read(chunk)) != -1;) out.write(chunk, 0, count);
                    }
                } finally { c.disconnect(); }
                runOnUiThread(() -> toast(R.string.saved));
            } catch (IOException | SecurityException error) {
                runOnUiThread(() -> toast(R.string.failed));
            }
        });
    }

    private void toast(int text) {
        Toast.makeText(this, text, Toast.LENGTH_LONG).show();
    }

    private void disconnect() {
        ++attempt;
        finishFile(null);
        finishMic(false);
        pendingPdf = null;
        origin = null;
        if (web != null) {
            WebView old = web;
            web = null;
            root.removeView(old);
            old.stopLoading();
            old.destroy();
        }
        setup.setVisibility(View.VISIBLE);
    }

    @Override public void onBackPressed() {
        if (web == null) super.onBackPressed();
        else if (Endpoint.SAMPLE.equals(origin)) disconnect();
        else new AlertDialog.Builder(this).setTitle(R.string.close).setMessage(R.string.unfinished)
                .setNegativeButton(android.R.string.cancel, null)
                .setPositiveButton(R.string.leave, (d, which) -> disconnect()).show();
    }

    @Override protected void onResume() {
        super.onResume();
        foreground = true;
        if (web != null) web.onResume();
    }

    @Override protected void onPause() {
        foreground = false;
        if (web != null) web.onPause();
        super.onPause();
    }

    @Override protected void onDestroy() {
        disconnect();
        worker.shutdown();
        super.onDestroy();
    }
}
