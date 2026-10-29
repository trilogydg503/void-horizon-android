"""BUG-081: image decode/network errors do not prove fixture delivery. Require HTTP 204."""
from patch_support import apply

apply([
    ('tools/fixtures/prompt_server.py', [(
        '        "function report(c,v){v=String(v);var i=new Image();"\n'
        '        "i.onload=i.onerror=function(){document.title=\'done \'+c+\' \'+v;};"\n'
        '        "i.src=\'/ok/report?run=\'+encodeURIComponent(RUN)+\'&case=\'+encodeURIComponent(c)"\n'
        '        "+\'&value=\'+encodeURIComponent(v);}"',
        '        "function report(c,v){v=String(v);fetch(\'/ok/report?run=\'+encodeURIComponent(RUN)"\n'
        '        "+\'&case=\'+encodeURIComponent(c)+\'&value=\'+encodeURIComponent(v),{cache:\'no-store\'})"\n'
        '        ".then(function(r){if(r.status===204)document.title=\'done \'+c+\' \'+v;}).catch(function(){});}"'
    )]),
    ('tools/fixtures/context_server.py', [(
        '        "function beacon(c,v,done){var i=new Image();if(done)i.onload=i.onerror=done;"\n'
        '        "i.src=\'/ok/report?run=\'+encodeURIComponent(RUN)+\'&case=\'"\n'
        '        "+encodeURIComponent(c)+\'&value=\'+encodeURIComponent(String(v));}"',
        '        "function beacon(c,v,done){fetch(\'/ok/report?run=\'+encodeURIComponent(RUN)+\'&case=\'"\n'
        '        "+encodeURIComponent(c)+\'&value=\'+encodeURIComponent(String(v)),{cache:\'no-store\'})"\n'
        '        ".then(function(r){if(r.status===204&&done)done();}).catch(function(){});}"'
    )]),
])
