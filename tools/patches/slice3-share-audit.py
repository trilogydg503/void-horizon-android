"""Register Slice 3's additional document-count and media audit (same 8724 fixture)."""
from patch_support import apply
apply([('tools/release/run_phone_suite.py', [(
    "'frame_probe','page_prompts','link_menu')",
    "'frame_probe','page_prompts','link_menu','page_share')",
)])])
