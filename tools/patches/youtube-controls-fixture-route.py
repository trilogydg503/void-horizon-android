"""Serve the new debug-only YouTube media fixture through the existing loopback server."""
from patch_support import apply

apply([("tools/fixtures/shield_fixture_server.py", [
    ("            controls = media_controls_response(p, query, run, THIRD)\n",
     "            from youtube_controls_fixtures import response as youtube_controls_response\n"
     "            youtube_controls = youtube_controls_response(p, run, THIRD)\n"
     "            if youtube_controls is not None:\n"
     "                return self.send(*youtube_controls)\n"
     "            controls = media_controls_response(p, query, run, THIRD)\n"),
])])
