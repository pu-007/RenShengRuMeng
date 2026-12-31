import React from 'react';
import {random} from 'remotion';
import {range, blue, show, serif} from '../../components/Film';
import {white, amber} from '../../components/Singularity';
import {ease} from '../../transitions/motion';
import board from '../../../script/v2/human/storyboard.json';

const {labels} = board.scenes[0];
const dark = '#06111b';
const buildings = range(3).map((layer) => (
  <g key={layer} fill={['#426079', '#203b52', '#102637'][layer]}>
    {range(20).map((i) => {
      const top = 480 + layer * 117 - random(105 * layer + i) * 175;
      return (
        <g key={i} transform={'translate(' + (i * 140 - 300 + 41 * layer) + ' ' + top + ')'}>
          <path d="M0 680V0H27V-15H67V0H121V680ZM46 -15v-52h2v52Z" />
          {range(28).map(
            (j) =>
              random(layer * 600 + i * 28 + j) > 0.68 && (
                <rect
                  key={j}
                  x={12 + (j % 4) * 26}
                  y={16 + Math.floor(j / 4) * 30}
                  width="14"
                  height="9"
                  fill={j % 3 ? white : amber}
                  opacity={0.15 + random(i + j) * 0.6}
                />
              ),
          )}
        </g>
      );
    })}
  </g>
));

function Window({frame}: {frame: number}) {
  const dawn = ease(frame, 2380, 3370);
  const pan = ease(frame, 2780, 3440);
  return (
    <g>
      <rect width="1920" height="1080" fill="url(#nightSky)" />
      <rect width="1920" height="1080" fill="url(#sunrise)" opacity={dawn} />
      <g transform={'translate(' + (330 - 330 * pan) + ' ' + pan * 160 + ')'}>
        <g opacity={dawn} transform={'translate(1070 ' + (530 - 241 * pan) + ')'}>
          <circle r="600" fill="url(#haze)" />
          <circle r="64" fill={white} />
        </g>
        <path
          d="M-400 550L-80 361 70 391 310 312 396 345 430 334 638 429 866 356 1010 412 1340 365 1420 325 1700 390 1940 307 2200 439V900H-400Z"
          fill="#827580"
          opacity={dawn * 0.65}
        />
        {buildings}
        <g stroke={dark} fill="none" strokeWidth="4">
          <path d="M-400 126Q650 450 2250 -85M-400 154Q650 487 2250 -68" />
        </g>
        {range(5).map((i) => {
          const fly = ease(frame, 3030 + 15 * i, 3260 + 15 * i);
          const wing = (5 + Math.sin((frame + i * 15) * 0.48) * 14) * Number(fly > 0);
          return (
            <path
              key={i}
              transform={'translate(' + (530 + i * 44 + fly * 940) + ' ' + (223 - i * 2 - fly * (160 + i * 28)) + ')'}
              fill={dark}
              d={
                'M-18 ' +
                -wing +
                ' Q-7 ' +
                -wing +
                ' 0 0 Q6 ' +
                -wing +
                ' 18 ' +
                -wing +
                ' Q4 2 3 6 L-3 6 Q-7 0 -18 ' +
                -wing
              }
            />
          );
        })}
      </g>
      <g transform={'translate(' + -1250 * pan + ' ' + pan * 450 + ')'}>
        <rect y="-530" width="920" height="1800" fill="url(#wall)" />
        <path d="M890 -530H974V690H2800V757H890ZM1700 -530H1722V690H1700Z" fill={dark} />
        <path d="M975 -530V690H2800M1722 -530V689" stroke={white} opacity=".38" strokeWidth="3" fill="none" />
      </g>
      <g transform={'translate(' + 600 * pan + ' 0)'}>
        <path d="M1800 -20Q1745 372 1786 601L1725 850H2020V-20Z" fill="#0a1925" />
        {range(6).map((i) => (
          <path
            key={i}
            d={'M' + (1810 + i * 20) + ' -23q-53 408 -12 627l-46 234'}
            stroke="#344758"
            strokeWidth="9"
            opacity=".4"
            fill="none"
          />
        ))}
      </g>
      <g transform={'translate(' + -1250 * pan + ' 0)'}>
        <circle cx="687" cy="222" r="91" fill="#0d1e29" stroke="#587282" strokeWidth="6" />
        <g transform="translate(687 222)" stroke="#91b4bf">
          {range(12).map((i) => (
            <path key={i} transform={'rotate(' + i * 30 + ')'} d="M0 -68V-78" strokeWidth="4" />
          ))}
          <path d="M0 0V-64" strokeWidth="4" transform={'rotate(' + (-98 + frame * 0.22) + ')'} />
          <path d="M0 0V-44" strokeWidth="7" transform={'rotate(' + (-18 + (frame * 0.22) / 12) + ')'} />
          <path d="M0 14V-78" stroke={amber} strokeWidth="2" transform={'rotate(' + Math.floor(frame / 30) * 6 + ')'} />
        </g>
      </g>
    </g>
  );
}

function Chair() {
  return (
    <g fill={dark}>
      <g>
        <path d="M190 654L182 992H209L230 656M415 654L441 992H468L459 644" />
        <path d="M232 671L265 932H291L276 677M354 671L380 932H404L402 651" />
        <path
          d="M187 641L130 375Q129 312 193 307L335 302Q372 301 376 344L407 639H379L356 464L336 468L356 638H332L311 471L266 474L286 638H264L242 475H182L213 641Z"
          stroke="#4c6670"
          strokeWidth="3"
        />
      </g>
      <rect x="174" y="635" width="302" height="25" rx="12" transform="rotate(-2 325 647)" fill="url(#rim)" />
    </g>
  );
}

function Monitor({frame}: {frame: number}) {
  const power = 1 - ease(frame, 1310, 1330);
  return (
    <g>
      <path d="M1436 473V577H1349V587H1567V577H1482V473Z" fill={dark} />
      <path d="M1232 260L1670 222V543L1232 512Z" fill={dark} stroke="#78bec9" strokeWidth="2" />
      <g opacity={power}>
        <ellipse cx="1439" cy="381" rx="452" ry="390" fill="url(#phosphor)" />
        <path d="M1240 269L1661 232V530L1240 503Z" fill="url(#glass)" />
        <path d="M1275 287L1612 265M1275 329L1565 317M1308 362L1508 356" stroke={blue} strokeWidth="3" opacity=".58" />
        <circle cx="1589" cy="451" r="38" stroke={amber} fill="none" opacity=".6" />
        <circle cx="1589" cy="451" r="14" fill={white} />
      </g>
    </g>
  );
}

function Cup({frame, lifted = false}: {frame: number; lifted?: boolean}) {
  return (
    <g>
      {!lifted && <ellipse cy="4" rx="121" ry="13" fill="#000" opacity=".65" />}
      <path d="M52 -99C137 -124 132 -21 58 -27" stroke="#bf9169" strokeWidth="15" fill="none" />
      <path d="M-77 -121Q-77 -11 -55 -3Q0 10 55 -3Q77 -11 77 -121Z" fill="url(#ceramic)" />
      <path d="M-75 -78Q0 -61 75 -78M-75 -72Q0 -55 75 -72" stroke={amber} opacity=".6" strokeWidth="2" fill="none" />
      <ellipse cy="-121" rx="77" ry="10" fill="#472b22" stroke={white} strokeWidth="3" />
      <ellipse cy="-118" rx="69" ry="5" fill="#a46836" />
      {range(4).map((i) => {
        const t = ((frame + 18 + i * 33) % 134) / 134;
        return (
          <path
            key={i}
            transform={'translate(' + (-31 + i * 18) + ' ' + (-124 - t * 110) + ')'}
            d={'M0 0q' + Math.sin(t * 6) * 28 + ' -23 0 -52t0 -60'}
            fill="none"
            stroke={white}
            strokeWidth={4 + t * 4}
            opacity={0.16 * Math.sin(t * Math.PI)}
          />
        );
      })}
    </g>
  );
}

function Desk({frame}: {frame: number}) {
  const open = ease(frame, 28, 113);
  const tilt = ease(frame, 2780, 3440);
  return (
    <g transform={'translate(0 ' + tilt * 835 + ')'}>
      <g opacity={open}>
        <path d="M552 587H1754L2010 768H410Z" fill="url(#wood)" />
        {range(23).map((i) => (
          <path
            key={i}
            d={'M' + (551 - i * 5) + ' ' + (590 + i * 8) + 'h' + (1200 + i * 16)}
            stroke={amber}
            opacity={random(i) * 0.19}
          />
        ))}
        <path d="M409 766H1920V807H515V1080H469V807H409Z" fill={dark} />
        <g transform="translate(771 639) rotate(-7)">
          {range(4).map((i) => (
            <g key={i} transform={'translate(0 ' + -i * 18 + ')'}>
              <rect width="250" height="20" fill={i % 2 ? '#527381' : '#8f5538'} />
              <rect x="47" y="3" width="204" height="14" fill="#d3b17b" />
            </g>
          ))}
        </g>
        <g transform="translate(664 592)" stroke="#345265" strokeWidth="13" fill="none">
          <path d="M-61 -4H61M0 -7L-125 -213L52 -356M20 -13L-105 -213L62 -343" />
          <circle cx="-115" cy="-213" r="14" fill={amber} />
          <g transform="translate(61 -354) rotate(-39)" stroke="none">
            <path d="M-39 0V-40H39V0L106 93H-106Z" fill="#162533" />
            <ellipse cy="93" rx="106" ry="9" fill={white} />
            <circle cy="90" r="19" fill={white} />
          </g>
        </g>
        <path d="M706 382L864 252L1370 617L799 649Z" fill="url(#light)" />
        <ellipse cx="912" cy="382" rx="312" ry="300" fill="url(#haze)" opacity=".33" />
        <g transform="translate(1097 624) scale(.68)">
          <Cup frame={frame} />
        </g>
        <path d="M1200 613H1580L1643 684H1186Z" fill={dark} stroke="#709196" strokeWidth="3" />
        {range(4).map((i) => (
          <path
            key={i}
            d={'M1206 ' + (624 + i * 15) + 'h' + (365 + i * 10)}
            stroke="#435d6a"
            strokeWidth="10"
            strokeDasharray="20 4"
          />
        ))}
      </g>
      <Monitor frame={frame} />
      <path d="M1160 587H1720M1672 584V786" stroke="#54707a" strokeWidth="4" />
      <Chair />
    </g>
  );
}

export function Hand({press = 0}: {press?: number}) {
  return (
    <g transform={'translate(0 ' + press * 44 + ') rotate(' + 3 * press + ' 960 518)'}>
      <path
        d="M-235 414L489 415C635 409 666 384 741 368L893 350Q925 345 951 367L1091 472Q1126 516 1079 520L1002 477Q1022 499 1001 517Q984 527 962 512L923 490Q945 528 901 529L818 487L745 523L875 537Q929 542 916 575Q906 589 869 589L699 591Q638 584 564 538L-235 660Z"
        fill="#111821"
        stroke="#ab7960"
        strokeWidth="4"
      />
      <path d="M-205 378L514 390L541 574L-231 738Z" fill="url(#sleeve)" />
      <path
        d="M499 391L524 574M486 391L511 576M882 390L1002 477M820 425L923 490M725 461Q775 465 818 487"
        fill="none"
        stroke="#855441"
        strokeWidth="4"
      />
      <path d="M503 399Q637 402 743 370L904 350Q925 348 951 367L1091 472" stroke={amber} strokeWidth="5" fill="none" />
    </g>
  );
}

function CloseUp({frame}: {frame: number}) {
  const turn = ease(frame, 1050, 1270);
  const lift = ease(frame, 1446, 1502) - ease(frame, 1545, 1594);
  const reach = ease(frame, 1388, 1446) - ease(frame, 1599, 1640);
  const press = keystrokes.reduce((value, f) => value + show(frame, f - 5, f + 7, 5), 0);
  const retreat = ease(frame, 1000, 1065);
  const shift = -280 * lift;
  return (
    <g>
      <rect width="1920" height="1080" fill="url(#glass)" />
      <ellipse cx="830" cy="358" rx="1322" ry="810" fill="url(#phosphor)" />
      <rect width="1920" height="1080" fill="url(#sunrise)" opacity={turn} />
      <path d="M0 551L1920 539V1080H0Z" fill="url(#wood)" />
      <g transform={'translate(' + -370 * turn + ' 0)'}>
        <g transform="translate(1280 -60)" opacity={1 - ease(frame, 1040, 1150)}>
          <rect x="-122" y="-40" width="825" height="486" fill={dark} stroke="#69c2d3" strokeWidth="8" />
          <path d="M165 451V533H16V560H424V533H262V451Z" fill={dark} />
          {range(6).map((i) => (
            <rect
              key={i}
              x="-35"
              y={64 + i * 53}
              width={(280 + random(i) * 300) * ease(frame, 623 + i * 22, 650 + i * 22)}
              height="10"
              fill={blue}
              opacity=".5"
            />
          ))}
          <g transform={'translate(0 ' + (305 - 305 * ease(frame, 783, 832)) + ')'} opacity={ease(frame, 770, 810)}>
            <rect x="-59" width="626" height="413" fill="#1a3849" stroke="#81b9c6" strokeWidth="3" />
            {range(5).map((i) => (
              <rect
                key={i}
                x="-4"
                y={102 + i * 63}
                width={(277 + random(i) * 180) * ease(frame, 900 + i * 21, 922 + i * 21)}
                height="11"
                fill={white}
                opacity=".82"
              />
            ))}
            <rect x="-4" y="78" width="10" height="35" opacity={show(frame, 805, 915, 15)} fill={white} />
          </g>
        </g>
        <g transform={'translate(' + (182 - 220 * turn) + ' 551) skewX(-31)'}>
          <rect width="1130" height="240" rx="18" fill={dark} />
          {range(5).map((i) => (
            <g key={i} transform={'translate(' + (19 + i * 5) + ' ' + (9 + 44 * i) + ')'}>
              {range(15).map((j) => (
                <rect
                  key={j}
                  x={71 * j}
                  y={i === 0 && j === 12 ? 10 * press : 0}
                  rx="6"
                  width="66"
                  height="35"
                  fill="url(#key)"
                />
              ))}
            </g>
          ))}
        </g>
        <g transform={'translate(' + -1220 * retreat + ' 0)'}>
          <Hand press={press} />
        </g>
        <ellipse cx={1710 - 190 * turn} cy={685} rx={260} ry={28} fill="#000" opacity={0.65 * (1 - lift)} />
        <g transform={'translate(' + (1710 - 190 * turn + shift) + ' ' + (677 - 700 * lift) + ') scale(-2.15 2.15)'}>
          <Cup frame={frame} lifted />
        </g>
        <g transform={'translate(' + (293 + shift - 1500 * (1 - reach)) + ' ' + (4 - 700 * lift) + ')'} opacity={reach}>
          <Hand />
        </g>
      </g>
    </g>
  );
}

const {keystrokes} = board.scenes[0];

function Photo({frame}: {frame: number}) {
  const move = ease(frame, 1650, 1980);
  const drift = ease(frame, 2150, 2290);
  return (
    <g
      transform={
        'translate(' +
        (1020 - move * 56) +
        ' ' +
        (468 - move + 12 * drift) +
        ') rotate(' +
        (-7 + 4 * move + 10 * drift) +
        ') scale(' +
        (0.79 + move * 0.124) +
        ')'
      }
    >
      <rect x="-552" y="-302" width="1134" height="593" fill="#090d12" />
      <rect x="-570" y="-320" width="1134" height="593" fill="#f0daad" />
      <rect x="-544" y="-294" width="1082" height="456" fill="url(#photoPaper)" />
      <g fill="#856542">
        {range(7).map((i) => (
          <path
            key={i}
            transform={'translate(' + (-501 + i * 146) + ' 0)'}
            d="M0 -267H129V-127H0ZM10 -257V-205H59V-257ZM70 -257V-205H119V-257ZM10 -194V-137H59V-194ZM70 -194V-137H119V-194Z"
            fillRule="evenodd"
          />
        ))}
        <path d="M-544 -126H538V-101H-544ZM-544 61H538V162H-544Z" />
      </g>
      {range(7).map((i) => (
        <g key={i} transform={'translate(' + (-428 + i * 140) + ' ' + random(i) * 25 + ')'} fill="#352e27">
          <path d="M-53 102L-48 22Q-46 1 -19 -8H19Q46 1 48 22L53 102Z" />
          <ellipse cy="-35" rx="30" ry="37" />
          <path d="M-59 -71L0 -90L59 -71L0 -53ZM-31 -71H31V-49H-31Z" />
          <path d="M-25 -6L0 18L25 -6L0 46Z" fill="#d9b787" />
          <path d="M46 -69V-18" stroke="#f1b85e" strokeWidth="4" />
        </g>
      ))}
      <text y="232" textAnchor="middle" fontFamily={serif} fontSize="41" fill="#412d21" letterSpacing="9">
        {labels.photo}
      </text>
      <text x="511" y="227" textAnchor="end" fontSize="26" fill="#644b31">
        {labels.illustration}
      </text>
    </g>
  );
}

export function Room({frame}: {frame: number}) {
  const pan = ease(frame, 2780, 3440);
  return (
    <>
      <defs>
        <linearGradient id="nightSky" x2="0" y2="1">
          <stop stopColor="#15354e" />
          <stop offset=".56" stopColor={blue} />
          <stop offset="1" stopColor="#253349" />
        </linearGradient>
        <linearGradient id="sunrise" x2="0" y2="1">
          <stop stopColor="#415275" />
          <stop offset=".26" stopColor="#ca8170" />
          <stop offset=".52" stopColor={amber} />
          <stop offset=".67" stopColor={white} />
          <stop offset="1" stopColor="#9e6456" />
        </linearGradient>
        <linearGradient id="wall">
          <stop stopColor="#081420" />
          <stop offset="1" stopColor="#304b5d" />
        </linearGradient>
        <linearGradient id="rim">
          <stop stopColor="#122433" />
          <stop offset=".6" stopColor="#4e5f63" />
          <stop offset="1" stopColor="#172128" />
        </linearGradient>
        <linearGradient id="glass" x2=".8" y2="1">
          <stop stopColor="#163748" />
          <stop offset="1" stopColor="#0c1622" />
        </linearGradient>
        <linearGradient id="wood" x2=".15" y2="1">
          <stop stopColor="#916347" />
          <stop offset=".42" stopColor="#35262a" />
          <stop offset="1" stopColor={dark} />
        </linearGradient>
        <linearGradient id="key" x2="0" y2="1">
          <stop stopColor="#75939d" />
          <stop offset=".15" stopColor="#355165" />
          <stop offset="1" stopColor="#152431" />
        </linearGradient>
        <linearGradient id="ceramic">
          <stop stopColor="#251e23" />
          <stop offset=".45" stopColor="#804432" />
          <stop offset=".89" stopColor="#da8651" />
          <stop offset="1" stopColor={white} />
        </linearGradient>
        <linearGradient id="photoPaper" x2="1" y2=".4">
          <stop stopColor="#916944" />
          <stop offset="1" stopColor="#f0d699" />
        </linearGradient>
        <linearGradient id="sleeve" x2="0" y2="1">
          <stop stopColor="#425466" />
          <stop offset="1" stopColor={dark} />
        </linearGradient>
        <linearGradient id="light" x2=".63" y2="1">
          <stop stopColor={white} stopOpacity=".5" />
          <stop offset="1" stopColor={amber} stopOpacity=".1" />
        </linearGradient>
        <radialGradient id="phosphor">
          <stop stopColor={blue} stopOpacity=".7" />
          <stop offset="1" stopColor={blue} stopOpacity="0" />
        </radialGradient>
        <radialGradient id="haze">
          <stop stopColor={white} />
          <stop offset=".25" stopColor={amber} stopOpacity=".65" />
          <stop offset="1" stopColor={amber} stopOpacity="0" />
        </radialGradient>
      </defs>
      <rect width="1920" height="1080" fill="#05090d" />
      <g opacity={ease(frame, 8, 91)}>
        <Window frame={frame} />
      </g>
      <Desk frame={frame} />
      {frame >= 601 && frame < 1650 && (
        <g opacity={show(frame, 601, 1650, 24)}>
          <CloseUp frame={frame} />
        </g>
      )}
      {frame >= 1625 && frame < 2320 && (
        <g opacity={show(frame, 1625, 2320, 56)}>
          <rect width="1920" height="1080" fill="url(#wood)" />
          <g transform="translate(1648 710) scale(1.8)">
            <Cup frame={frame} />
          </g>
          <Photo frame={frame} />
        </g>
      )}
      <rect width="1920" height="1080" fill="#030917" opacity={0.32 * pan} />
    </>
  );
}
