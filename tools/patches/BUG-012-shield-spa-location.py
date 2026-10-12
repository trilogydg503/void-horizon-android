"""Follow browser-owned same-origin URL changes without reloading or resetting document counts."""
from patch_support import apply

if __name__ == "__main__":
    apply([
        ("tools/shield/src/background.js", [
            ('browser.tabs.onRemoved.addListener(id => policy.pages.delete(id));',
             '''browser.tabs.onRemoved.addListener(id => policy.pages.delete(id));
browser.tabs.onUpdated.addListener((id, changes) => {
  if (changes.url) publish(policy.sameDocumentUrl(id, changes.url));
});'''),
        ]),
        ("app/src/main/assets/shield/manifest.json", [
            ('"version": "0.3.2"', '"version": "0.3.3"'),
        ]),
    ])
