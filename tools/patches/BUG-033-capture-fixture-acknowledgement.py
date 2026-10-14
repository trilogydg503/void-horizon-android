"""Publish readiness after the server acknowledges every denial event."""
from patch_support import apply

apply([("tools/fixtures/capture_permission_server.py", [(
    '            "function report(event){document.title=\'capture \'+run+\': \'+event;"\n'
    '            "fetch(\'/report?run=\'+run+\'&event=\'+encodeURIComponent(event));}"',
    '            "async function report(event){await fetch(\'/report?run=\'+run+\'&event=\'+encodeURIComponent(event));"\n'
    '            "document.title=\'capture \'+run+\': \'+event;}"',
), (
    '            "document.getElementById(\'location\').onclick=()=>{navigator.geolocation.getCurrentPosition(()=>report(\'location-granted\'),"\n'
    '            "e=>report(\'location-denied-\'+e.code));Notification.requestPermission().then(v=>"\n'
    '            "fetch(\'/report?run=\'+run+\'&event=notification-\'+v));};"',
    '            "document.getElementById(\'location\').onclick=async()=>{"\n'
    '            "const geo=new Promise(resolve=>navigator.geolocation.getCurrentPosition(()=>resolve(\'location-granted\'),"\n'
    '            "e=>resolve(\'location-denied-\'+e.code)));"\n'
    '            "const notification=Notification.requestPermission().then(v=>fetch(\'/report?run=\'+run+\'&event=notification-\'+v));"\n'
    '            "const [event]=await Promise.all([geo,notification]);await report(event);};"',
)])])
