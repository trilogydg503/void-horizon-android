"""YouTube-controls fixture: report which Media Session handlers the injected fallback declares.

The page wraps MediaSession.prototype.setActionHandler before any media plays. The
shipped fallback (MAIN world, injected at document_start) only declares handlers on
a media event, so its calls pass through the wrapper and reach the server log as
`ev=handler-<action>`. A script running in an isolated world would bypass the page's
wrapper and leave no trace, which tells injection failures and world mismatches apart.
"""
from patch_support import apply

apply([("tools/fixtures/youtube_controls_fixtures.py", [
    ("        \"ms.metadata=new MediaMetadata({title:'YouTube controls fixture',artist:'VOID fixture'});\"\n",
     "        \"const sah=MediaSession.prototype.setActionHandler;\"\n"
     "        \"MediaSession.prototype.setActionHandler=function(a,h){if(a!=='play'&&a!=='pause')\"\n"
     "        f\"new Image().src='{third}/ok/ytc-report?run='+RUN+'&ev=handler-'+a+'&on='+(h!==null);\"\n"
     "        \"return sah.call(this,a,h);};\"\n"
     "        \"ms.metadata=new MediaMetadata({title:'YouTube controls fixture',artist:'VOID fixture'});\"\n"),
])])
