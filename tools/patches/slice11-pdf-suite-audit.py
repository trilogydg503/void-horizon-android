"""Require PDF server evidence in the full phone gate."""
from patch_support import apply

apply([
    ("tools/release/run_phone_suite.py", [
        ("'image_actions','youtube_video_ads','save_as')", "'image_actions','youtube_video_ads','save_as','pdf_viewer')"),
    ]),
])
