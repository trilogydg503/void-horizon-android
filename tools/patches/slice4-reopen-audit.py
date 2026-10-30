"""Register Slice 4 server evidence in full phone runs."""
from patch_support import apply
apply([('tools/release/run_phone_suite.py',[(
    "'link_menu','page_share')", "'link_menu','page_share','reopen_tabs')",
)])])
