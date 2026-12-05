// AGP 9 provides built-in Kotlin; org.jetbrains.kotlin.android is not applied.
plugins {
    alias(libs.plugins.android.application)
    alias(libs.plugins.kotlin.compose)
}

android {
    namespace = "com.voidhorizon.browser"
    // GeckoView 158 AAR metadata requires compileSdk 37.2.
    compileSdk {
        version = release(37) {
            minorApiLevel = 2
        }
    }

    defaultConfig {
        applicationId = "com.voidhorizon.browser"
        minSdk = 26
        targetSdk = 37
        versionCode = 17
        versionName = "0.1.16"
        // The bundled engine version, compared by the tap-only engine update check.
        buildConfigField("String", "GECKOVIEW_VERSION", "\"${libs.versions.geckoview.get()}\"")

        testInstrumentationRunner = "com.voidhorizon.browser.ProfileSafeRunner"
        // Tests run in the owner's real profile: remove the history entries a run's fixture visits create
        // and put the owner's saved tabs back (BUG-028). One listener only: a comma-separated value
        // keeps just its first entry in this setup.
        testInstrumentationRunnerArguments["listener"] = "com.voidhorizon.browser.FixtureHistoryCleanup"

        ndk {
            // The pinned GeckoView artifact is arm64-v8a only (test phone: Pixel 9a).
            abiFilters += "arm64-v8a"
        }
    }

    buildTypes {
        debug {
            // Lets a debug build sit beside a future release build on the phone.
            applicationIdSuffix = ".debug"
            versionNameSuffix = "-debug"
        }
        // YouTube live canary (tools/canary): own package and throwaway data next to the owner's
        // apps; release Shield rules (main assets) plus the test-only probe in src/canary.
        create("canary") {
            initWith(getByName("debug"))
            applicationIdSuffix = ".canary"
            versionNameSuffix = "-canary"
            matchingFallbacks += "debug"
        }
        release {
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro",
            )
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    buildFeatures {
        compose = true
        buildConfig = true
    }
}

dependencies {
    implementation(libs.androidx.core)
    implementation(libs.androidx.activity.compose)
    implementation(platform(libs.androidx.compose.bom))
    implementation(libs.androidx.compose.ui)
    implementation(libs.androidx.compose.ui.tooling.preview)
    implementation(libs.androidx.compose.material3)
    implementation(libs.geckoview.arm64)

    debugImplementation(libs.androidx.compose.ui.tooling)
    debugImplementation(libs.androidx.compose.ui.test.manifest)

    testImplementation(libs.junit)

    androidTestImplementation(platform(libs.androidx.compose.bom))
    androidTestImplementation(libs.androidx.compose.ui.test.junit4)
    androidTestImplementation(libs.androidx.test.ext.junit)
    androidTestImplementation(libs.androidx.test.runner)
    androidTestImplementation(libs.androidx.test.espresso.core)
}
