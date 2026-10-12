// Phase 0 engine spike: Android System WebView. Bounded prototype, never released.
plugins {
    alias(libs.plugins.android.application)
}

android {
    namespace = "com.voidhorizon.spike.webview"
    compileSdk = 37

    defaultConfig {
        applicationId = "com.voidhorizon.spike.webview"
        minSdk = 26
        targetSdk = 37
        versionCode = 1
        versionName = "0.0.1-spike"
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
}

dependencies {
    implementation(libs.androidx.webkit)

    testImplementation(libs.junit)
}
