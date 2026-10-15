"""No warning-page promise when Shield is unavailable; keep private transport wording scoped."""
from patch_support import apply

apply([("app/src/main/res/values/strings.xml", [
    ('The HTTPS connection failed. The page below explains the option to allow unencrypted HTTP for this site for this browser session.',
     'The HTTPS connection failed. HTTP access requires the warning page and active Horizon Shield. Private tabs do not offer HTTP exceptions.'),
    ('HTTP exceptions are unavailable in private tabs. Use an HTTPS address. Unencrypted HTTP and WebSocket requests are blocked in private browsing.',
     'HTTP exceptions are unavailable in private tabs. Use an HTTPS address.'),
])])
