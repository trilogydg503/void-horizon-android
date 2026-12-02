"""BUG-113 pop-up rule fixtures (desktop BUG-141 parity), served on both fixture ports.

Opener pages live on 127.0.0.1:8712 (/popup-case.html?run=R&case=C). The top emerald button (a real
tap in PopupRulesTest) opens a window on localhost:8711, a third party. The debug rule
`||localhost^*/popup-ad/$popup,third-party` must refuse every /popup-ad/ target, so the server never
sees a /popup-ad/ request for those runs (verify_popup_rules.py):

- direct:   window.open(/popup-ad/direct)                    refused before a tab exists
- link:     <a target=_blank href=/popup-ad/link>             refused before a tab exists
- blank:    window.open('') then location = /popup-ad/blank   tab opens, its navigation is refused, tab closes
            (before BUG-114 was fixed, window.open('') itself was refused)
- redirect: window.open(/popup-hop) -> 302 /popup-ad/redirect tab opens, the hop is refused, tab closes
- ok:       window.open(/popup-ok.html)                       allowed: a tab with that page
- intent, onion, i2p: window.open to an app link or a separate network (BUG-115): refused with a notice;
  a private tab gets a hidden throwaway window, so window.open returns a window there
The page title reports what window.open returned ("opened" or "null"; "clicked" for the link)."""
from urllib.parse import parse_qs, urlsplit

AD = "http://localhost:8711"
BUTTON = ("display:block;width:100%;height:220px;font-size:26px;background:#0b3d2e;color:#fff;"
          "border:0;text-align:center;line-height:220px;text-decoration:none;font-family:sans-serif")


def _run(query):
    return "".join(c for c in query.get("run", ["none"])[0] if c.isalnum())[:40] or "none"


def opener_page(run, case):
    actions = {
        "direct": f"report(window.open('{AD}/popup-ad/direct?run={run}','_blank'))",
        "blank": f"var w=window.open('','_blank');if(w){{w.location.href='{AD}/popup-ad/blank?run={run}';}}report(w)",
        "redirect": f"report(window.open('{AD}/popup-hop?run={run}','_blank'))",
        "ok": f"report(window.open('{AD}/popup-ok.html?run={run}','_blank'))",
        "intent": "report(window.open('intent://example.com/#Intent;scheme=https;package=com.example.none;end','_blank'))",
        "onion": f"report(window.open('http://vhfixture{run.lower()}.onion/x','_blank'))",
        "i2p": f"report(window.open('https://vhfixture{run.lower()}.i2p/x','_blank'))",
        "hopi2p": f"report(window.open('{AD}/popup-hop-i2p?run={run}','_blank'))",
    }
    if case == "link":
        control = (f"<a id='go' target='_blank' style='{BUTTON}' href='{AD}/popup-ad/link?run={run}' "
                   f"onclick=\"document.title='popup {run} clicked'\">pop-up link</a>")
    elif case in actions:
        control = f"<button id='go' style='{BUTTON}' onclick=\"{actions[case]}\">pop-up {case}</button>"
    else:
        control = "<p>unknown case</p>"
    return (
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width, initial-scale=1'>"
        f"<title>popup {run} ready</title>"
        "<style>body{margin:0;background:#05080b;color:#e6edf1;font:16px sans-serif}</style></head><body>"
        f"{control}<script>function report(w){{document.title='popup {run} '+(w?'opened':'null');}}</script>"
        "</body></html>"
    ).encode()


def simple_page(title):
    return (f"<!doctype html><meta name='viewport' content='width=device-width,initial-scale=1'>"
            f"<title>{title}</title><p>{title}</p>").encode()


def response(full_path):
    """(status, content type, body, headers) for a pop-up fixture path with its query, else None."""
    parts = urlsplit(full_path)
    query = parse_qs(parts.query)
    run = _run(query)
    if parts.path == "/popup-case.html":
        case = query.get("case", [""])[0]
        return 200, "text/html; charset=utf-8", opener_page(run, case if case.isalnum() else ""), {}
    if parts.path.startswith("/popup-ad/"):
        return 200, "text/html; charset=utf-8", simple_page(f"popup-ad {run}"), {}
    if parts.path == "/popup-ok.html":
        return 200, "text/html; charset=utf-8", simple_page(f"popup-ok {run}"), {}
    if parts.path == "/popup-hop-i2p":
        return 302, "text/plain", b"", {"Location": f"http://vhfixture{run.lower()}.i2p/x"}
    if parts.path == "/popup-hop":
        return 302, "text/plain", b"", {"Location": f"{AD}/popup-ad/redirect?run={run}"}
    return None
