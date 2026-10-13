"""Use the strict non-search address resolver for persisted bookmark URLs (BUG-021)."""
from patch_support import apply

apply([("app/src/main/java/com/voidhorizon/browser/profile/Bookmarks.kt", [
    ("import com.voidhorizon.browser.browser.NavigationPolicy", "import com.voidhorizon.browser.browser.AddressInput\nimport com.voidhorizon.browser.browser.AddressResult\nimport com.voidhorizon.browser.browser.SearchProvider"),
    ('        return (scheme == "http" || scheme == "https") && NavigationPolicy.decide(url) == NavigationPolicy.Decision.Allow', '        return (scheme == "http" || scheme == "https") &&\n            AddressInput.resolve(url, SearchProvider.NONE) is AddressResult.Navigate'),
])])
