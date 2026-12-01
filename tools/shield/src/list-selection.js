// Trusted fixed list choices. The bundled YouTube subset is always included.
export const DEFAULT_SELECTION = Object.freeze({ easylist: true, easyprivacy: true, fanboy: true });
export function listSelection(raw = DEFAULT_SELECTION) {
  if (!raw || typeof raw !== 'object' || Object.keys(raw).length !== 3 ||
      ['easylist','easyprivacy','fanboy'].some(k => typeof raw[k] !== 'boolean') ||
      (!raw.easylist && !raw.easyprivacy)) throw new Error('invalid-selection');
  return { easylist: raw.easylist, easyprivacy: raw.easyprivacy, fanboy: raw.fanboy };
}
export function selectedRecipe(info, mode, selection) {
  const s = listSelection(selection);
  if (mode === 'strict' && !s.fanboy) return null;
  if (s.easylist && s.easyprivacy) return mode === 'strict' ? info.strict || null : info;
  return info.selectionVariants?.[`${s.easylist ? '10' : '01'}-${mode}`] || null;
}
/** The list a block canary belongs to, or null (allow checks and future unattributed checks). */
export function canaryList(c) {
  if (c.expect === 'allow') return null;
  if (/googlesyndication|doubleclick/.test(c.url)) return 'EasyList';
  if (/google-analytics|googletagmanager/.test(c.url)) return 'EasyPrivacy';
  return null;
}
// Explicit disabling changes which list-specific block canaries are applicable; allow checks stay.
export function selectionCanaries(canaries, titles) {
  return canaries.filter(c => {
    const list = canaryList(c);
    // A future unattributed block check stays required until explicitly reviewed.
    return list === null || titles.includes(list);
  });
}
