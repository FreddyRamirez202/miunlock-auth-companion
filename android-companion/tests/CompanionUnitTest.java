import com.miunlockng.companion.SecurityPolicy;
import com.miunlockng.companion.SessionExtractor;

/**
 * Self-contained JVM unit tests for {@link SecurityPolicy} and {@link SessionExtractor}.
 */
public final class CompanionUnitTest {

    private static int passed = 0;
    private static int failed = 0;

    public static void main(String[] args) {
        testNavigationAllowedUrls();
        testNavigationBlockedUrls();
        testSubresourceUrls();
        testUnlockStsCallbackUrls();
        testExtractDisplayHost();
        testMaskUserId();
        testCookieExtraction();
        testServiceLoginJsonExtraction();
        testJsonSerializationAndEscaping();
        testRegionDetection();
        testToStringNeverLeaksPassToken();

        System.out.println("CompanionUnitTest: " + passed + " passed, " + failed + " failed.");
        if (failed > 0) {
            System.exit(1);
        }
    }

    private static void testNavigationAllowedUrls() {
        assertTrue(SecurityPolicy.isAllowedNavigationUrl(
                "https://account.xiaomi.com/pass/serviceLogin?sid=unlockApi&_json=true"),
                "allow account.xiaomi.com serviceLogin");
        assertTrue(SecurityPolicy.isAllowedNavigationUrl(
                "https://account.xiaomi.com:443/pass/register"),
                "allow explicit port 443");
        assertTrue(SecurityPolicy.isAllowedNavigationUrl(
                "https://global.account.xiaomi.com/pass/auth/security/home"),
                "allow subdomain of account.xiaomi.com");
        assertTrue(SecurityPolicy.isAllowedNavigationUrl(
                "https://account.mi.com/pass/serviceLogin"),
                "allow account.mi.com");
        assertTrue(SecurityPolicy.isAllowedNavigationUrl(
                "https://id.xiaomi.com/"),
                "allow id.xiaomi.com");
        assertTrue(SecurityPolicy.isAllowedNavigationUrl(
                "https://c.id.mi.com/"),
                "allow c.id.mi.com");
        assertTrue(SecurityPolicy.isAllowedNavigationUrl(
                "https://verify.sec.xiaomi.com/captcha"),
                "allow verify.sec.xiaomi.com");
        assertTrue(SecurityPolicy.isAllowedNavigationUrl(
                "https://account.xiaomi.com/fe/service/login?sid=unlockApi&serviceParam={\"checkSafePhone\":false}"),
                "allow unencoded JSON braces in official Xiaomi query params");
        assertTrue(SecurityPolicy.isAllowedNavigationUrl(
                "https://global.account.mi.com/pass/serviceLogin"),
                "allow subdomain of account.mi.com");
        assertTrue(SecurityPolicy.isAllowedNavigationUrl(
                "https://global.id.mi.com/pass/login"),
                "allow subdomain of id.mi.com");
        assertTrue(SecurityPolicy.isAllowedNavigationUrl(
                "https://unlock.update.intl.miui.com/sts?d=abc"),
                "allow miui.com STS redirect");
        assertTrue(SecurityPolicy.isAllowedNavigationUrl(
                "https://accounts.google.com/o/oauth2/v2/auth?client_id=123"),
                "allow accounts.google.com OAuth");
        assertTrue(SecurityPolicy.isAllowedNavigationUrl(
                "https://accounts.youtube.com/accounts/SetSID"),
                "allow accounts.youtube.com OAuth");
        assertTrue(SecurityPolicy.isAllowedNavigationUrl(
                "https://myaccount.google.com/"),
                "allow myaccount.google.com");
    }

    private static void testNavigationBlockedUrls() {
        assertFalse(SecurityPolicy.isAllowedNavigationUrl(null), "reject null");
        assertFalse(SecurityPolicy.isAllowedNavigationUrl(""), "reject empty");
        assertFalse(SecurityPolicy.isAllowedNavigationUrl(
                "http://account.xiaomi.com/pass/serviceLogin"),
                "reject HTTP downgrade");
        assertFalse(SecurityPolicy.isAllowedNavigationUrl(
                "javascript:alert(1)"),
                "reject javascript: scheme");
        assertFalse(SecurityPolicy.isAllowedNavigationUrl(
                "file:///etc/passwd"),
                "reject file: scheme");
        assertFalse(SecurityPolicy.isAllowedNavigationUrl(
                "intent://scan/#Intent;scheme=zxing;end"),
                "reject intent: scheme");
        assertFalse(SecurityPolicy.isAllowedNavigationUrl(
                "https://account.xiaomi.com@evil.com/?foo=bar"),
                "reject embedded userinfo with query");
        assertFalse(SecurityPolicy.isAllowedNavigationUrl(
                "https://evil.com/?url=https://account.xiaomi.com"),
                "reject allowlisted host smuggled in query param");
        assertFalse(SecurityPolicy.isAllowedNavigationUrl(
                "https://account.xiaomi.com:8443/pass/serviceLogin"),
                "reject non-443 port");
        assertFalse(SecurityPolicy.isAllowedNavigationUrl(
                "https://account.xiaomi.com.evil.com/pass/serviceLogin"),
                "reject suffix lookalike domain");
        assertFalse(SecurityPolicy.isAllowedNavigationUrl(
                "https://evil-xiaomi.com/pass/serviceLogin"),
                "reject prefix lookalike domain");
        assertFalse(SecurityPolicy.isAllowedNavigationUrl(
                "https://account.xiaomi.com/pass\r\nX-Injected: 1"),
                "reject CRLF control chars");
        assertFalse(SecurityPolicy.isAllowedNavigationUrl(
                "https://account.xiaomi.com/pass\0foo"),
                "reject NUL byte");
        assertFalse(SecurityPolicy.isAllowedNavigationUrl(
                "https://.account.xiaomi.com/"),
                "reject leading dot host");
        assertFalse(SecurityPolicy.isAllowedNavigationUrl(
                "https://a..account.xiaomi.com/"),
                "reject double dot host");
        assertFalse(SecurityPolicy.isAllowedNavigationUrl(
                "https://www.google.com/"),
                "reject google.com for top-level navigation");
        assertFalse(SecurityPolicy.isAllowedNavigationUrl(
                "https://evil.google.com/o/oauth2/auth"),
                "reject evil.google.com for top-level navigation");
        assertFalse(SecurityPolicy.isAllowedNavigationUrl(
                "https://accounts.google.com.evil.com/o/oauth2/auth"),
                "reject accounts.google.com.evil.com lookalike");
    }

    private static void testSubresourceUrls() {
        assertTrue(SecurityPolicy.isAllowedSubresourceUrl(
                "https://static.account.xiaomi.com/app.js"),
                "allow xiaomi static JS");
        assertTrue(SecurityPolicy.isAllowedSubresourceUrl(
                "https://cdn.cnbj1.fds.api.mi-img.com/logo.png"),
                "allow mi-img.com CDN");
        assertTrue(SecurityPolicy.isAllowedSubresourceUrl(
                "https://s1.xiaomi.net/style.css"),
                "allow xiaomi.net static asset");
        assertTrue(SecurityPolicy.isAllowedSubresourceUrl(
                "https://www.gstatic.com/recaptcha/releases/abc.js"),
                "allow gstatic recaptcha script");
        assertTrue(SecurityPolicy.isAllowedSubresourceUrl(
                "https://mcfe--account-static-legacy.cnbj1.mi-fds.com/static/app.js"),
                "allow official Xiaomi mi-fds.com CDN");
        assertTrue(SecurityPolicy.isAllowedSubresourceUrl(
                "https://fonts.gstatic.com/s/roboto/v30/font.woff2"),
                "allow gstatic.com subdomain");
        assertTrue(SecurityPolicy.isAllowedSubresourceUrl(
                "https://www.recaptcha.net/recaptcha/api.js"),
                "allow recaptcha.net script");
        assertTrue(SecurityPolicy.isAllowedSubresourceUrl(
                "https://accounts.google.com/gsi/client"),
                "allow accounts.google.com subresource");
        assertTrue(SecurityPolicy.isAllowedSubresourceUrl(
                "https://apis.google.com/js/api.js"),
                "allow apis.google.com subresource");
        assertTrue(SecurityPolicy.isAllowedSubresourceUrl(
                "https://ssl.gstatic.com/accounts/ui/logo.png"),
                "allow ssl.gstatic.com subresource");
        assertTrue(SecurityPolicy.isAllowedSubresourceUrl(
                "https://fonts.googleapis.com/css2?family=Roboto"),
                "allow fonts.googleapis.com subresource");
        assertTrue(SecurityPolicy.isAllowedSubresourceUrl(
                "https://oauth2.googleapis.com/token"),
                "allow oauth2.googleapis.com subresource");
        assertTrue(SecurityPolicy.isAllowedSubresourceUrl(
                "https://lh3.googleusercontent.com/a/photo"),
                "allow lh3.googleusercontent.com subresource");
        assertTrue(SecurityPolicy.isAllowedSubresourceUrl(
                "https://lh4.googleusercontent.com/a/photo"),
                "allow lh4.googleusercontent.com subresource");
        assertTrue(SecurityPolicy.isAllowedSubresourceUrl(
                "https://lh5.googleusercontent.com/a/photo"),
                "allow lh5.googleusercontent.com subresource");
        assertTrue(SecurityPolicy.isAllowedSubresourceUrl(
                "https://lh6.googleusercontent.com/a/photo"),
                "allow lh6.googleusercontent.com subresource");
        assertFalse(SecurityPolicy.isAllowedSubresourceUrl(
                "https://evil.googleusercontent.com/payload.js"),
                "reject arbitrary googleusercontent.com subdomain");
        assertFalse(SecurityPolicy.isAllowedSubresourceUrl(
                "https://evil.google.com/script.js"),
                "reject evil.google.com subresource");
        assertFalse(SecurityPolicy.isAllowedSubresourceUrl(
                "https://accounts.google.com.evil.com/script.js"),
                "reject accounts.google.com.evil.com subresource");
        assertFalse(SecurityPolicy.isAllowedSubresourceUrl(
                "http://www.gstatic.com/recaptcha/api.js"),
                "reject HTTP subresource");
        assertFalse(SecurityPolicy.isAllowedSubresourceUrl(
                "https://tracker.evil.example/pixel.gif"),
                "reject non-allowlisted tracker");
    }

    private static void testUnlockStsCallbackUrls() {
        assertTrue(SecurityPolicy.isUnlockStsCallbackUrl(
                "https://unlock.update.miui.com/sts?d=wb_123"),
                "detect China unlock.update.miui.com /sts callback");
        assertTrue(SecurityPolicy.isUnlockStsCallbackUrl(
                "https://unlock.update.intl.miui.com/sts?d=wb_global"),
                "detect Global unlock.update.intl.miui.com /sts callback");
        assertTrue(SecurityPolicy.isUnlockStsCallbackUrl(
                "https://eu-unlock.update.intl.miui.com/sts?d=wb_456&ticket=abc"),
                "detect EU unlock.update.intl.miui.com /sts callback");
        assertTrue(SecurityPolicy.isUnlockStsCallbackUrl(
                "https://in-unlock.update.intl.miui.com/sts"),
                "detect India unlock.update.intl.miui.com /sts callback");
        assertTrue(SecurityPolicy.isUnlockStsCallbackUrl(
                "https://ru-unlock.update.intl.miui.com/sts/callback?foo=bar"),
                "detect Russia unlock.update.intl.miui.com /sts/ callback");
        assertFalse(SecurityPolicy.isUnlockStsCallbackUrl(
                "https://account.xiaomi.com/pass/serviceLogin"),
                "reject account.xiaomi.com serviceLogin as STS callback");
        assertFalse(SecurityPolicy.isUnlockStsCallbackUrl(
                "https://evil.com/sts"),
                "reject evil.com/sts as STS callback");
        assertFalse(SecurityPolicy.isUnlockStsCallbackUrl(
                "http://unlock.update.miui.com/sts?d=wb_123"),
                "reject HTTP downgrade STS callback");
        assertFalse(SecurityPolicy.isUnlockStsCallbackUrl(
                "https://unlock.update.miui.com.evil.com/sts?d=wb_123"),
                "reject lookalike STS callback domain");
        assertFalse(SecurityPolicy.isUnlockStsCallbackUrl(
                "https://evil-unlock.update.miui.com/sts?d=wb_123"),
                "reject non-official unlock.update.miui.com subdomain");
        assertFalse(SecurityPolicy.isUnlockStsCallbackUrl(
                "https://other.miui.com/sts"),
                "reject non-unlock miui.com host");
        assertFalse(SecurityPolicy.isUnlockStsCallbackUrl(
                "https://unlock.update.miui.com/stsomething"),
                "reject /stsomething prefix lookalike path");
        assertFalse(SecurityPolicy.isUnlockStsCallbackUrl(
                "https://unlock.update.miui.com/other"),
                "reject non-/sts path on unlock.update.miui.com");
    }

    private static void testExtractDisplayHost() {
        assertEquals("account.xiaomi.com",
                SecurityPolicy.extractDisplayHost(
                        "https://account.xiaomi.com/fe/service/login?passToken=SECRET&serviceParam={\"a\":1}"),
                "extractDisplayHost returns only hostname without query/tokens");
        assertEquals("javascript:",
                SecurityPolicy.extractDisplayHost("javascript:alert(1)"),
                "extractDisplayHost returns scheme for hostless URI");
        assertEquals("desconocido",
                SecurityPolicy.extractDisplayHost(null),
                "extractDisplayHost handles null safely");
    }

    private static void testMaskUserId() {
        assertEquals("123***90", SecurityPolicy.maskUserId("1234567890"), "mask 10-digit ID");
        assertEquals("1***", SecurityPolicy.maskUserId("12345"), "mask 5-digit ID");
        assertEquals("***", SecurityPolicy.maskUserId("12"), "mask short ID");
        assertEquals("***", SecurityPolicy.maskUserId(null), "mask null ID");
    }

    private static void testCookieExtraction() {
        String header = "deviceId=wb_1234-5678; userId=1234567890; passToken=V1:abc+def/ghi==; other=1";
        SessionExtractor.SessionData data = SessionExtractor.extractFromCookieHeader(
                header,
                "https://eu-unlock.update.intl.miui.com/sts"
        );
        assertTrue(data != null, "extract valid cookies");
        assertEquals("1234567890", data.getUserId(), "userId parsed");
        assertEquals("V1:abc+def/ghi==", data.getPassToken(), "passToken with '=' preserved");
        assertEquals("wb_1234-5678", data.getDeviceId(), "deviceId parsed");
        assertEquals("europe", data.getRegion(), "region detected as europe");

        String cUserOnly = "cUserId=encrypted_uid; passToken=tok123";
        assertTrue(SessionExtractor.extractFromCookieHeader(
                cUserOnly,
                "https://account.xiaomi.com/pass/serviceLogin") == null,
                "cUserId alone must NOT produce a session");

        assertTrue(SessionExtractor.extractFromCookieHeader("userId=12345", null) == null,
                "missing passToken returns null");
        assertTrue(SessionExtractor.extractFromCookieHeader("passToken=abc", null) == null,
                "missing userId returns null");
    }

    private static void testServiceLoginJsonExtraction() {
        String body = "&&&START&&&{\"userId\":987654321,\"passToken\":\"pt_val==\","
                + "\"deviceId\":\"wb_abc\",\"location\":\"https://in-unlock.update.intl.miui.com/sts\"}";
        SessionExtractor.SessionData data = SessionExtractor.extractFromServiceLoginJson(
                body,
                "https://account.xiaomi.com/pass/serviceLogin"
        );
        assertTrue(data != null, "extract from serviceLogin JSON");
        assertEquals("987654321", data.getUserId(), "numeric userId parsed");
        assertEquals("pt_val==", data.getPassToken(), "passToken parsed from JSON");
        assertEquals("wb_abc", data.getDeviceId(), "deviceId parsed from JSON");
        assertEquals("india", data.getRegion(), "region detected from location field");

        String embeddedKeyBody = "{\"desc\":\"note \\\"userId\\\":\\\"000\\\" and \\\"passToken\\\":\\\"fake\\\"\","
                + "\"userId\":424242,\"passToken\":\"real_tok\"}";
        SessionExtractor.SessionData realData = SessionExtractor.extractFromServiceLoginJson(
                embeddedKeyBody,
                "https://account.xiaomi.com/pass/serviceLogin"
        );
        assertTrue(realData != null, "ignore keys embedded in string values");
        assertEquals("424242", realData.getUserId(), "real userId extracted");
        assertEquals("real_tok", realData.getPassToken(), "real passToken extracted");
    }

    private static void testJsonSerializationAndEscaping() {
        SessionExtractor.SessionData withDevice = new SessionExtractor.SessionData(
                "123456",
                "tok\"with\\slash\nline",
                "wb_001",
                "global"
        );
        String json = SessionExtractor.toMiUnlockJson(withDevice);
        assertEquals(
                "{\"userId\":\"123456\",\"passToken\":\"tok\\\"with\\\\slash\\nline\","
                        + "\"deviceId\":\"wb_001\",\"region\":\"global\"}",
                json,
                "JSON properly escaped with deviceId"
        );

        SessionExtractor.SessionData withoutDevice = new SessionExtractor.SessionData(
                "123456",
                "simpleToken",
                null,
                "auto"
        );
        String jsonNoDevice = SessionExtractor.toMiUnlockJson(withoutDevice);
        assertEquals(
                "{\"userId\":\"123456\",\"passToken\":\"simpleToken\",\"region\":\"auto\"}",
                jsonNoDevice,
                "deviceId omitted when null"
        );
    }

    private static void testRegionDetection() {
        assertEquals("india", SessionExtractor.detectRegion("https://in-unlock.update.intl.miui.com/sts"), "india");
        assertEquals("europe", SessionExtractor.detectRegion("https://eu-unlock.update.intl.miui.com/sts"), "europe");
        assertEquals("russia", SessionExtractor.detectRegion("https://ru-unlock.update.intl.miui.com/sts"), "russia");
        assertEquals("china", SessionExtractor.detectRegion("https://unlock.update.miui.com/sts"), "china");
        assertEquals("global", SessionExtractor.detectRegion("https://unlock.update.intl.miui.com/sts"), "global");
        assertEquals("auto", SessionExtractor.detectRegion("https://account.xiaomi.com/"), "auto");
    }

    private static void testToStringNeverLeaksPassToken() {
        String secret = "SUPER_SECRET_PASS_TOKEN_99999";
        SessionExtractor.SessionData data = new SessionExtractor.SessionData(
                "1234567890",
                secret,
                "wb_dev",
                "auto"
        );
        String repr = data.toString();
        assertFalse(repr.contains(secret), "toString must never contain passToken");
        assertFalse(repr.contains("1234567890"), "toString must mask full userId");
        assertTrue(repr.contains("123***90"), "toString contains masked userId");
    }

    private static void assertTrue(boolean condition, String name) {
        if (condition) {
            passed++;
        } else {
            failed++;
            System.err.println("FAIL: " + name);
        }
    }

    private static void assertFalse(boolean condition, String name) {
        assertTrue(!condition, name);
    }

    private static void assertEquals(String expected, String actual, String name) {
        if ((expected == null && actual == null) || (expected != null && expected.equals(actual))) {
            passed++;
        } else {
            failed++;
            System.err.println("FAIL: " + name + " (expected=" + expected + ", actual=" + actual + ")");
        }
    }
}
