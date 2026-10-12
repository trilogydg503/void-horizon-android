"""Refresh the live page state after session binding without caching unbound private URLs."""
from patch_support import apply

if __name__ == "__main__":
    apply([
        ("tools/shield/src/background.js", [
            ("      } else if (command?.command === 'MODE' && initialized && Number.isInteger(command.request)) {",
             "      } else if (command?.command === 'SNAPSHOT' && Number.isInteger(command.tabId)) {\n        publish(policy.pages.get(command.tabId));\n      } else if (command?.command === 'MODE' && initialized && Number.isInteger(command.request)) {"),
        ]),
        ("app/src/main/assets/shield/manifest.json", [
            ('"version": "0.3.1"', '"version": "0.3.2"'),
        ]),
    ])
