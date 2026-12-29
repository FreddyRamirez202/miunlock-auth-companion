package com.miunlockng.companion;

import android.app.Activity;
import android.content.ClipData;
import android.content.ClipDescription;
import android.content.ClipboardManager;
import android.content.Context;
import android.graphics.Bitmap;
import android.net.http.SslError;
import android.os.Build;
import android.os.Bundle;
import android.os.PersistableBundle;
import android.view.View;
import android.view.WindowManager;
import android.webkit.CookieManager;
import android.webkit.SslErrorHandler;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebStorage;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Button;
import android.widget.ProgressBar;
import android.widget.TextView;
import android.widget.Toast;

import java.io.ByteArrayInputStream;
import java.util.Collections;

/**
 * Hardened single-activity companion for official Xiaomi authentication and phone binding.
 *
 * <p>Security invariants:
 * <ul>
 *   <li>{@link WindowManager.LayoutParams#FLAG_SECURE} blocks screenshots and screen recording.</li>
 *   <li>Strict HTTPS allowlist enforced for both top-level navigation and subresources.</li>
 *   <li>TLS errors are unconditionally cancelled (never bypassed).</li>
 *   <li>No persistent storage of credentials; session data is wiped on clear and destroy.</li>
 *   <li>Zero {@code android.util.Log} calls to guarantee tokens/cookies never reach logcat.</li>
 * </ul>
 */
public class MainActivity extends Activity {

    private static final String URL_SERVICE_LOGIN =
            "https://account.xiaomi.com/pass/serviceLogin?sid=unlockApi&json=false&passive=true&hidden=false&checkSafePhone=true";
    private static final String URL_SECURITY_HOME =
            "https://account.xiaomi.com/pass/auth/security/home";
    private static final String XIAOMI_PASS_ORIGIN =
            "https://account.xiaomi.com/pass/serviceLogin";

    private ProgressBar progressBar;
    private WebView webView;
    private View sessionOverlay;
    private TextView txtSessionSubtitle;
    private Button btnReturnSession;

    private SessionExtractor.SessionData currentSession;
    private boolean overlayVisible = false;
    private boolean isDestroying = false;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        // Protect credentials and session state from screenshots and screen recorders
        getWindow().setFlags(
                WindowManager.LayoutParams.FLAG_SECURE,
                WindowManager.LayoutParams.FLAG_SECURE
        );

        setContentView(R.layout.activity_main);

        progressBar = findViewById(R.id.progress_bar);
        webView = findViewById(R.id.webview);
        sessionOverlay = findViewById(R.id.session_overlay);
        txtSessionSubtitle = findViewById(R.id.txt_session_subtitle);
        btnReturnSession = findViewById(R.id.btn_return_session);

        Button btnCopySession = findViewById(R.id.btn_copy_session);
        Button btnBindPhone = findViewById(R.id.btn_bind_phone);
        Button btnClearSession = findViewById(R.id.btn_clear_session);

        configureHardenedWebView(webView);

        btnCopySession.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                copySessionToClipboard();
            }
        });

        btnBindPhone.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                overlayVisible = false;
                updateSessionUi();
                loadOfficialUrl(URL_SECURITY_HOME);
            }
        });

        btnClearSession.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                clearSession(true);
            }
        });

        btnReturnSession.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                if (currentSession != null) {
                    overlayVisible = true;
                    updateSessionUi();
                }
            }
        });

        // Clear any stale cookies on cold start so Xiaomi always prompts fresh login + checkSafePhone=true
        CookieManager startupCookieManager = CookieManager.getInstance();
        startupCookieManager.removeAllCookies(null);
        startupCookieManager.flush();

        updateSessionUi();
        loadOfficialUrl(URL_SERVICE_LOGIN);
    }

    @SuppressWarnings("deprecation")
    private void configureHardenedWebView(WebView view) {
        WebSettings settings = view.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        settings.setAllowFileAccessFromFileURLs(false);
        settings.setAllowUniversalAccessFromFileURLs(false);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        settings.setSavePassword(false);
        settings.setSaveFormData(false);
        settings.setSupportMultipleWindows(false);
        settings.setJavaScriptCanOpenWindowsAutomatically(false);
        settings.setGeolocationEnabled(false);
        settings.setDatabaseEnabled(false);

        // Strip WebView token so Google OAuth (accounts.google.com) does not return 403 disallowed_useragent
        String defaultUa = settings.getUserAgentString();
        if (defaultUa != null) {
            String sanitizedUa = defaultUa
                    .replace("; wv)", ")")
                    .replace("Version/4.0 ", "");
            settings.setUserAgentString(sanitizedUa);
        }

        CookieManager cookieManager = CookieManager.getInstance();
        cookieManager.setAcceptCookie(true);
        // Required for Google OAuth + Xiaomi STS + reCAPTCHA iframes to complete login/SMS challenges cleanly
        cookieManager.setAcceptThirdPartyCookies(view, true);

        view.setWebChromeClient(new WebChromeClient() {
            @Override
            public void onProgressChanged(WebView view, int newProgress) {
                if (progressBar == null) {
                    return;
                }
                if (newProgress >= 100 || overlayVisible) {
                    progressBar.setVisibility(View.GONE);
                } else {
                    progressBar.setVisibility(View.VISIBLE);
                    progressBar.setProgress(newProgress);
                }
            }
        });

        view.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                String url = (request != null && request.getUrl() != null)
                        ? request.getUrl().toString()
                        : null;
                if (SecurityPolicy.isUnlockStsCallbackUrl(url)) {
                    handleUnlockStsCallback(view, url);
                    return true;
                }
                if (!SecurityPolicy.isAllowedNavigationUrl(url)) {
                    if (!isDestroying) {
                        showShortToast(R.string.toast_url_blocked);
                    }
                    return true;
                }
                return false;
            }

            @Override
            public void onPageStarted(WebView view, String url, Bitmap favicon) {
                if (SecurityPolicy.isUnlockStsCallbackUrl(url)) {
                    view.stopLoading();
                    handleUnlockStsCallback(view, url);
                    return;
                }
                super.onPageStarted(view, url, favicon);
            }

            @Override
            public WebResourceResponse shouldInterceptRequest(final WebView view, WebResourceRequest request) {
                final String url = (request != null && request.getUrl() != null)
                        ? request.getUrl().toString()
                        : null;
                boolean isMainFrame = request != null && request.isForMainFrame();

                if (isMainFrame && SecurityPolicy.isUnlockStsCallbackUrl(url)) {
                    runOnUiThread(new Runnable() {
                        @Override
                        public void run() {
                            handleUnlockStsCallback(view, url);
                        }
                    });
                    return new WebResourceResponse(
                            "text/html",
                            "UTF-8",
                            200,
                            "OK",
                            Collections.<String, String>emptyMap(),
                            new ByteArrayInputStream(new byte[0])
                    );
                }

                boolean allowed;
                if (isMainFrame) {
                    allowed = SecurityPolicy.isAllowedNavigationUrl(url);
                } else {
                    allowed = (url != null && url.regionMatches(true, 0, "data:image/", 0, 11))
                            || SecurityPolicy.isAllowedSubresourceUrl(url);
                }
                if (!allowed) {
                    return new WebResourceResponse(
                            "text/plain",
                            "UTF-8",
                            403,
                            "Forbidden",
                            Collections.<String, String>emptyMap(),
                            new ByteArrayInputStream(new byte[0])
                    );
                }
                return super.shouldInterceptRequest(view, request);
            }

            @Override
            public void onReceivedError(WebView view, WebResourceRequest request, WebResourceError error) {
                if (isDestroying || request == null || !request.isForMainFrame()) {
                    return;
                }
                String url = (request.getUrl() != null) ? request.getUrl().toString() : null;
                if (SecurityPolicy.isUnlockStsCallbackUrl(url)) {
                    handleUnlockStsCallback(view, url);
                    return;
                }
                super.onReceivedError(view, request, error);
            }

            @Override
            public void onReceivedHttpError(WebView view, WebResourceRequest request, WebResourceResponse errorResponse) {
                if (isDestroying || request == null || !request.isForMainFrame()) {
                    return;
                }
                String url = (request.getUrl() != null) ? request.getUrl().toString() : null;
                if (SecurityPolicy.isUnlockStsCallbackUrl(url)) {
                    handleUnlockStsCallback(view, url);
                    return;
                }
                super.onReceivedHttpError(view, request, errorResponse);
            }

            @Override
            public void onReceivedSslError(WebView view, SslErrorHandler handler, SslError error) {
                // Never bypass TLS certificate errors
                handler.cancel();
                showShortToast(R.string.toast_ssl_blocked);
            }

            @Override
            public void onPageFinished(WebView view, String url) {
                super.onPageFinished(view, url);
                if (SecurityPolicy.isUnlockStsCallbackUrl(url)) {
                    handleUnlockStsCallback(view, url);
                    return;
                }
                inspectSessionAfterPageLoad(view, url, false);
            }

            @Override
            public void doUpdateVisitedHistory(WebView view, String url, boolean isReload) {
                super.doUpdateVisitedHistory(view, url, isReload);
                if (SecurityPolicy.isUnlockStsCallbackUrl(url)) {
                    handleUnlockStsCallback(view, url);
                    return;
                }
                inspectSessionAfterPageLoad(view, url, false);
            }
        });
    }

    private void loadOfficialUrl(String url) {
        if (!SecurityPolicy.isAllowedNavigationUrl(url)) {
            showShortToast(R.string.toast_url_blocked);
            return;
        }
        if (webView != null) {
            webView.loadUrl(url);
        }
    }

    private void handleUnlockStsCallback(final WebView view, final String stsUrl) {
        if (isDestroying) {
            return;
        }
        if (view != null) {
            view.stopLoading();
        }
        if (progressBar != null) {
            progressBar.setVisibility(View.GONE);
        }

        CookieManager cookieManager = CookieManager.getInstance();
        cookieManager.flush();

        if (captureSessionFromCookies(stsUrl, true)) {
            return;
        }

        // If a session was already captured earlier, upgrade its region from the /sts URL and show overlay
        if (currentSession != null) {
            String detectedRegion = SessionExtractor.detectRegion(stsUrl);
            if (!"auto".equals(detectedRegion) && !detectedRegion.equals(currentSession.getRegion())) {
                currentSession = new SessionExtractor.SessionData(
                        currentSession.getUserId(),
                        currentSession.getPassToken(),
                        currentSession.getDeviceId(),
                        detectedRegion
                );
            }
            overlayVisible = true;
            updateSessionUi();
            return;
        }

        // Brief retry in case CookieManager finished persisting cookies asynchronously
        if (view != null) {
            view.postDelayed(new Runnable() {
                @Override
                public void run() {
                    if (!isDestroying) {
                        captureSessionFromCookies(stsUrl, true);
                    }
                }
            }, 250);
        }
    }

    private boolean captureSessionFromCookies(String currentUrl, boolean showOverlayOnCapture) {
        CookieManager cookieManager = CookieManager.getInstance();
        String passCookies = cookieManager.getCookie(XIAOMI_PASS_ORIGIN);
        String currentCookies = (currentUrl != null
                && !XIAOMI_PASS_ORIGIN.equals(currentUrl)
                && SecurityPolicy.isAllowedNavigationUrl(currentUrl))
                ? cookieManager.getCookie(currentUrl)
                : null;
        String mergedCookies = mergeCookieHeaders(currentCookies, passCookies);
        SessionExtractor.SessionData extracted =
                SessionExtractor.extractFromCookieHeader(mergedCookies, currentUrl);

        if (extracted != null) {
            updateCurrentSession(extracted, showOverlayOnCapture);
            return true;
        }
        return false;
    }

    private void inspectSessionAfterPageLoad(WebView view, final String currentUrl, final boolean showOverlayOnCapture) {
        if (captureSessionFromCookies(currentUrl, showOverlayOnCapture)) {
            return;
        }

        // Fallback: if serviceLogin rendered raw JSON directly in the page body, parse in memory
        if (currentUrl != null
                && currentUrl.startsWith("https://account.xiaomi.com/pass/serviceLogin")
                && SecurityPolicy.isAllowedNavigationUrl(currentUrl)) {
            view.evaluateJavascript(
                    "(function(){ return document.body ? document.body.innerText : ''; })()",
                    new ValueCallback<String>() {
                        @Override
                        public void onReceiveValue(String value) {
                            if (isDestroying) {
                                return;
                            }
                            String decoded = unescapeJsStringResult(value);
                            SessionExtractor.SessionData jsonSession =
                                    SessionExtractor.extractFromServiceLoginJson(decoded, currentUrl);
                            if (jsonSession != null) {
                                updateCurrentSession(jsonSession, true);
                            }
                        }
                    }
            );
        }
    }

    private void updateCurrentSession(SessionExtractor.SessionData candidate, boolean showOverlay) {
        if (candidate == null) {
            return;
        }
        SessionExtractor.SessionData merged = candidate;
        if (currentSession != null
                && currentSession.getUserId().equals(candidate.getUserId())
                && !"auto".equals(currentSession.getRegion())
                && "auto".equals(candidate.getRegion())) {
            String deviceId = (candidate.getDeviceId() != null)
                    ? candidate.getDeviceId()
                    : currentSession.getDeviceId();
            merged = new SessionExtractor.SessionData(
                    candidate.getUserId(),
                    candidate.getPassToken(),
                    deviceId,
                    currentSession.getRegion()
            );
        }
        currentSession = merged;
        if (showOverlay) {
            overlayVisible = true;
        }
        updateSessionUi();
    }

    private static String mergeCookieHeaders(String baseCookies, String priorityCookies) {
        boolean hasBase = baseCookies != null && !baseCookies.trim().isEmpty();
        boolean hasPriority = priorityCookies != null && !priorityCookies.trim().isEmpty();
        if (hasBase && hasPriority) {
            return baseCookies + "; " + priorityCookies;
        }
        return hasPriority ? priorityCookies : baseCookies;
    }

    private void updateSessionUi() {
        if (sessionOverlay == null || txtSessionSubtitle == null || btnReturnSession == null) {
            return;
        }
        if (currentSession == null) {
            overlayVisible = false;
            sessionOverlay.setVisibility(View.GONE);
            btnReturnSession.setVisibility(View.GONE);
            return;
        }

        String maskedId = SecurityPolicy.maskUserId(currentSession.getUserId());
        txtSessionSubtitle.setText(getString(
                R.string.session_overlay_subtitle,
                maskedId,
                currentSession.getRegion()
        ));

        if (overlayVisible) {
            sessionOverlay.setVisibility(View.VISIBLE);
            btnReturnSession.setVisibility(View.GONE);
            if (progressBar != null) {
                progressBar.setVisibility(View.GONE);
            }
        } else {
            sessionOverlay.setVisibility(View.GONE);
            btnReturnSession.setVisibility(View.VISIBLE);
        }
    }

    private void copySessionToClipboard() {
        if (currentSession == null) {
            return;
        }
        ClipboardManager clipboard =
                (ClipboardManager) getSystemService(Context.CLIPBOARD_SERVICE);
        if (clipboard == null) {
            showShortToast(R.string.toast_copy_failed);
            return;
        }

        String jsonPayload = SessionExtractor.toMiUnlockJson(currentSession);
        ClipData clip = ClipData.newPlainText("miunlock-session", jsonPayload);
        if (Build.VERSION.SDK_INT >= 33) {
            PersistableBundle extras = new PersistableBundle();
            extras.putBoolean(ClipDescription.EXTRA_IS_SENSITIVE, true);
            clip.getDescription().setExtras(extras);
        }
        clipboard.setPrimaryClip(clip);
        if (Build.VERSION.SDK_INT < 33) {
            showShortToast(R.string.toast_copied);
        }
    }

    private void clearSession(boolean notifyUser) {
        currentSession = null;
        overlayVisible = false;

        CookieManager cookieManager = CookieManager.getInstance();
        cookieManager.removeAllCookies(null);
        cookieManager.flush();

        WebStorage.getInstance().deleteAllData();

        if (webView != null) {
            webView.clearCache(true);
            webView.clearHistory();
            webView.clearFormData();
        }

        updateSessionUi();
        if (notifyUser) {
            ClipboardManager clipboard =
                    (ClipboardManager) getSystemService(Context.CLIPBOARD_SERVICE);
            if (clipboard != null) {
                if (Build.VERSION.SDK_INT >= 28) {
                    clipboard.clearPrimaryClip();
                } else {
                    clipboard.setPrimaryClip(ClipData.newPlainText("", ""));
                }
            }
            showShortToast(R.string.toast_cleared);
            loadOfficialUrl(URL_SERVICE_LOGIN);
        }
    }

    private void showShortToast(int resId) {
        Toast.makeText(this, resId, Toast.LENGTH_SHORT).show();
    }

    /**
     * Decodes the JSON-encoded string returned by {@link WebView#evaluateJavascript}.
     */
    private static String unescapeJsStringResult(String jsResult) {
        if (jsResult == null || jsResult.length() < 2
                || !jsResult.startsWith("\"") || !jsResult.endsWith("\"")) {
            return null;
        }
        String inner = jsResult.substring(1, jsResult.length() - 1);
        StringBuilder sb = new StringBuilder(inner.length());
        boolean escaped = false;
        for (int i = 0; i < inner.length(); i++) {
            char c = inner.charAt(i);
            if (escaped) {
                switch (c) {
                    case '"':
                    case '\\':
                    case '/':
                        sb.append(c);
                        break;
                    case 'n':
                        sb.append('\n');
                        break;
                    case 'r':
                        sb.append('\r');
                        break;
                    case 't':
                        sb.append('\t');
                        break;
                    case 'u':
                        if (i + 4 < inner.length()) {
                            try {
                                sb.append((char) Integer.parseInt(inner.substring(i + 1, i + 5), 16));
                                i += 4;
                            } catch (NumberFormatException ignored) {
                                sb.append(c);
                            }
                        }
                        break;
                    default:
                        sb.append(c);
                        break;
                }
                escaped = false;
            } else if (c == '\\') {
                escaped = true;
            } else {
                sb.append(c);
            }
        }
        return sb.toString();
    }

    @Override
    @SuppressWarnings("deprecation")
    public void onBackPressed() {
        if (!overlayVisible && webView != null && webView.canGoBack()) {
            webView.goBack();
        } else {
            super.onBackPressed();
        }
    }

    @Override
    protected void onDestroy() {
        isDestroying = true;
        clearSession(false);
        if (webView != null) {
            webView.setWebViewClient(new WebViewClient());
            webView.loadUrl("about:blank");
            webView.destroy();
            webView = null;
        }
        super.onDestroy();
    }
}
