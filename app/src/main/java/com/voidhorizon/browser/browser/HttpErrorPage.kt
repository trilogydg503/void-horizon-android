package com.voidhorizon.browser.browser

import java.net.URI
import java.net.URLEncoder
import java.security.MessageDigest
import java.util.Base64
import org.mozilla.geckoview.WebRequestError

/** Trusted, self-contained Gecko error document. No native bridge, remote assets or certificate API. */
object HttpErrorPage {
    const val TITLE = "HTTP warning — VOID HORIZON"
    private const val SCRIPT = "document.getElementById('allow').addEventListener('click',function(e){if(!e.isTrusted)return;this.disabled=true;document.reloadWithHttpsOnlyException();});"
    private const val STYLE = "body{margin:0;padding:24px 24px 140px;background:#05080b;color:#e6edf1;font:18px sans-serif;line-height:1.5;overflow-wrap:anywhere}h1{font-size:24px}button{position:fixed;bottom:16px;left:16px;width:calc(100% - 32px);min-height:64px;padding:12px;background:#0b3d2e;color:#fff;border:2px solid #32dbb3;border-radius:8px;font:inherit}"

    fun origin(uri: String?): String? = runCatching {
        val parsed = URI(uri ?: return null)
        if (parsed.scheme?.lowercase() !in setOf("http", "https") || parsed.host.isNullOrEmpty() ||
            parsed.rawUserInfo != null || parsed.port !in -1..65535) return null
        val target = "http://${parsed.host.lowercase()}${if (parsed.port == -1) "" else ":${parsed.port}"}"
        if (AddressInput.resolve("$target/") !is AddressResult.Navigate) return null
        target
    }.getOrNull()

    fun forFailure(uri: String?, code: Int, privateMode: Boolean): String? {
        if (privateMode || code != WebRequestError.ERROR_HTTPS_ONLY) return null
        val origin = origin(uri) ?: return null
        val lifetime = "This also applies to this origin in other normal tabs until the browser process restarts. HTTP exceptions are unavailable in private tabs."
        val html = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'sha256-${hash(SCRIPT)}'; style-src 'sha256-${hash(STYLE)}'; base-uri 'none'; form-action 'none'">
<title>$TITLE</title><style>$STYLE</style></head><body>
<h1>HTTPS connection unavailable</h1><p>${escape(origin)}</p>
<p>HTTP is not encrypted. Someone on the network could read or change what you send and receive.</p>
<p>$lifetime Horizon Shield stays active. This does not allow invalid HTTPS certificates.</p>
<button id="allow" type="button">Allow HTTP until browser restart (normal tabs)</button>
<script>$SCRIPT</script></body></html>"""
        return "data:text/html;charset=utf-8," + URLEncoder.encode(html, "UTF-8").replace("+", "%20")
    }

    private fun hash(text: String): String = Base64.getEncoder().encodeToString(
        MessageDigest.getInstance("SHA-256").digest(text.toByteArray(Charsets.UTF_8)),
    )

    private fun escape(text: String): String = text.replace("&", "&amp;").replace("<", "&lt;")
        .replace(">", "&gt;").replace("\"", "&quot;").replace("'", "&#39;")
}
