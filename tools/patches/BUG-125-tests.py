"""BUG-125 regression tests: a hidden track whose end the engine reports only as "paused".

Gecko's "stopped" report depends on message timing, so the random failure cannot be a regression test.
The late105 fixture page pauses just before its end and then drops the media, which gives the app the
same callbacks every time: onPause, then nothing. mid105 pauses mid-track and must stay paused.
"""
from patch_support import apply

apply([
    ("tools/fixtures/youtube_chain_fixtures.py", [
        ('''"""End -> one-second interval countdown -> next track, with observed events."""
''', '''"""End -> one-second interval countdown -> next track, with observed events.

BUG-125 runs: late105 pauses just before the end, then drops the media (the engine reports only a
pause); mid105 pauses mid-track and stays there.
"""
'''),
        ('''v.addEventListener('timeupdate',position);
''', '''v.addEventListener('timeupdate',position);
let left1=false;
if(chainId.startsWith('late105')||chainId.startsWith('mid105'))v.addEventListener('timeupdate',()=>{
 const late=chainId.startsWith('late105');
 if(left1||track!==1||v.currentTime<(late?v.duration-0.6:57))return;
 left1=true;v.pause();if(late)setTimeout(finish,500);});
'''),
        ('''v.addEventListener('ended',()=>{report('ended'+track);let left=''',
         '''v.addEventListener('ended',()=>{if(!left1||track!==1)finish();});
function finish(){report('ended'+track);let left='''),
        ('''v.play().catch(()=>report('refused'));},1000);});
''', '''v.play().catch(()=>report('refused'));},1000);}
'''),
    ]),
    ("app/src/androidTest/java/com/voidhorizon/browser/YouTubeBackgroundChainTest.kt", [
        ('''import android.content.Intent
''', '''import android.content.Intent
import android.media.session.MediaController
'''),
        ('''    @Test fun handoffExpiresWithoutANextTrack() = chain(run = "solo105")
''', '''    @Test fun handoffExpiresWithoutANextTrack() = chain(run = "solo105")

    /** The engine reports this track's end only as a pause, every time. */
    @Test fun bug125AnEndReportedOnlyAsAPauseStillGetsTheNextTrack() = chain(run = "late105")

    @Test fun bug125APageThatPausesMidTrackStaysPaused() = chain(run = "mid105")

    @Test fun bug125AUserPauseNearTheEndIsNotAnEnding() = chain(run = "solo105", pauseNearEnd = true)
'''),
        ('''        returnInHandoff: Boolean = false,
''', '''        returnInHandoff: Boolean = false,
        pauseNearEnd: Boolean = false,
'''),
        ('''            waitFor(12_000) { tab.title.endsWith("ended1") }
''', '''            if (pauseNearEnd) {
                val card = MediaController(compose.activity, app.media().sessionToken)
                waitFor(12_000) {
                    val state = card.playbackState
                    val near = state != null && app.media().playing &&
                        state.position + SystemClock.elapsedRealtime() - state.lastPositionUpdateTime >= 59_150
                    if (near) app.media().onNotificationAction(MediaPlaybackService.ACTION_PAUSE)
                    near
                }
            }
            if (pauseNearEnd || run == "mid105") {
                waitFor(12_000) { tab.title.endsWith("paused1") }
                SystemClock.sleep(4_000)
                instrumentation.runOnMainSync {
                    assertTrue("a pause was taken for an ending", app.media().active)
                    assertTrue(!app.media().playing && MediaPlaybackService.running)
                    assertTrue(tab.title.endsWith("paused1"))
                }
                return
            }
            waitFor(12_000) { tab.title.endsWith("ended1") }
'''),
    ]),
])
