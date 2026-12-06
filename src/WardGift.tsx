// A wardrobe piece was given to you (a promotion, the December gift): a little card with you wearing it, and a choice to
// put it on now or keep it for later (it's in the mirror at home and the shop's Clothes page).
import { useEffect, useMemo } from 'react';
import { Parts, compose } from './look';
import { Save } from './state';
import Sprite from './Sprite';
import { t, ZH } from './lang';
import { play } from './sfx';
import { WardKind, putOn, wardName } from './ward';

export default function WardGift({ s, parts, up }: { s: Save; parts: Parts; up: (p: Partial<Save>) => void }) {
  const [kind, idx] = s.wardGifts[0].split(':') as [WardKind, string]; const i = +idx;
  const it = parts.ward.meta[kind]?.[i];
  const look = useMemo(() => (it ? putOn(parts, s.look, kind, i) : s.look), [parts, s.look, kind, i, it]);
  const sheet = useMemo(() => compose(parts, look), [parts, look]);
  useEffect(() => { if (!it) up({ wardGifts: s.wardGifts.slice(1) }); }, [it]);   // eslint-disable-line react-hooks/exhaustive-deps
  if (!it) return null;
  const next = (wear: boolean) => { play('ui_tap', 0.5); up({ wardGifts: s.wardGifts.slice(1), ...(wear ? { look } : {}) }); };
  const why = it.how === 'promo' ? t('A present for your promotion', '升职的礼物') : t('A winter present, for December', '12 月的冬日礼物');
  return (
    <div className="ward-gift-shade">
      <div className="card ward-gift" role="dialog" aria-label={why}>
        <div className="wg-why">{why}</div>
        <div className="wg-pic"><Sprite sheet={sheet} dir="front" scale={8} still crop={[6, 26]} /></div>
        <b className="wg-name">{wardName(it)}</b>
        <p className="sub">{ZH ? '已经放进你的衣柜了。家里的镜子和网店的「服装」页都能换上。' : "It's in your wardrobe now: change into it at the mirror at home or on the shop's Clothes page."}</p>
        <div className="row wg-btns">
          <button className="btn ghost" onClick={() => next(false)}>{t('Later', '以后再穿')}</button>
          <button className="btn primary" onClick={() => next(true)}>{t('Put it on', '现在换上')}</button>
        </div>
      </div>
    </div>
  );
}
