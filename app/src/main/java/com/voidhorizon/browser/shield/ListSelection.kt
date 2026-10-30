package com.voidhorizon.browser.shield

import org.json.JSONObject

/** Fixed reviewed lists only. Keep at least one ads/tracker list; uBO is always included. */
data class ListSelection(val easylist: Boolean = true, val easyprivacy: Boolean = true, val fanboy: Boolean = true) {
    val valid: Boolean get() = easylist || easyprivacy
    fun json(): JSONObject = JSONObject().put("easylist", easylist).put("easyprivacy", easyprivacy).put("fanboy", fanboy)

    companion object {
        fun decode(json: JSONObject?): ListSelection? {
            json ?: return null
            if (json.length() != 3 || listOf("easylist", "easyprivacy", "fanboy").any { json.opt(it) !is Boolean }) return null
            return ListSelection(json.getBoolean("easylist"), json.getBoolean("easyprivacy"), json.getBoolean("fanboy"))
                .takeIf { it.valid }
        }
    }
}
