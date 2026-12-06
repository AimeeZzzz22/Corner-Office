// A wardrobe piece was given to you (a promotion, the December gift): a little card with you wearing it, and a choice to
// put it on now or keep it for later (it's in the mirror at home and the shop's Clothes page).
import { useEffect, useMemo } from 'react';
import { Parts, compose } from './look';
import { Save } from './state';
import Sprite from './Sprite';
import { t, ZH } from './lang';
import { play } from './sfx';
import { WardKind, putOn, wardName, wearing } from './ward';

export default function WardGift({ s, parts, up }: { s: Save; parts: Parts; up: (p: Partial<Save>) => void }) {
  // a gift is a whole outfit: every piece waiting that came the same way (the promotion, December) is shown together
  const all = s.wardGifts.map((g) => { const [kind, i] = g.split(':'); return { g, kind: kind as WardKind, i: +i, it: parts.ward.meta[kind as WardKind]?.[+i] }; });
  const first = all[0], set = all.filter((x) => x.it && first.it && x.it.how === first.it.how);
  const look = useMemo(() => set.reduce((l, x) => (x.kind === 'acc' && wearing(l, 'acc', x.i) ? l : putOn(parts, l, x.kind, x.i)), s.look), [parts, s.look, s.wardGifts]);   // eslint-disable-line react-hooks/exhaustive-deps
  const sheet = useMemo(() => compose(parts, look), [parts, look]);
  useEffect(() => { if (!first.it) up({ wardGifts: s.wardGifts.slice(1) }); }, [first.it]);   // eslint-disable-line react-hooks/exhaustive-deps
  if (!first.it) return null;
  const next = (wear: boolean) => { play('ui_tap', 0.5); up({ wardGifts: s.wardGifts.filter((g) => !set.some((x) => x.g === g)), ...(wear ? { look } : {}) }); };
  const why = first.it.how === 'promo' ? t('A present for your promotion', '升职的礼物') : t('A winter present, for December', '12 月的冬日礼物');
  return (
    <div className="ward-gift-shade">
      <div className="card ward-gift" role="dialog" aria-label={why}>
        <div className="wg-why">{why}</div>
        <div className="wg-pic"><Sprite sheet={sheet} dir="front" scale={8} still crop={[4, 28]} /></div>
        <b className="wg-name">{ZH ? '一整套：' : 'A whole outfit: '}{set.map((x) => wardName(x.it!)).join(ZH ? '、' : ', ')}</b>
        <p className="sub">{ZH ? '已经放进你的衣柜了。家里的镜子和网店的「服装」页都能换上。' : "It's in your wardrobe now: change into it at the mirror at home or on the shop's Clothes page."}</p>
        <div className="row wg-btns">
          <button className="btn ghost" onClick={() => next(false)}>{t('Later', '以后再穿')}</button>
          <button className="btn primary" onClick={() => next(true)}>{t('Put it on', '现在换上')}</button>
        </div>
      </div>
    </div>
  );
}
