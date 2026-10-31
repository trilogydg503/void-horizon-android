"""Slice 10a: Shield answers the app's CHECK for a Download image / Copy image fetch with the
decision the tab's own image request would get (fetch-check.js), before anything is fetched."""
from patch_support import apply

apply([
    ("tools/shield/src/background.js", [
        ('''import { Inspection } from "./inspector.js";
''', '''import { Inspection } from "./inspector.js";
import { checkImageFetch } from "./fetch-check.js";
'''),
        ('''      } else if (command?.command === 'INSPECT') {
        inspection.set(command);
      }
''', '''      } else if (command?.command === 'INSPECT') {
        inspection.set(command);
      } else if (command?.command === 'CHECK' && Number.isInteger(command.request)) {
        runCheck(command);
      }
'''),
        ('''// In-app list updates (updates.js). Started only by the app's control port; one at a time.
''', '''// Slice 10a: an app image fetch is decided before it starts; no rules means no fetch.
async function runCheck(command) {
  let result;
  try {
    await ready;
    result = checkImageFetch(command, policy, current.blocker);
  } catch {
    result = { decision: "unavailable" };
  }
  report({ event: "CHECK_RESULT", request: command.request, ...result });
}

// In-app list updates (updates.js). Started only by the app's control port; one at a time.
'''),
    ]),
    ("tools/shield/package.json", [
        ('''inspector.test.mjs youtube-regression.test.mjs''',
         '''inspector.test.mjs fetch-check.test.mjs youtube-regression.test.mjs'''),
    ]),
])
