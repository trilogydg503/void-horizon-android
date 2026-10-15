"""Keep private fallback truthful and reject stale subframe callbacks."""
from patch_support import apply

apply([("app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt", [
    ('            if (PrivateTransport.blocked(request.uri, isPrivate)) GeckoResult.deny() else null',
     '            if (!open || session !== this@BrowserTab.session ||\n                PrivateTransport.blocked(request.uri, isPrivate)) GeckoResult.deny() else null'),
    ('            notice = TabNotice.LoadFailed(LoadFailure.from(error.code, error.category), error.code)\n            val page = if (engine.shield',
     '            notice = if (isPrivate && error.code == WebRequestError.ERROR_HTTPS_ONLY) TabNotice.PrivateHttpBlocked\n                else TabNotice.LoadFailed(LoadFailure.from(error.code, error.category), error.code)\n            val page = if (engine.shield'),
])])
