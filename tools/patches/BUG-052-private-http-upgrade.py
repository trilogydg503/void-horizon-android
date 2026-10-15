"""BUG-052: private tabs upgrade http:// to https:// instead of refusing every http:// link.

BUG-050's guard denied all non-loopback private HTTP before HTTPS-only could upgrade it.
Shield's runtime-wide guard now redirects private http:// to https:// (HTTPS-only without
exceptions, also when a normal tab holds an exception) and still cancels ws:// and unparsable
URLs. Native navigation keeps denying private http:// whenever Shield is not active.
The tab remembers the upgraded endpoint so a failed HTTPS attempt still shows the private
HTTP notice; only a committed web page ends it (a late about:blank page-stop did not).
Then rebuild the bundle: `npm run build` in tools/shield.
"""
from patch_support import apply

TRANSPORT_OLD = '''/** Gecko's HTTPS exception deliberately spans normal/private contexts (BUG-050).
 * Private tabs therefore offer no HTTP exception. Native navigation and the runtime-wide
 * blocking extension enforce this independently of site filter exceptions.
 */
object PrivateTransport {
    fun blocked(uri: String, privateMode: Boolean): Boolean {
        if (!privateMode) return false'''

TRANSPORT_NEW = '''/** Gecko's HTTPS exception deliberately spans normal/private contexts (BUG-050), so private
 * tabs offer no HTTP exception and never send plaintext HTTP/WS to a non-loopback host.
 * BUG-052: while Horizon Shield is active, its runtime-wide transport guard redirects such
 * private http:// requests to https:// (HTTPS-only without exceptions) and cancels ws://, so
 * native navigation lets http:// reach it instead of refusing upgradable links. Without an
 * active Shield, native navigation still denies them.
 */
object PrivateTransport {
    fun blocked(uri: String, privateMode: Boolean, shieldActive: Boolean): Boolean {
        if (!insecure(uri, privateMode)) return false
        return !shieldActive || runCatching { URI(uri).scheme?.lowercase() }.getOrNull() != "http"
    }

    /** Host and port; an HTTPS upgrade keeps both, so this identifies the upgraded request. */
    fun endpoint(uri: String?): String? = runCatching { URI(uri) }.getOrNull()
        ?.takeIf { it.host != null }?.let { "${it.host.lowercase()}:${it.port}" }

    /** A private plaintext (or unparsable) request to a non-loopback host. */
    fun insecure(uri: String, privateMode: Boolean): Boolean {
        if (!privateMode) return false'''

JVM_TEST_OLD = '''    @Test fun privateConsentCannotBeInheritedFromAnEngineException() {
        for (uri in listOf("http://example.com/", "ws://example.com/", "http://localhost.evil/", "http://127.0.0.1.evil/")) {
            assertTrue(uri, PrivateTransport.blocked(uri, true))
            assertFalse(uri, PrivateTransport.blocked(uri, false))
        }
    }
    @Test fun secureAndLoopbackRequestsAreUnaffected() {
        for (uri in listOf("https://example.com/", "wss://example.com/", "http://localhost:8711/", "http://127.0.0.1:8712/", "http://[::1]/")) {
            assertFalse(uri, PrivateTransport.blocked(uri, true))
        }
    }'''

JVM_TEST_NEW = '''    @Test fun privateConsentCannotBeInheritedFromAnEngineException() {
        for (uri in listOf("http://example.com/", "ws://example.com/", "http://localhost.evil/", "http://127.0.0.1.evil/")) {
            assertTrue(uri, PrivateTransport.insecure(uri, true))
            assertTrue(uri, PrivateTransport.blocked(uri, true, shieldActive = false))
            assertFalse(uri, PrivateTransport.blocked(uri, false, shieldActive = false))
        }
    }
    @Test fun activeShieldUpgradesPrivateHttpInsteadOfRefusingIt() {
        for (uri in listOf("http://example.com/", "http://one.vh-http.invalid:8716/page")) {
            assertFalse(uri, PrivateTransport.blocked(uri, true, shieldActive = true))
        }
        for (uri in listOf("ws://example.com/", "http://bad host/")) {
            assertTrue(uri, PrivateTransport.blocked(uri, true, shieldActive = true))
        }
    }
    @Test fun upgradedRequestKeepsItsEndpoint() {
        assertEquals(PrivateTransport.endpoint("http://Example.com/a"), PrivateTransport.endpoint("https://example.com/b"))
        assertEquals("one.vh-http.invalid:8716", PrivateTransport.endpoint("https://one.vh-http.invalid:8716/page"))
        assertNotEquals(PrivateTransport.endpoint("http://example.com/"), PrivateTransport.endpoint("https://example.com:8443/"))
        assertNull(PrivateTransport.endpoint(null))
    }
    @Test fun secureAndLoopbackRequestsAreUnaffected() {
        for (uri in listOf("https://example.com/", "wss://example.com/", "http://localhost:8711/", "http://127.0.0.1:8712/", "http://[::1]/")) {
            assertFalse(uri, PrivateTransport.insecure(uri, true))
            assertFalse(uri, PrivateTransport.blocked(uri, true, shieldActive = false))
        }
    }'''

JS_OLD = '''// BUG-050: Gecko intentionally shares HTTPS-only exceptions across normal/private
// and container contexts. Private browsing cannot safely expose that exception UI.
// Enforce this before list readiness and site-Off handling, for all resource types.
export function blocksPrivateTransport(details) {
  if (!details.incognito) return false;
  let url;
  try { url = new URL(details.url); } catch { return true; }
  if (url.protocol !== 'http:' && url.protocol !== 'ws:') return false;
  const host = url.hostname;
  const loopback = host === 'localhost' || host.endsWith('.localhost') || host === '[::1]' ||
    /^127\\.\\d+\\.\\d+\\.\\d+$/.test(host);
  return !loopback;
}'''

JS_NEW = '''// BUG-050: Gecko intentionally shares HTTPS-only exceptions across normal/private
// and container contexts. Private browsing cannot safely expose that exception UI.
// Enforce this before list readiness and site-Off handling, for all resource types.
// BUG-052: ordinary private http:// is redirected to https:// (HTTPS-only behaviour
// without exceptions) instead of refused; ws:// and unparsable URLs are cancelled.
// Returns the blocking response, or null when the request is not affected.
export function privateTransport(details) {
  if (!details.incognito) return null;
  let url;
  try { url = new URL(details.url); } catch { return { cancel: true }; }
  if (url.protocol !== 'http:' && url.protocol !== 'ws:') return null;
  const host = url.hostname;
  const loopback = host === 'localhost' || host.endsWith('.localhost') || host === '[::1]' ||
    /^127\\.\\d+\\.\\d+\\.\\d+$/.test(host);
  if (loopback) return null;
  if (url.protocol === 'ws:') return { cancel: true };
  url.protocol = 'https:';
  return { redirectUrl: url.href };
}'''

NODE_TEST_OLD = '''import { blocksPrivateTransport } from './src/private-transport.js';

test('private ordinary HTTP and WebSockets stay blocked despite an engine exception', () => {
  for (const url of ['http://example.com/a', 'ws://example.com/', 'http://localhost.evil/',
    'http://127.0.0.1.evil/', 'http://one.vh-http.invalid:8716/page']) {
    assert.equal(blocksPrivateTransport({ url, incognito: true }), true, url);
    assert.equal(blocksPrivateTransport({ url, incognito: false }), false, url);
  }
});
test('secure protocols and genuine loopback fixtures retain their existing behavior', () => {
  for (const url of ['https://example.com/', 'wss://example.com/', 'http://localhost:8711/',
    'http://127.0.0.1:8712/', 'ws://127.0.0.1:8712/', 'http://[::1]/', 'http://x.localhost/']) {
    assert.equal(blocksPrivateTransport({ url, incognito: true }), false, url);
  }
});'''

NODE_TEST_NEW = '''import { privateTransport } from './src/private-transport.js';

test('private ordinary HTTP upgrades to HTTPS despite an engine exception', () => {
  const cases = {
    'http://example.com/a?b=1': 'https://example.com/a?b=1',
    'http://example.com:80/': 'https://example.com/',
    'http://localhost.evil/': 'https://localhost.evil/',
    'http://127.0.0.1.evil/': 'https://127.0.0.1.evil/',
    'http://one.vh-http.invalid:8716/page': 'https://one.vh-http.invalid:8716/page',
  };
  for (const [url, secure] of Object.entries(cases)) {
    assert.deepEqual(privateTransport({ url, incognito: true }), { redirectUrl: secure }, url);
    assert.equal(privateTransport({ url, incognito: false }), null, url);
  }
});
test('private plaintext WebSockets and unparsable URLs stay cancelled', () => {
  for (const url of ['ws://example.com/', 'ws://one.vh-http.invalid:8716/ws', 'not a url']) {
    assert.deepEqual(privateTransport({ url, incognito: true }), { cancel: true }, url);
  }
  assert.equal(privateTransport({ url: 'ws://example.com/', incognito: false }), null);
});
test('secure protocols and genuine loopback fixtures retain their existing behavior', () => {
  for (const url of ['https://example.com/', 'wss://example.com/', 'http://localhost:8711/',
    'http://127.0.0.1:8712/', 'ws://127.0.0.1:8712/', 'http://[::1]/', 'http://x.localhost/']) {
    assert.equal(privateTransport({ url, incognito: true }), null, url);
  }
});'''

TAB = "app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt"

apply([
    ("app/src/main/java/com/voidhorizon/browser/browser/PrivateTransport.kt", [
        (TRANSPORT_OLD, TRANSPORT_NEW),
    ]),
    (TAB, [
        ('    private var warningLocation: String? = null\n',
         '    private var warningLocation: String? = null\n\n'
         '    /** BUG-052: endpoint of the private http:// request Shield upgrades; null otherwise. */\n'
         '    private var privateHttpEndpoint: String? = null\n\n'
         '    private fun trackPrivateHttp(uri: String) {\n'
         '        // Engine-internal loads (a new tab\'s late initial about:blank) start no web request.\n'
         '        val endpoint = PrivateTransport.endpoint(uri) ?: return\n'
         '        if (PrivateTransport.insecure(uri, isPrivate)) privateHttpEndpoint = endpoint\n'
         '        else if (endpoint != privateHttpEndpoint) privateHttpEndpoint = null\n'
         '    }\n\n'
         '    /** A private load whose HTTPS-only upgrade failed: no HTTP fallback exists in private tabs. */\n'
         '    private fun privateHttpFailure(uri: String?, kind: LoadFailure): Boolean =\n'
         '        kind == LoadFailure.NO_SECURE_VERSION || (privateHttpEndpoint != null &&\n'
         '            PrivateTransport.endpoint(uri) == privateHttpEndpoint &&\n'
         '            kind in setOf(LoadFailure.CONNECTION, LoadFailure.INSECURE_CONNECTION, LoadFailure.OTHER))\n'),
        ('                NavigationPolicy.Decision.Allow -> {\n'
         '                    if (PrivateTransport.blocked(request.uri, isPrivate)) {',
         '                NavigationPolicy.Decision.Allow -> {\n'
         '                    trackPrivateHttp(request.uri)\n'
         '                    if (PrivateTransport.blocked(request.uri, isPrivate,\n'
         '                            engine.shield is com.voidhorizon.browser.engine.ShieldStatus.Active)) {'),
        ('                PrivateTransport.blocked(request.uri, isPrivate)) GeckoResult.deny() else null',
         '                PrivateTransport.blocked(request.uri, isPrivate,\n'
         '                    engine.shield is com.voidhorizon.browser.engine.ShieldStatus.Active)) GeckoResult.deny() else null'),
        ('            notice = if (isPrivate && error.code == WebRequestError.ERROR_HTTPS_ONLY) TabNotice.PrivateHttpBlocked\n'
         '                else TabNotice.LoadFailed(LoadFailure.from(error.code, error.category), error.code)',
         '            val kind = LoadFailure.from(error.code, error.category)\n'
         '            notice = if (isPrivate && privateHttpFailure(uri, kind)) TabNotice.PrivateHttpBlocked\n'
         '                else TabNotice.LoadFailed(kind, error.code)'),
        # A late initial about:blank page-stop can arrive between the http:// request and its
        # https:// redirect (phone trace, second private session), so only a commit ends it.
        ('        url = if (location == "about:blank") "" else location\n'
         '        restoringAddress = null\n',
         '        url = if (location == "about:blank") "" else location\n'
         '        restoringAddress = null\n'
         '        // BUG-052: a committed web page ends any private HTTPS upgrade; about:blank does not.\n'
         '        if (location.startsWith("https://") || location.startsWith("http://")) privateHttpEndpoint = null\n'),
    ]),
    ("app/src/main/res/values/strings.xml", [
        ('<string name="notice_private_http">HTTP exceptions are unavailable in private tabs. Use an HTTPS address.</string>',
         '<string name="notice_private_http">This site\\\'s secure (HTTPS) connection failed. Private tabs never fall back to unencrypted HTTP; HTTP exceptions are available only in normal tabs.</string>'),
    ]),
    ("app/src/test/java/com/voidhorizon/browser/browser/PrivateTransportTest.kt", [
        (JVM_TEST_OLD, JVM_TEST_NEW),
    ]),
    ("app/src/androidTest/java/com/voidhorizon/browser/HttpExceptionTest.kt", [
        ('    private fun loaded(tab: BrowserTab, run: String) {',
         '    /** BUG-052: a private http:// request first attempts HTTPS; report what the tab ended with. */\n'
         '    private fun privateRefused(tab: BrowserTab) {\n'
         '        runCatching { compose.waitUntil(30_000) { tab.notice != null && !tab.loading } }\n'
         '        compose.runOnIdle {\n'
         '            assertEquals("url=${tab.url} loading=${tab.loading}", TabNotice.PrivateHttpBlocked, tab.notice)\n'
         '        }\n'
         '    }\n\n'
         '    private fun loaded(tab: BrowserTab, run: String) {'),
        ('        compose.waitUntil(10_000) { private.notice == TabNotice.PrivateHttpBlocked }',
         '        privateRefused(private)'),
        ('        compose.waitUntil(10_000) { fresh.notice == TabNotice.PrivateHttpBlocked }',
         '        privateRefused(fresh)'),
    ]),
    ("tools/shield/src/private-transport.js", [
        (JS_OLD, JS_NEW),
    ]),
    ("tools/shield/src/background.js", [
        ('import { blocksPrivateTransport } from "./private-transport.js";',
         'import { privateTransport } from "./private-transport.js";'),
        ('    if (blocksPrivateTransport(details)) return { cancel: true };',
         '    const transport = privateTransport(details);\n    if (transport) return transport;'),
    ]),
    ("tools/shield/private-transport.test.mjs", [
        (NODE_TEST_OLD, NODE_TEST_NEW),
    ]),
])
