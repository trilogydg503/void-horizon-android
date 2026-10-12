package com.voidhorizon.browser.engine

import android.content.Context
import org.json.JSONObject

/** Loads the engine prefs from assets/gecko/engine-prefs.json (the single source of truth). */
object EnginePrefsAsset {
    const val PATH = "gecko/engine-prefs.json"

    fun load(context: Context): List<EnginePref> {
        val text = context.assets.open(PATH).bufferedReader(Charsets.UTF_8).use { it.readText() }
        val prefs = JSONObject(text).getJSONArray("prefs")
        return (0 until prefs.length()).map { i ->
            val entry = prefs.getJSONObject(i)
            val value = when (val raw = entry.get("value")) {
                is Boolean, is Int, is String -> raw
                is Long -> raw
                else -> throw IllegalStateException("unsupported value for ${entry.getString("name")}")
            }
            EnginePref(entry.getString("name"), value)
        }
    }
}
