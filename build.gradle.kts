plugins {
    alias(libs.plugins.android.application) apply false
    alias(libs.plugins.kotlin.compose) apply false
}

// BUG-122: without ANDROID_SERIAL these tasks use every connected phone, so the debug app would also
// land on (or be removed from) a phone that only has the daily app.
subprojects {
    tasks.matching { task -> listOf("install", "uninstall", "connected", "device").any(task.name::startsWith) }.configureEach {
        doFirst {
            check(!System.getenv("ANDROID_SERIAL").isNullOrBlank()) {
                "Choose the phone first: \$env:ANDROID_SERIAL = python tools\\device\\phone.py --test"
            }
        }
    }
}
