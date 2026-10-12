"""Keep encoded markers local even alongside invalid escapes or Unicode labels."""
from patch_support import apply

if __name__ == "__main__":
    apply([("app/src/main/java/com/voidhorizon/browser/browser/AddressInput.kt", [
        ("        val decoded = try {\n            URLDecoder.decode(text, \"UTF-8\")\n        } catch (_: IllegalArgumentException) {\n            text\n        }\n",
         "        // Escape malformed percent signs so one invalid escape cannot hide a valid encoded marker.\n        val escaped = text.replace(Regex(\"%(?![0-9a-fA-F]{2})\"), \"%25\")\n        val decoded = URLDecoder.decode(escaped, \"UTF-8\")\n"),
        ('Regex("[a-z0-9-]+\\\\.onion\\\\b")', 'Regex("\\\\.onion\\\\b")'),
        ('Regex("[a-z0-9-]+\\\\.i2p\\\\b")', 'Regex("\\\\.i2p\\\\b")'),
    ])])
