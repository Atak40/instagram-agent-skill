// Motion Canvas sürümü: düz vektör "anlatım" kartları, daktilo yazı, çizilen vurgu çizgileri.
import { makeScene2D, Img, Rect, Txt, Circle, Line } from '@motion-canvas/2d';
import { all, createRef, waitFor, easeOutBack, easeInCubic, easeOutCubic, sequence } from '@motion-canvas/core';
import plan from '../plan.json';
import s1 from '../img/a_s1.png';
import s2 from '../img/a_s2.png';
import s3 from '../img/a_s3.png';
import s5 from '../img/a_s5.png';
import kapak from '../img/kapak.png';
import portre from '../img/portre.jpg';

const SANS = 'DejaVu Sans', SERIF = 'DejaVu Serif';
const BG = ['#F4EDE2', '#EAE3F2', '#E2ECEA', '', '#F7E6D4'];
const ACC = ['#3B5BDB', '#9C36B5', '#0C8599', '', '#E8590C'];

export default makeScene2D(function* (view) {
  const T = plan.timeline as number[][];
  const bg = createRef<Rect>();
  view.add(<Rect ref={bg} width={1080} height={1920} fill={'#F4EDE2'} />);
  // kapak
  const cover = createRef<Img>();
  view.add(<Img ref={cover} src={kapak} width={1080} height={1920} />);
  yield* all(cover().scale(1.05, plan.intro), cover().opacity(0, plan.intro, easeInCubic));
  cover().remove();
  const imgs = [s1, s2, s3, null, s5];
  for (let i = 0; i < 5; i++) {
    const len = T[i][1] - T[i][0] - (i === 3 ? 0 : 0.3);
    if (i === 3) { yield* quote(view, len); continue; }
    yield* bg().fill(BG[i], 0.3);
    const card = createRef<Rect>(), txt = createRef<Txt>(), bar = createRef<Rect>(), blob = createRef<Circle>(), ln = createRef<Line>();
    view.add(<Circle ref={blob} size={0} x={-380} y={-700} fill={ACC[i]} opacity={0.18} />);
    view.add(
      <Rect ref={card} width={860} height={1180} y={-230} x={1100} radius={48} clip lineWidth={10} stroke={'#1b1b1b'}
        shadowColor={'rgba(0,0,0,0.35)'} shadowBlur={40} shadowOffsetY={20} rotation={8}>
        <Img src={imgs[i]!} width={860} height={1505} y={i === 1 ? -150 : 0} />
      </Rect>,
    );
    view.add(<Rect ref={bar} width={0} height={18} y={430} radius={9} fill={ACC[i]} />);
    view.add(<Line ref={ln} points={[[-420, 470], [420, 470]]} stroke={'#1b1b1b'} lineWidth={4} end={0} />);
    view.add(<Txt ref={txt} text={''} y={505} offset={[0, -1]} width={900} textWrap textAlign={'center'} fontFamily={SANS} fontWeight={700}
      fontSize={62} lineHeight={84} fill={'#1b1b1b'} />);
    const line = plan.lines[i] as string;
    const typing = Math.max(1, len - 2.0);
    yield* all(
      card().x(0, 0.6, easeOutBack), card().rotation(i % 2 ? -2 : 2, 0.6, easeOutBack),
      blob().size(900, 0.8, easeOutCubic),
      sequence(0.25, bar().width(220, 0.4, easeOutCubic), ln().end(1, 0.6)),
      txt().text(line, typing),
      card().scale(1.04, len - 0.6),
    );
    yield* all(card().x(-1200, 0.5, easeInCubic), card().rotation(-10, 0.5), txt().opacity(0, 0.4),
      bar().width(0, 0.4), ln().start(1, 0.4), blob().size(0, 0.5));
    card().remove(); txt().remove(); bar().remove(); ln().remove(); blob().remove();
  }
});

function* quote(view: any, len: number) {
  const q = (plan as any).quote;
  const ring = createRef<Circle>(), pic = createRef<Circle>(), name = createRef<Txt>(), yrs = createRef<Txt>(), body = createRef<Txt>();
  view.add(<Circle ref={pic} size={440} y={-420} clip scale={0}><Img src={portre} width={440} height={440} /></Circle>);
  view.add(<Circle ref={ring} size={470} y={-420} lineWidth={14} stroke={'#C8202A'} end={0} />);
  view.add(<Txt ref={name} text={q.name_tr} y={-120} fontFamily={SANS} fontSize={54} opacity={0} />);
  view.add(<Txt ref={yrs} text={q.years_tr} y={-55} fontFamily={SANS} fontSize={34} fill={'#888'} opacity={0} />);
  view.add(<Txt ref={body} text={''} y={240} width={900} textWrap textAlign={'center'} fontFamily={SERIF} fontSize={64} lineHeight={86} fill={'#1b1b1b'} />);
  yield* all(
    pic().scale(1, 0.6, easeOutBack), ring().end(1, 0.9, easeOutCubic),
    name().opacity(1, 0.6), yrs().opacity(1, 0.6),
    body().text('“' + q.tr + '”', len * 0.55),
    waitFor(len - 0.4),
  );
  yield* all(pic().opacity(0, 0.35), ring().opacity(0, 0.35), name().opacity(0, 0.35), yrs().opacity(0, 0.35), body().opacity(0, 0.35));
  [pic, ring, name, yrs, body].forEach(r => r().remove());
}
