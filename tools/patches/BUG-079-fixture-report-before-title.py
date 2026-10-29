"""BUG-079: a fixture page's server report could be lost when a test closed the tab at once.

prompt_server.py pages set document.title ("done <case> <value>") and then fired an
Image beacon to /ok/report. A test that read the title as its last step closed the tab right
away, which could cancel the beacon before it was sent. The phone test passed, but the server
audit had no report (full run logs/phone-slice2-full: pr-color, pr-background). The title is
now set only after the beacon's response, so a test waiting for the title also waits for the
server to have logged the report.
"""
from patch_support import apply

apply([('tools/fixtures/prompt_server.py', [
    (
        "GET /ok/report beacon (the server-side evidence used by verify_page_prompts.py).\n",
        "GET /ok/report beacon (the server-side evidence used by verify_page_prompts.py). The title\n"
        "changes only after the server answered the beacon (BUG-079), so a test that waits for it\n"
        "cannot close the tab before the evidence is logged.\n",
    ),
    (
        "        \"function report(c,v){v=String(v);document.title='done '+c+' '+v;\"\n"
        "        \"new Image().src='/ok/report?run='+encodeURIComponent(RUN)+'&case='+encodeURIComponent(c)\"\n",
        "        \"function report(c,v){v=String(v);var i=new Image();\"\n"
        "        \"i.onload=i.onerror=function(){document.title='done '+c+' '+v;};\"\n"
        "        \"i.src='/ok/report?run='+encodeURIComponent(RUN)+'&case='+encodeURIComponent(c)\"\n",
    ),
])])
