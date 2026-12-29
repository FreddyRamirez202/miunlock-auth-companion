package com.miunlockng.companion;

import java.net.URI;
import java.net.URISyntaxException;
import java.util.Locale;

/**
 * Pure-Java session cookie parser and JSON serializer compatible with
 * {@code termux_miunlock.auth.XiaomiAuthClient.parse_session_payload()}.
 */
public final class SessionExtractor {

    private static final String XIAOMI_JSON_PREFIX = "&&&START&&&";

    private SessionExtractor() {
        // Utility class
    }

    /**
     * Immutable authenticated Xiaomi session held strictly in memory.
     * {@link #toString()} intentionally omits {@code passToken}.
     */
    public static final class SessionData {
        private final String userId;
        private final String passToken;
        private final String deviceId;
        private final String region;

        public SessionData(String userId, String passToken, String deviceId, String region) {
            if (userId == null || userId.trim().isEmpty()) {
                throw new IllegalArgumentException("userId must not be empty");
            }
            if (passToken == null || passToken.trim().isEmpty()) {
                throw new IllegalArgumentException("passToken must not be empty");
            }
            this.userId = userId.trim();
            this.passToken = passToken.trim();
            this.deviceId = (deviceId != null && !deviceId.trim().isEmpty()) ? deviceId.trim() : null;
            this.region = (region != null && !region.trim().isEmpty()) ? region.trim() : "auto";
        }

        public String getUserId() {
            return userId;
        }

        public String getPassToken() {
            return passToken;
        }

        public String getDeviceId() {
            return deviceId;
        }

        public String getRegion() {
            return region;
        }

        @Override
        public String toString() {
            return "SessionData{"
                    + "userId='" + SecurityPolicy.maskUserId(userId) + '\''
                    + ", region='" + region + '\''
                    + ", hasDeviceId=" + (deviceId != null)
                    + '}';
        }
    }

    /**
     * Extracts numeric {@code userId}, {@code passToken}, and optional {@code deviceId}
     * from a {@code CookieManager} cookie header string.
     *
     * <p>Intentionally ignores {@code cUserId} (encrypted user ID) because Xiaomi's
     * {@code serviceLogin} cookie exchange requires the numeric {@code userId}.</p>
     *
     * @return {@link SessionData}, or {@code null} if {@code userId} or {@code passToken} is missing.
     */
    public static SessionData extractFromCookieHeader(String cookieHeader, String currentUrl) {
        if (cookieHeader == null || cookieHeader.trim().isEmpty()) {
            return null;
        }

        String userId = null;
        String passToken = null;
        String deviceId = null;

        String[] pairs = cookieHeader.split(";");
        for (String pair : pairs) {
            int eq = pair.indexOf('=');
            if (eq <= 0) {
                continue;
            }
            String key = pair.substring(0, eq).trim();
            String value = unquote(pair.substring(eq + 1).trim());
            if (value.isEmpty()) {
                continue;
            }

            if ("userId".equals(key)) {
                userId = value;
            } else if ("passToken".equals(key)) {
                passToken = value;
            } else if ("deviceId".equals(key)) {
                deviceId = value;
            }
        }

        if (userId == null || userId.isEmpty()
                || passToken == null || passToken.isEmpty()) {
            return null;
        }

        String region = detectRegion(currentUrl);
        return new SessionData(userId, passToken, deviceId, region);
    }

    /**
     * Extracts session fields from a raw {@code serviceLogin?_json=true} response body
     * (with or without Xiaomi's {@code &&&START&&&} prefix).
     *
     * @return {@link SessionData}, or {@code null} if required fields are absent.
     */
    public static SessionData extractFromServiceLoginJson(String rawBody, String currentUrl) {
        if (rawBody == null) {
            return null;
        }
        String trimmed = rawBody.trim();
        if (trimmed.startsWith(XIAOMI_JSON_PREFIX)) {
            trimmed = trimmed.substring(XIAOMI_JSON_PREFIX.length()).trim();
        }
        if (!trimmed.startsWith("{") || !trimmed.endsWith("}")) {
            return null;
        }

        String userId = extractJsonScalar(trimmed, "userId");
        String passToken = extractJsonScalar(trimmed, "passToken");
        if (userId == null || userId.isEmpty() || passToken == null || passToken.isEmpty()) {
            return null;
        }

        String deviceId = extractJsonScalar(trimmed, "deviceId");
        String location = extractJsonScalar(trimmed, "location");
        String region = detectRegion(location != null ? location : currentUrl);
        return new SessionData(userId, passToken, deviceId, region);
    }

    /**
     * Detects the Xiaomi unlock server region from an official URL, defaulting to {@code "auto"}.
     */
    public static String detectRegion(String url) {
        if (url == null || url.trim().isEmpty()) {
            return "auto";
        }
        try {
            URI uri = new URI(url.trim());
            String host = uri.getHost();
            if (host == null || host.isEmpty()) {
                return "auto";
            }
            String lower = host.toLowerCase(Locale.ROOT);
            if (lower.startsWith("in-unlock") || lower.startsWith("in-")) {
                return "india";
            }
            if (lower.startsWith("eu-unlock") || lower.startsWith("eu-")) {
                return "europe";
            }
            if (lower.startsWith("ru-unlock") || lower.startsWith("ru-")) {
                return "russia";
            }
            if ("unlock.update.intl.miui.com".equals(lower)) {
                return "global";
            }
            if ("unlock.update.miui.com".equals(lower)) {
                return "china";
            }
        } catch (URISyntaxException ignored) {
            return "auto";
        }
        return "auto";
    }

    /**
     * Serializes {@link SessionData} to a compact, RFC 8259 escaped JSON object
     * directly compatible with {@code termux_miunlock.auth.XiaomiAuthClient.parse_session_payload()}.
     */
    public static String toMiUnlockJson(SessionData data) {
        if (data == null) {
            throw new IllegalArgumentException("SessionData must not be null");
        }
        StringBuilder sb = new StringBuilder(160);
        sb.append("{\"userId\":\"").append(escapeJson(data.getUserId())).append('"');
        sb.append(",\"passToken\":\"").append(escapeJson(data.getPassToken())).append('"');
        if (data.getDeviceId() != null && !data.getDeviceId().isEmpty()) {
            sb.append(",\"deviceId\":\"").append(escapeJson(data.getDeviceId())).append('"');
        }
        sb.append(",\"region\":\"").append(escapeJson(data.getRegion())).append("\"}");
        return sb.toString();
    }

    static String escapeJson(String value) {
        if (value == null) {
            return "";
        }
        StringBuilder out = new StringBuilder(value.length() + 8);
        for (int i = 0; i < value.length(); i++) {
            char c = value.charAt(i);
            switch (c) {
                case '"':
                    out.append("\\\"");
                    break;
                case '\\':
                    out.append("\\\\");
                    break;
                case '\b':
                    out.append("\\b");
                    break;
                case '\f':
                    out.append("\\f");
                    break;
                case '\n':
                    out.append("\\n");
                    break;
                case '\r':
                    out.append("\\r");
                    break;
                case '\t':
                    out.append("\\t");
                    break;
                default:
                    if (c < 0x20) {
                        out.append(String.format(Locale.ROOT, "\\u%04x", (int) c));
                    } else {
                        out.append(c);
                    }
                    break;
            }
        }
        return out.toString();
    }

    private static String unquote(String value) {
        if (value.length() >= 2 && value.startsWith("\"") && value.endsWith("\"")) {
            return value.substring(1, value.length() - 1);
        }
        return value;
    }

    /**
     * Minimal dependency-free extractor for top-level JSON string or numeric scalar values.
     */
    private static String extractJsonScalar(String json, String key) {
        String token = "\"" + key + "\"";
        int idx = json.indexOf(token);
        while (idx >= 0) {
            int prev = idx - 1;
            while (prev >= 0 && Character.isWhitespace(json.charAt(prev))) {
                prev--;
            }
            boolean validKeyPosition = prev >= 0
                    && (json.charAt(prev) == '{' || json.charAt(prev) == ',');

            int colon = idx + token.length();
            while (colon < json.length() && Character.isWhitespace(json.charAt(colon))) {
                colon++;
            }
            if (validKeyPosition && colon < json.length() && json.charAt(colon) == ':') {
                int valStart = colon + 1;
                while (valStart < json.length() && Character.isWhitespace(json.charAt(valStart))) {
                    valStart++;
                }
                if (valStart >= json.length()) {
                    return null;
                }
                char first = json.charAt(valStart);
                if (first == '"') {
                    return readJsonString(json, valStart + 1);
                }
                if ((first >= '0' && first <= '9') || first == '-') {
                    int end = valStart + 1;
                    while (end < json.length()) {
                        char ch = json.charAt(end);
                        if ((ch >= '0' && ch <= '9') || ch == '.' || ch == 'e' || ch == 'E'
                                || ch == '+' || ch == '-') {
                            end++;
                        } else {
                            break;
                        }
                    }
                    return json.substring(valStart, end);
                }
                return null;
            }
            idx = json.indexOf(token, idx + token.length());
        }
        return null;
    }

    private static String readJsonString(String json, int start) {
        StringBuilder sb = new StringBuilder();
        boolean escaped = false;
        for (int i = start; i < json.length(); i++) {
            char c = json.charAt(i);
            if (escaped) {
                switch (c) {
                    case '"':
                    case '\\':
                    case '/':
                        sb.append(c);
                        break;
                    case 'b':
                        sb.append('\b');
                        break;
                    case 'f':
                        sb.append('\f');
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
                        if (i + 4 < json.length()) {
                            String hex = json.substring(i + 1, i + 5);
                            try {
                                sb.append((char) Integer.parseInt(hex, 16));
                                i += 4;
                            } catch (NumberFormatException e) {
                                return null;
                            }
                        } else {
                            return null;
                        }
                        break;
                    default:
                        sb.append(c);
                        break;
                }
                escaped = false;
            } else if (c == '\\') {
                escaped = true;
            } else if (c == '"') {
                return sb.toString();
            } else {
                sb.append(c);
            }
        }
        return null;
    }
}
