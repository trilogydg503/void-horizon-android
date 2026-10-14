// One engine recipe, shared by the build (build.mjs, Node) and the in-app list
// updater (update-worker.js, Gecko worker). Same inputs → byte-identical engine,
// which test.mjs checks against the committed engine.bin files.
import { Config, ENGINE_VERSION, FiltersEngine, parseFilters } from "@ghostery/adblocker";

export const ENGINE_CONFIG = {
  loadNetworkFilters: true,
  loadExceptionFilters: true,
  loadCosmeticFilters: true,
  loadGenericCosmeticsFilters: true,
  loadExtendedSelectors: true,
  loadPreprocessors: true,
  // Only onBeforeRequest is wired; CSP filters would need onHeadersReceived.
  loadCSPFilters: false,
  enableHtmlFiltering: false,
  enablePushInjectionsOnNavigationEvents: false,
  enableMutationObserver: true,
  integrityCheck: true,
  debug: false,
};

export { ENGINE_VERSION };

/** Joins list texts in their fixed order, then the optional extra (debug fixture) rules. */
export function composeText(listTexts, extraText) {
  return listTexts.join("\n") + (extraText ? "\n" + extraText : "");
}

/**
 * Parses once, returns the engine, its serialized bytes and the filter counts.
 * Equivalent to FiltersEngine.parse(text, ENGINE_CONFIG) + updateResources().
 */
export function composeEngine(text, resources, resourcesSha256) {
  const config = new Config(ENGINE_CONFIG);
  const parsed = parseFilters(text, config);
  const engine = new FiltersEngine({ ...parsed, config });
  engine.updateResources(resources, resourcesSha256);
  return {
    engine,
    bytes: engine.serialize(),
    networkFilters: parsed.networkFilters.length,
    cosmeticFilters: parsed.cosmeticFilters.length,
  };
}
