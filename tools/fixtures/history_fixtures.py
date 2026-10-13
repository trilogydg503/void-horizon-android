"""History fixture pages (first-party server, http://localhost:8711/history/...).

  /history/page.html?run=R      plain page, title "history R"
  /history/hop?run=R            302 -> /history/landed.html (redirect source must not be recorded)
  /history/landed.html?run=R    redirect target, title "history landed R"
  /history/framed.html?run=R    top page with an iframe of /history/inner.html (subframe not recorded)
  /history/inner.html?run=R     the subframe document
  /history/spa.html?run=R       history.pushState to /history/spa-next.html after load, title follows
  /history/hostile.html?run=R   title with line breaks, bidi override and 600 characters

Every response is no-store; the server's request log records each one.
"""
import html


def _page(title, body=""):
    return ("<!doctype html><html lang='en'><head><meta charset='utf-8'>"
            "<meta name='viewport' content='width=device-width, initial-scale=1'>"
            f"<title>{html.escape(title)}</title>"
            "<style>body{margin:0;padding:16px;background:#05080b;color:#e6edf1;font:18px sans-serif}</style>"
            f"</head><body><p>{html.escape(title)}</p>{body}</body></html>").encode()


def history_response(path, run, first):
    """Return (status, content type, body, headers) for a /history/ path."""
    html_type = "text/html; charset=utf-8"
    if path == "/history/page.html":
        return 200, html_type, _page(f"history {run}"), {}
    if path == "/history/hop":
        return 302, "text/plain", b"", {"Location": f"{first}/history/landed.html?run={run}"}
    if path == "/history/landed.html":
        return 200, html_type, _page(f"history landed {run}"), {}
    if path == "/history/framed.html":
        frame = f"<iframe src='{first}/history/inner.html?run={run}' title='inner' width='300' height='120'></iframe>"
        return 200, html_type, _page(f"history framed {run}", frame), {}
    if path == "/history/inner.html":
        return 200, html_type, _page(f"history inner {run}"), {}
    if path in ("/history/spa.html", "/history/spa-next.html"):
        script = ("<script>"
                  "if (location.pathname.endsWith('/spa.html')) setTimeout(function () {"
                  f"history.pushState({{}}, '', '/history/spa-next.html?run={run}');"
                  f"document.title = 'history spa-next {run}';"
                  "}, 500);"
                  "</script>")
        return 200, html_type, _page(f"history spa {run}", script), {}
    if path == "/history/hostile.html":
        title = f"history hostile {run}\n\tline‮evil " + "x" * 600
        return 200, html_type, _page(title), {}
    return 404, "text/plain", b"not found\n", {}
