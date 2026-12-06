// The wardrobe: what you own, buying, putting things on, and the pieces that are given to you (a promotion, December).
// At onboarding you may try anything on; once orientation is over you own just what you were wearing, and everything
// else is bought in the online shop (Clothes) or earned. Hair, skin and eyes are never locked.
import { Look, Parts, SLOTS, Slot, WARD, WardItem } from './look';
import type { Owned, Save } from './state';
import { gradeOf } from './data';
import { ZH } from './lang';

export type WardKind = 'top' | 'bottom' | 'acc';
export const ownedFrom = (l: Look): Owned => ({ top: l.top >= 0 ? [l.top] : [], bottom: l.bottom >= 0 ? [l.bottom] : [], acc: l.acc !== null ? [l.acc] : [], wear: Object.values(l.wear ?? {}).filter((v): v is number => v !== undefined) });
/** a wardrobe piece's number in the look (tops and bottoms), or its index (accessories) */
export const wardNo = (kind: WardKind, i: number) => (kind === 'acc' ? i : WARD + i);
export function owns(o: Owned | null, kind: WardKind, i: number) {
  if (!o) return true;   // still at onboarding: everything can be tried on
  return kind === 'acc' ? o.wear.includes(i) : o[kind].includes(WARD + i);
}
export const wardName = (it: WardItem) => (ZH ? it.zh : it.en);
export const SLOT_LABEL: Record<Slot, [string, string]> = { head: ['Head', '头上'], face: ['Face', '脸上'], ears: ['Ears', '耳朵'], neck: ['Neck', '脖子'], hands: ['Hands', '手上'] };
/** add pieces to what you own */
export function give(o: Owned, kind: WardKind, i: number): Owned {
  if (owns(o, kind, i)) return o;
  return kind === 'acc' ? { ...o, wear: [...o.wear, i] } : { ...o, [kind]: [...o[kind], WARD + i] };
}
/** put a piece on (or, for an accessory already on, take it off). An original extra in the way (a hat under a new
 *  hat, glasses under new glasses) comes off. */
export function putOn(p: Parts, l: Look, kind: WardKind, i: number): Look {
  if (kind !== 'acc') return { ...l, [kind]: WARD + i };
  const slot = p.ward.meta.acc[i].slot as Slot, wear = { ...(l.wear ?? {}) };
  if (wear[slot] === i) { delete wear[slot]; return { ...l, wear }; }
  wear[slot] = i;
  let acc = l.acc;
  if (acc !== null && slot === 'head' && p.hats.includes(acc)) acc = null;
  if (acc !== null && slot === 'face' && acc >= 4) acc = null;   // the original extras 4-9 are glasses
  return { ...l, wear, acc };
}
export const wearing = (l: Look, kind: WardKind, i: number) => (kind === 'acc' ? Object.values(l.wear ?? {}).includes(i) : l[kind] === WARD + i);

/** the pieces given to you now, if any: the promotion reward on reaching Intern II, and the December gift once a year */
export function gifts(p: Parts, s: Save, now = new Date()): { owned: Owned; gifts: string[]; wardSeason?: number } | null {
  if (!s.owned) return null;
  let o = s.owned; const got: string[] = []; let season: number | undefined;
  (['top', 'bottom', 'acc'] as WardKind[]).forEach((kind) => p.ward.meta[kind].forEach((it, i) => {
    if (it.how === 'promo' && gradeOf(s.xp) >= 1 && !owns(o, kind, i)) { o = give(o, kind, i); got.push(`${kind}:${i}`); }
  }));
  if (now.getMonth() === 11 && s.wardSeason < now.getFullYear()) {
    season = now.getFullYear();
    (['top', 'bottom', 'acc'] as WardKind[]).forEach((kind) => p.ward.meta[kind].forEach((it, i) => {
      if (it.how === 'season' && !owns(o, kind, i)) { o = give(o, kind, i); got.push(`${kind}:${i}`); }
    }));
  }
  if (!got.length && season === undefined) return null;
  return { owned: o, gifts: got, ...(season !== undefined ? { wardSeason: season } : {}) };
}
export const SLOT_ORDER = SLOTS;
