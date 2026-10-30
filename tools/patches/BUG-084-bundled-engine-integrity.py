"""BUG-084: validate bundled engine identity, not merely a deserializable engine format."""
from patch_support import apply
apply([('tools/shield/src/updates.js', [
    ('async function usable(record, info) {',
     'async function bundledEngine(info, loadAsset) {\n'
     '  const bytes = await loadAsset(engineFile(info), "bytes");\n'
     '  if (await sha256Hex(bytes) !== info.engineSha256) throw new Error("bundled-integrity");\n'
     '  const blocker = WebExtensionBlocker.deserialize(bytes);\n'
     '  if (canaryFailures(blocker, info.update.canaries, Request).length) throw new Error("bundled-canary");\n'
     '  return blocker;\n}\n\nasync function usable(record, info) {'),
    ('\n    const blocker = WebExtensionBlocker.deserialize(await loadAsset(engineFile(info), "bytes"));',
     '\n    const blocker = await bundledEngine(info, loadAsset);'),
    ('\n  const blocker = WebExtensionBlocker.deserialize(await loadAsset(engineFile(info), "bytes"));',
     '\n  const blocker = await bundledEngine(info, loadAsset);'),
    ('        : WebExtensionBlocker.deserialize(await this.loadAsset(engineFile(this.info), "bytes"));',
     '        : await bundledEngine(this.info, this.loadAsset);'),
])])
