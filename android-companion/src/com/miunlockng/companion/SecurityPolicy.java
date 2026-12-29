package com.miunlockng.companion;

import java.net.URI;
import java.net.URISyntaxException;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashSet;
import java.util.Locale;
import java.util.Set;

/**
 * Pure-Java URL allowlist and display-masking security policy.
 *
 * <p>Zero Android framework imports so this policy can be audited and unit-tested
 * directly on a standard JVM.</p>
 */
public final class SecurityPolicy {

    private static final Set<String> ALLOWED_NAVIGATION_EXACT_HOSTS = Collections.unmodifiableSet(
            new HashSet<>(Arrays.asList(
                    "account.xiaomi.com",
                    "id.xiaomi.com",
                    "account.mi.com",
                    "c.id.mi.com",
                    "verify.sec.xiaomi.com",
                    "accounts.google.com",
                    "accounts.youtube.com",
                    "myaccount.google.com"
            ))
    );

    private static final String[] ALLOWED_NAVIGATION_SUFFIXES = new String[] {
            ".account.xiaomi.com",
            ".account.mi.com",
            ".id.mi.com",
            ".sec.xiaomi.com",
            ".miui.com"
    };

    private static final Set<String> ALLOWED_UNLOCK_STS_HOSTS = Collections.unmodifiableSet(
            new HashSet<>(Arrays.asList(
                    "unlock.update.miui.com",
                    "unlock.update.intl.miui.com",
                    "eu-unlock.update.intl.miui.com",
                    "in-unlock.update.intl.miui.com",
                    "ru-unlock.update.intl.miui.com"
            ))
    );

    private static final Set<String> ALLOWED_SUBRESOURCE_EXACT_HOSTS = Collections.unmodifiableSet(
            new HashSet<>(Arrays.asList(
                    "xiaomi.com",
                    "xiaomi.net",
                    "mi.com",
                    "mi-img.com",
                    "mi-fds.com",
                    "miui.com",
                    "recaptcha.net",
                    "www.gstatic.com",
                    "www.google.com",
                    "accounts.google.com",
                    "apis.google.com",
                    "ssl.gstatic.com",
                    "fonts.gstatic.com",
                    "fonts.googleapis.com",
                    "oauth2.googleapis.com",
                    "lh3.googleusercontent.com",
                    "lh4.googleusercontent.com",
                    "lh5.googleusercontent.com",
                    "lh6.googleusercontent.com"
            ))
    );

    private static final String[] ALLOWED_SUBRESOURCE_SUFFIXES = new String[] {
            ".xiaomi.com",
            ".xiaomi.net",
            ".mi.com",
            ".mi-img.com",
            ".mi-fds.com",
            ".miui.com",
            ".gstatic.com",
            ".recaptcha.net"
    };

    private SecurityPolicy() {
        // Utility class
    }

    /**
     * Returns {@code true} only if {@code url} is a strictly valid HTTPS URL targeting
     * an official Xiaomi/MIUI authentication or STS navigation host on port 443.
     */
    public static boolean isAllowedNavigationUrl(String url) {
        String host = extractValidatedHttpsHost(url);
        if (host == null) {
            return false;
        }
        if (ALLOWED_NAVIGATION_EXACT_HOSTS.contains(host)) {
            return true;
        }
        for (String suffix : ALLOWED_NAVIGATION_SUFFIXES) {
            if (host.endsWith(suffix) && host.length() > suffix.length()) {
                return true;
            }
        }
        return false;
    }

    /**
     * Returns {@code true} only if {@code url} is a strictly valid HTTPS URL targeting
     * an official Xiaomi/MIUI static, CDN, or verification subresource host on port 443.
     */
    public static boolean isAllowedSubresourceUrl(String url) {
        String host = extractValidatedHttpsHost(url);
        if (host == null) {
            return false;
        }
        if (ALLOWED_NAVIGATION_EXACT_HOSTS.contains(host)
                || ALLOWED_SUBRESOURCE_EXACT_HOSTS.contains(host)) {
            return true;
        }
        for (String suffix : ALLOWED_SUBRESOURCE_SUFFIXES) {
            if (host.endsWith(suffix) && host.length() > suffix.length()) {
                return true;
            }
        }
        return false;
    }

    /**
     * Returns {@code true} when {@code url} is an official MIUI unlock STS callback URL
     * (e.g. {@code https://unlock.update.miui.com/sts?...} or
     * {@code https://eu-unlock.update.intl.miui.com/sts?...}).
     *
     * <p>These endpoints are API-only callbacks that return HTTP 400/401 when rendered in a
     * WebView, so the app intercepts them to capture cookies and display the Session Ready card.</p>
     */
    public static boolean isUnlockStsCallbackUrl(String url) {
        String host = extractValidatedHttpsHost(url);
        if (host == null || !ALLOWED_UNLOCK_STS_HOSTS.contains(host)) {
            return false;
        }
        String baseUrl = stripQueryAndFragment(url);
        try {
            URI uri = new URI(baseUrl);
            String path = uri.getPath();
            return path != null && ("/sts".equals(path) || path.startsWith("/sts/"));
        } catch (URISyntaxException e) {
            return false;
        }
    }

    /**
     * Masks a Xiaomi user ID for safe on-screen display (e.g. {@code 1234567890 -> 123***90}).
     */
    public static String maskUserId(String userId) {
        if (userId == null) {
            return "***";
        }
        String trimmed = userId.trim();
        int len = trimmed.length();
        if (len <= 2) {
            return "***";
        }
        if (len <= 5) {
            return trimmed.substring(0, 1) + "***";
        }
        return trimmed.substring(0, 3) + "***" + trimmed.substring(len - 2);
    }

    /**
     * Safely extracts ONLY the hostname (or scheme label if hostless) for diagnostic UI messages.
     * Never returns path, query parameters, fragments, userinfo, or tokens.
     */
    public static String extractDisplayHost(String url) {
        if (url == null || url.isEmpty()) {
            return "desconocido";
        }
        String baseUrl = stripQueryAndFragment(url);
        try {
            URI uri = new URI(baseUrl);
            String host = uri.getHost();
            if (host != null && !host.isEmpty()) {
                String lower = host.toLowerCase(Locale.ROOT);
                StringBuilder safe = new StringBuilder(Math.min(lower.length(), 128));
                for (int i = 0; i < lower.length() && safe.length() < 128; i++) {
                    char c = lower.charAt(i);
                    if ((c >= 'a' && c <= 'z') || (c >= '0' && c <= '9')
                            || c == '.' || c == '-' || c == ':') {
                        safe.append(c);
                    }
                }
                if (safe.length() > 0) {
                    return safe.toString();
                }
            }
            String scheme = uri.getScheme();
            if (scheme != null && !scheme.isEmpty()) {
                return scheme.toLowerCase(Locale.ROOT) + ":";
            }
        } catch (URISyntaxException ignored) {
            // Fall through to safe default
        }
        return "desconocido";
    }

    /**
     * Validates scheme, absence of control chars and userinfo, default/443 port, and hostname syntax.
     *
     * <p>Query and fragment components are stripped before {@link URI} parsing so official
     * Xiaomi redirects containing unencoded JSON braces (e.g. {@code serviceParam={...}})
     * are not rejected by RFC 2396 query syntax rules.</p>
     *
     * @return lowercase validated host, or {@code null} if rejected.
     */
    static String extractValidatedHttpsHost(String url) {
        if (url == null || url.isEmpty()) {
            return null;
        }
        for (int i = 0; i < url.length(); i++) {
            char c = url.charAt(i);
            if (c <= 0x1F || c == 0x7F) {
                return null;
            }
        }

        String baseUrl = stripQueryAndFragment(url);

        final URI uri;
        try {
            uri = new URI(baseUrl);
        } catch (URISyntaxException e) {
            return null;
        }

        String scheme = uri.getScheme();
        if (scheme == null || !"https".equalsIgnoreCase(scheme)) {
            return null;
        }

        // Reject any embedded userinfo (e.g. https://account.xiaomi.com@evil.com/)
        String rawAuthority = uri.getRawAuthority();
        if (rawAuthority == null || rawAuthority.isEmpty()
                || uri.getRawUserInfo() != null
                || rawAuthority.indexOf('@') >= 0
                || rawAuthority.indexOf('\\') >= 0) {
            return null;
        }

        int port = uri.getPort();
        if (port != -1 && port != 443) {
            return null;
        }

        String host = uri.getHost();
        if (host == null || host.isEmpty()) {
            return null;
        }

        String lowerHost = host.toLowerCase(Locale.ROOT);
        if (lowerHost.startsWith(".") || lowerHost.endsWith(".") || lowerHost.contains("..")) {
            return null;
        }

        for (int i = 0; i < lowerHost.length(); i++) {
            char c = lowerHost.charAt(i);
            boolean valid = (c >= 'a' && c <= 'z')
                    || (c >= '0' && c <= '9')
                    || c == '.'
                    || c == '-';
            if (!valid) {
                return null;
            }
        }

        return lowerHost;
    }

    private static String stripQueryAndFragment(String url) {
        int qIdx = url.indexOf('?');
        int hIdx = url.indexOf('#');
        int cut = url.length();
        if (qIdx >= 0 && qIdx < cut) {
            cut = qIdx;
        }
        if (hIdx >= 0 && hIdx < cut) {
            cut = hIdx;
        }
        return url.substring(0, cut);
    }
}
