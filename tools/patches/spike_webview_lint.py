"""Patch: clear lint findings in the WebView spike.

- Drop WebViewFeature.REQUESTED_WITH_HEADER_ALLOW_LIST (deprecated and
  RestrictedApi in androidx.webkit 1.17.1; lint error).
- Implement onRenderProcessGone so a renderer crash/OOM kill destroys only the
  affected WebView instead of crashing the app (lint
  MissingOnRenderProcessGone). Logged as RENDERER_GONE for the spike findings.

Preflights every hunk before writing; already-applied is a no-op; mixed or
unknown state aborts with no writes.

Usage (PowerShell, from the repo root):
    python tools\\patches\\spike_webview_lint.py
"""
import os
import sys
import tempfile
from pathlib import Path

TARGET = Path("spike-webview") / "src" / "main" / "java" / "com" / "voidhorizon" / "spike" / "webview" / "SpikeActivity.kt"

HUNKS = [
    (
        "            WebViewFeature.SAFE_BROWSING_ENABLE,\n"
        "            WebViewFeature.REQUESTED_WITH_HEADER_ALLOW_LIST,\n"
        "        )\n",
        "            WebViewFeature.SAFE_BROWSING_ENABLE,\n"
        "        )\n",
    ),
    (
        "import android.webkit.CookieManager\n",
        "import android.webkit.CookieManager\n"
        "import android.webkit.RenderProcessGoneDetail\n",
    ),
    (
        "        override fun onPageFinished(view: WebView, url: String) {\n"
        "            Log.i(TAG, \"FINISHED view=$label url=$url\")\n"
        "        }\n",
        "        override fun onPageFinished(view: WebView, url: String) {\n"
        "            Log.i(TAG, \"FINISHED view=$label url=$url\")\n"
        "        }\n"
        "\n"
        "        override fun onRenderProcessGone(view: WebView, detail: RenderProcessGoneDetail): Boolean {\n"
        "            Log.w(TAG, \"RENDERER_GONE view=$label crashed=${detail.didCrash()}\")\n"
        "            container.removeView(view)\n"
        "            webViews.remove(view)\n"
        "            view.destroy()\n"
        "            return true\n"
        "        }\n",
    ),
]


def plan(text, newline):
    states = []
    for old, new in HUNKS:
        old_n, new_n = old.replace("\n", newline), new.replace("\n", newline)
        # After-state first; for the removal hunk "applied" means the old block is gone.
        if text.count(new_n) == 1 and text.count(old_n) == 0:
            states.append("applied")
            continue
        if old_n in new_n and text.count(new_n) == 1:
            states.append("applied")
            continue
        count = text.count(old_n)
        if count != 1:
            raise SystemExit(f"ABORT: anchor matched {count} times, expected 1: {old.strip()[:60]!r}")
        states.append("pending")
    if all(s == "applied" for s in states):
        return None
    if any(s == "applied" for s in states):
        raise SystemExit(f"ABORT: partially applied ({states}); refusing mixed state")
    for old, new in HUNKS:
        text = text.replace(old.replace("\n", newline), new.replace("\n", newline), 1)
    return text


def main():
    if not TARGET.is_file():
        print(f"ABORT: missing {TARGET}")
        return 1
    text = TARGET.read_bytes().decode("utf-8")
    newline = "\r\n" if "\r\n" in text else "\n"
    try:
        new_text = plan(text, newline)
    except SystemExit as exc:
        print(exc)
        return 1
    if new_text is None:
        print(f"already applied: {TARGET}")
        return 0
    fd, tmp = tempfile.mkstemp(dir=TARGET.parent, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
            fh.write(new_text)
        os.replace(tmp, TARGET)
    except OSError as exc:
        if os.path.exists(tmp):
            os.remove(tmp)
        print(f"WRITE FAILED: {TARGET}: {exc}")
        return 1
    print(f"patched {TARGET}: {len(HUNKS)} hunk(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
