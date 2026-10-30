"""Include the no-navigation/media import audit in every full phone run."""
from patch_support import apply
apply([('tools/release/run_phone_suite.py', [(
    "'list_selection','address_suggestions')", "'list_selection','address_suggestions','bookmark_import')",
)])])
