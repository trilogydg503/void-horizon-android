package com.voidhorizon.browser.browser

import com.voidhorizon.browser.browser.LinkMenu.Action
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class LinkMenuTest {
    @Test fun webLinksOpenAndCopyAndPrivateTabsOnlyOpenPrivateTabs() {
        val menu = LinkMenu.from("https://Example.COM:8443/a?b=1#c", "  Read\n more  ", null)!!
        assertEquals("https://example.com:8443/a?b=1#c", menu.openLink)
        assertEquals("example.com:8443", menu.heading)
        assertEquals("Read more", menu.linkText)
        assertEquals(listOf(Action.OPEN_TAB, Action.OPEN_PRIVATE_TAB, Action.COPY_LINK, Action.COPY_LINK_TEXT), menu.actions(false))
        assertEquals(listOf(Action.OPEN_PRIVATE_TAB, Action.COPY_LINK, Action.COPY_LINK_TEXT), menu.actions(true))
        assertEquals("https://Example.COM:8443/a?b=1#c", LinkMenu.copyText(menu.link!!))
    }

    @Test fun credentialsInALinkNeverReachTheHeadingOrTheOpenedAddress() {
        val menu = LinkMenu.from("http://bank.example@evil.example/login", "", null)!!
        assertEquals("evil.example", menu.heading)
        assertEquals("http://evil.example/login", menu.openLink)
        assertEquals(listOf(Action.OPEN_TAB, Action.OPEN_PRIVATE_TAB, Action.COPY_LINK), menu.actions(false))
    }

    @Test fun scriptAndLocalSchemesOfferNothing() {
        for (link in listOf("javascript:alert(1)", "data:text/html,x", "blob:https://example.com/1", "file:///sdcard/x",
            "about:config", "intent://x#Intent;scheme=http;end", "chrome://x", "https://", "https://exa mple.com/", "")) {
            assertNull(link, LinkMenu.from(link, "text", null))
        }
        assertNull(LinkMenu.from(null, null, "data:image/png;base64,AAAA"))
        assertNull(LinkMenu.from(null, null, null))
    }

    @Test fun emailAndPhoneLinksAreCopyOnlyAndCopyTheBareAddress() {
        val mail = LinkMenu.from("mailto:fixture%40example.invalid?subject=hi", "Mail us", null)!!
        assertEquals("Email address", mail.heading)
        assertNull(mail.openLink)
        assertEquals(listOf(Action.COPY_LINK, Action.COPY_LINK_TEXT), mail.actions(false))
        assertEquals("fixture@example.invalid", LinkMenu.copyText(mail.link!!))
        val tel = LinkMenu.from("tel:+1-555-0100", "", null)!!
        assertEquals("Phone number", tel.heading)
        assertEquals("+1-555-0100", LinkMenu.copyText(tel.link!!))
        assertNull(LinkMenu.from("mailto:", "x", null))
    }

    @Test fun separateNetworkLinksAreNeverOpenedHere() {
        val onion = LinkMenu.from("http://exampleonionaddress.onion/", "Hidden", null)!!
        assertNull(onion.openLink)
        assertEquals(AddressResult.Network.TOR, onion.separateNetwork)
        assertEquals(listOf(Action.COPY_LINK, Action.COPY_LINK_TEXT), onion.actions(false))
        val i2p = LinkMenu.from("https://site.i2p/x", "", null)!!
        assertEquals(AddressResult.Network.I2P, i2p.separateNetwork)
        assertNull(LinkMenu.from(null, null, "http://image.onion/x.png"))
    }

    @Test fun imagesAndImageLinks() {
        val image = LinkMenu.from(null, null, "https://cdn.example/pic.png")!!
        assertEquals("cdn.example", image.heading)
        assertEquals("", image.linkText)
        assertEquals(listOf(Action.OPEN_IMAGE, Action.DOWNLOAD_IMAGE, Action.COPY_IMAGE, Action.COPY_IMAGE_ADDRESS), image.actions(false))
        // Private tabs keep every image action (owner decision 2026-10-31: Copy image is marked sensitive).
        assertEquals(image.actions(false), image.actions(true))
        val both = LinkMenu.from("https://example.com/page", "", "https://cdn.example/pic.png")!!
        assertEquals("example.com", both.heading)
        assertEquals(listOf(Action.OPEN_TAB, Action.OPEN_PRIVATE_TAB, Action.COPY_LINK, Action.OPEN_IMAGE, Action.DOWNLOAD_IMAGE, Action.COPY_IMAGE, Action.COPY_IMAGE_ADDRESS), both.actions(false))
        val pageMade = LinkMenu.from("https://example.com/page", "", "blob:https://example.com/1")!!
        assertNull(pageMade.image)
    }

    @Test fun pageTextIsBoundedPlainTextAndOverlongAddressesAreRefused() {
        val menu = LinkMenu.from("https://example.com/", "Long ".repeat(400) + "‮RTL‬\u0007end", null)!!
        assertEquals(true, menu.linkText.length <= 301)
        assertEquals('…', menu.linkText.last())
        assertEquals(false, menu.linkText.contains('‮'))
        val tidy = LinkMenu.from("https://example.com/", "a‮b​c\u0007d", null)!!
        assertEquals("abcd", tidy.linkText)
        val long = "https://example.com/?" + "x".repeat(LinkMenu.MAX_URL)
        assertNull(LinkMenu.from(long, "text", null))
        val longImage = LinkMenu.from(long, "text", "https://cdn.example/a.png")!!
        assertNull(longImage.link)
        assertEquals("", longImage.linkText)
        assertEquals(listOf(Action.OPEN_IMAGE, Action.DOWNLOAD_IMAGE, Action.COPY_IMAGE, Action.COPY_IMAGE_ADDRESS), longImage.actions(false))
        assertEquals("example.com", LinkMenu.site("https://example.com/" + "y".repeat(9000)))
    }
}
