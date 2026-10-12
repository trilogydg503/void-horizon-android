package com.voidhorizon.browser.browser

import java.net.URI
import java.net.URISyntaxException

/**
 * Decides page-initiated top-level navigations (links, redirects, scripts).
 * Pure. External schemes (intent:, market:, tel:, mailto: …) are denied for
 * now: leaving the app needs an explicit "ask before leaving" flow (AGENTS.md
 * §11), which is a later slice. Nothing is ever auto-launched.
 */
object NavigationPolicy {
    sealed interface Decision {
        data object Allow : Decision
        data class DenySeparateNetwork(val network: AddressResult.Network) : Decision
        data class DenyExternalScheme(val scheme: String) : Decision
    }

    private val ENGINE_INTERNAL = setOf("about", "moz-extension", "blob", "data")

    fun decide(uri: String): Decision {
        val scheme = uri.substringBefore(':', missingDelimiterValue = "").lowercase()
        if (scheme == "http" || scheme == "https") {
            val host = try {
                URI(uri).host?.lowercase()
            } catch (e: URISyntaxException) {
                null
            }
            if (host != null) {
                if (host.endsWith(".onion")) return Decision.DenySeparateNetwork(AddressResult.Network.TOR)
                if (host.endsWith(".i2p")) return Decision.DenySeparateNetwork(AddressResult.Network.I2P)
            }
            return Decision.Allow
        }
        if (scheme in ENGINE_INTERNAL) return Decision.Allow
        return Decision.DenyExternalScheme(scheme.ifEmpty { "unknown" })
    }
}
