"""End -> one-second interval countdown -> next track, with observed events.

BUG-125 runs: late105 pauses just before the end, then drops the media (the engine reports only a
pause); mid105 pauses mid-track and stays there.
"""


def response(run, third):
    body = """<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1">
<title>chain RUN idle</title><style>body{margin:0;background:#05080b;color:white}
button{width:100%;height:220px;background:#0b3d2e;color:white;font-size:28px}</style>
<button>Play chain</button><video src="/youtube-controls.wav" preload="auto"></video>
<script>
const v=document.querySelector('video'),ms=navigator.mediaSession,chainId='RUN';
let track=1,idle=false;
const idleGuard=IDLE_GUARD,longRun=LONG_FLAG,heavy=HEAVY_FLAG;
function report(event){document.title='chain RUN '+event;
 fetch('THIRD/ok/chain-report?run=RUN&ev='+event,{credentials:'omit',cache:'no-store'});}
function position(){if(Number.isFinite(v.duration))ms.setPositionState({duration:v.duration,
 position:v.currentTime,playbackRate:v.playbackRate});}
ms.setActionHandler('play',()=>v.play());ms.setActionHandler('pause',()=>v.pause());
ms.setActionHandler('stop',()=>{v.pause();v.currentTime=0;});
ms.metadata=new MediaMetadata({title:'Chain fixture'});
v.addEventListener('playing',()=>{position();report('playing'+track);
 if(track===1&&idleGuard)setTimeout(()=>{idle=true;report('idle');},3000);});
window.addEventListener('user-activity',()=>{idle=false;report('activity');});
window.addEventListener('focus',()=>{idle=false;});
v.addEventListener('timeupdate',position);
let left1=false;
if(chainId.startsWith('late105')||chainId.startsWith('mid105'))v.addEventListener('timeupdate',()=>{
 const late=chainId.startsWith('late105');
 if(left1||track!==1||v.currentTime<(late?v.duration-0.6:57))return;
 left1=true;v.pause();if(late)setTimeout(finish,500);});
v.addEventListener('pause',()=>{if(!v.ended&&v.currentSrc)report('paused'+track);});
v.addEventListener('ended',()=>{if(!left1||track!==1)finish();});
function finish(){report('ended'+track);let left=longRun&&!heavy?30:10;
 if(heavy)setInterval(()=>{const s=performance.now();while(performance.now()-s<300);},500);
 v.removeAttribute('src');v.load();ms.metadata=null;ms.playbackState='none';
 if(chainId.startsWith('solo105'))return;
 const countdown=setInterval(()=>{if(idle)return;report('tick'+left);if(--left)return;clearInterval(countdown);
 report('countdown');track++;ms.metadata=new MediaMetadata({title:'Chain fixture'});
 v.src='/youtube-controls.wav';v.play().catch(()=>report('refused'));},1000);}
document.querySelector('button').onclick=()=>{if(longRun){v.loop=true;v.currentTime=0;
 setTimeout(()=>{v.loop=false;v.currentTime=v.duration-3;},75000);}else v.currentTime=55;
 v.play();};
</script>""".replace("RUN", run).replace("THIRD", third).replace(
        "IDLE_GUARD", "true" if run.startswith("idle105") else "false").replace(
        "LONG_FLAG", "true" if run.startswith("long105") else "false").replace(
        "HEAVY_FLAG", "true" if "heavy" in run else "false")
    return 200, "text/html; charset=utf-8", body.encode(), {}
