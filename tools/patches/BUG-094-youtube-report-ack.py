"""Wait for server-confirmed playing evidence before a fixture tab may close."""
from patch_support import apply

apply([
    ("tools/fixtures/youtube_controls_fixtures.py", [
        ('        "function rep(ev){counts[ev]=(counts[ev]||0)+1;let t=Math.round(v.currentTime);"\n'
         '        "document.title=\'ytc \'+RUN+\' t=\'+t+\' \'+Object.keys(counts).sort().map(k=>k+\'=\'+counts[k]).join(\' \');"\n'
         '        f"new Image().src=\'{third}/ok/ytc-report?run=\'+RUN+\'&ev=\'+ev+\'&t=\'+t+\'&paused=\'+v.paused+\'&n=\'+counts[ev];}}"\n',
         '        "let reportedPlaying=0;"\n'
         '        "function title(){document.title=\'ytc \'+RUN+\' t=\'+Math.round(v.currentTime)+\' \'+"\n'
         '        "Object.keys(counts).sort().map(k=>k+\'=\'+counts[k]).join(\' \')+\' reportedPlaying=\'+reportedPlaying;}"\n'
         '        "function rep(ev){counts[ev]=(counts[ev]||0)+1;let t=Math.round(v.currentTime);title();"\n'
         '        f"const url=\'{third}/ok/ytc-report?run=\'+RUN+\'&ev=\'+ev+\'&t=\'+t+\'&paused=\'+v.paused+\'&n=\'+counts[ev];"\n'
         '        "fetch(url,{credentials:\'omit\',cache:\'no-store\'}).then(r=>{if(!r.ok)throw Error(\'report failed\');return r.text();})"\n'
         '        ".then(()=>{if(ev===\'playing\'){reportedPlaying++;title();}}).catch(()=>{});}"\n'),
    ]),
    ("app/src/androidTest/java/com/voidhorizon/browser/YouTubeMediaControlsTest.kt", [
        ('        compose.waitUntil(20_000) { app.media().playing && MediaPlaybackService.running }\n',
         '        compose.waitUntil(20_000) { app.media().playing && MediaPlaybackService.running }\n'
         '        // BUG-094: playing locally is not proof the server received its report.\n'
         '        // The fixture publishes this only after the complete successful response.\n'
         '        compose.waitUntil(10_000) { Regex(" reportedPlaying=[1-9][0-9]*").containsMatchIn(tab.title) }\n'),
    ]),
])
