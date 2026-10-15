package com.voidhorizon.browser.ui

import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.layout.Layout
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.unit.Constraints
import androidx.compose.ui.unit.constrainHeight
import androidx.compose.ui.unit.dp

/**
 * Five stable children: back, forward, address, reload/stop, tabs. Only measurement/placement
 * changes on resize or text scaling; the address editor keeps its composition and focus.
 */
@Composable
fun ResponsiveToolbar(modifier: Modifier = Modifier, content: @Composable () -> Unit) {
    val largeText = LocalDensity.current.fontScale > 1.3f
    Layout(content = content, modifier = modifier) { children, constraints ->
        check(children.size == 5 && constraints.hasBoundedWidth)
        val width = constraints.maxWidth
        val iconWidth = 48.dp.roundToPx()
        val compact = largeText || width < 360.dp.roundToPx()
        val iconConstraints = Constraints(minWidth = iconWidth, maxWidth = iconWidth, minHeight = iconWidth)
        val back = children[0].measure(iconConstraints)
        val forward = children[1].measure(iconConstraints)
        val reload = children[3].measure(iconConstraints)
        val tabs = children[4].measure(iconConstraints)
        val addressWidth = (width - (if (compact) iconWidth else 4 * iconWidth)).coerceAtLeast(0)
        val address = children[2].measure(Constraints.fixedWidth(addressWidth))
        val topHeight = if (compact) maxOf(address.height, tabs.height)
            else maxOf(address.height, tabs.height, back.height, forward.height, reload.height)
        val navigationHeight = if (compact) maxOf(back.height, forward.height, reload.height) else 0
        layout(width, constraints.constrainHeight(topHeight + navigationHeight)) {
            if (compact) {
                address.placeRelative(0, (topHeight - address.height) / 2)
                tabs.placeRelative(addressWidth, (topHeight - tabs.height) / 2)
                back.placeRelative(0, topHeight + (navigationHeight - back.height) / 2)
                forward.placeRelative(iconWidth, topHeight + (navigationHeight - forward.height) / 2)
                reload.placeRelative(2 * iconWidth, topHeight + (navigationHeight - reload.height) / 2)
            } else {
                back.placeRelative(0, (topHeight - back.height) / 2)
                forward.placeRelative(iconWidth, (topHeight - forward.height) / 2)
                address.placeRelative(2 * iconWidth, (topHeight - address.height) / 2)
                reload.placeRelative(2 * iconWidth + addressWidth, (topHeight - reload.height) / 2)
                tabs.placeRelative(3 * iconWidth + addressWidth, (topHeight - tabs.height) / 2)
            }
        }
    }
}
