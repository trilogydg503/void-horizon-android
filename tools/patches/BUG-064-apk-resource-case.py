"""Android resource names inside the APK are case-sensitive; never extracted."""
from patch_support import apply
apply([('tools/release/candidate_preflight.py', [('''        require(len(names) == len({n.casefold() for n in names}), "Duplicate/case-colliding APK members")''', '''        require(len(names) == len(set(names)), "Duplicate APK members")
        # AAPT/R8 legitimately emits res/zR.png and res/zr.png. Android ZIP lookup
        # is case-sensitive and this inspector never extracts members on Windows.
        reviewed_names = [n for n in names if not n.startswith("res/")]
        require(len(reviewed_names) == len({n.casefold() for n in reviewed_names}),
                "Case-colliding non-resource APK members")''')])])
