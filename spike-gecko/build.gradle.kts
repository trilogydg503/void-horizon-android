// Phase 0 engine spike: GeckoView. Bounded prototype, never released.
plugins {
    alias(libs.plugins.android.application)
}

android {
    namespace = "com.voidhorizon.spike.gecko"
    // GeckoView 158 AAR metadata requires compileSdk 37.2.
    compileSdk {
        version = release(37) {
            minorApiLevel = 2
        }
    }

    defaultConfig {
        applicationId = "com.voidhorizon.spike.gecko"
        minSdk = 26
        targetSdk = 37
        versionCode = 1
        versionName = "0.0.1-spike"
        ndk {
            // Test phone (Pixel 9a) is arm64; the dependency is the arm64-only AAR.
            abiFilters += "arm64-v8a"
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
}

dependencies {
    implementation(libs.geckoview.arm64)

    testImplementation(libs.junit)
}
