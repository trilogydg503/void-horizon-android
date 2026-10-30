"""Report the actual selected list names in site status and update disclosure."""
from patch_support import apply
apply([
    ('app/src/main/java/com/voidhorizon/browser/ui/ShieldPanel.kt', [
        ('''                Text(stringResource(when {
                    page.off -> R.string.shield_mode_off
                    engine.updates.lists?.strict == true -> R.string.shield_mode_strict
                    else -> R.string.shield_mode_balanced
                }),''', '''                Text(if (page.off) stringResource(R.string.shield_mode_off) else
                    stringResource(if (engine.updates.lists?.strict == true) R.string.shield_level_strict else R.string.shield_level_balanced) +
                        " · " + engine.updates.lists?.lists.orEmpty().joinToString(" + ") { it.title },'''),
    ]),
    ('app/src/main/res/values/strings.xml', [
        ('Ads and trackers: EasyList, EasyPrivacy and the uBlock YouTube rules.',
         'Uses your enabled ads and tracker lists, plus the uBlock YouTube rules.'),
        ('Checks EasyList and EasyPrivacy at easylist.to over HTTPS when they are older than their update period (4 days),',
         'Checks only enabled lists used by the current protection level at easylist.to over HTTPS when they are older than their update period (1–7 days),'),
    ]),
])
