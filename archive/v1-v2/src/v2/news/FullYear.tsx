import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {Texture, ease, white, amber, blue, sans, serif, mono, range, soft} from './style';

type Month = {
  month: string;
  date: string;
  title: string;
  action: string;
  detail: string;
  source: string;
  claim: string;
  accent: string;
  values?: string[];
  kind:
    | 'shops'
    | 'tea'
    | 'robot'
    | 'kanban'
    | 'lab'
    | 'protocol'
    | 'price'
    | 'math'
    | 'arc'
    | 'screen'
    | 'paper';
};

export const yearMonths: Month[] = [
  {
    month: '01',
    date: '2026.01.20',
    title: '先选哪家店',
    action: '千问体验视频里，购物车在三家店之间折返。',
    detail: '一条匿名留言把问题说得很具体：先比优惠，再决定用哪个购物软件。',
    source: '苏星河牛通 · BV1gokjBqEEM · bc-005',
    claim: 'c-062',
    accent: blue,
    kind: 'shops',
  },
  {
    month: '02',
    date: '2026.02.06',
    title: '一杯奶茶的免单',
    action: '吸管戳破封膜，免单章落下，小票接连吐出。',
    detail: '平台披露活动累计订单，5 小时超 500 万，9 小时破 1000 万。',
    source: '每日经济新闻 · 02.06 · c-040',
    claim: 'c-040',
    accent: '#FFB347',
    values: ['5 小时  ·  超 500 万单', '9 小时  ·  超 1000 万单'],
    kind: 'tea',
  },
  {
    month: '03',
    date: '2026.03.10',
    title: '热度被看见',
    action: '同一个关键词，第三个观测点落在刻度尺上。',
    detail: 'OpenClaw 微信指数记录为 1.656 亿，报道只列出这三天。',
    source: '经济参考报 · 03.17 回溯 · c-028',
    claim: 'c-028',
    accent: blue,
    values: ['01.29  0', '01.30  253 万', '03.10  16,560 万'],
    kind: 'paper',
  },
  {
    month: '04',
    date: '2026.04.04 / 04.10',
    title: '规则和账号',
    action: '账单上的订阅额度变了，另一张通知写着账号恢复。',
    detail: '两件事分开出现，报道没有给出封停原因或波及规模。',
    source: 'TechCrunch · 04.04 / 04.10',
    claim: 'c-069',
    accent: '#8FD5D7',
    kind: 'paper',
  },
  {
    month: '05',
    date: '2026.05.07',
    title: '看板有人领取',
    action: '工单从待领取栏移到 worker 栏，再交回主看板。',
    detail: 'Hermes Agent v0.13.0 写下领取、交接和关闭任务的动作。',
    source: 'Nous Research · v0.13.0 · c-089',
    claim: 'c-089',
    accent: blue,
    kind: 'kanban',
  },
  {
    month: '06',
    date: '2026.06.17',
    title: '样本要复验',
    action: '机械臂移液，研究员把代表样本挑出来再看一遍。',
    detail: '合作方报告两轮筛选执行 10,080 次反应，平均产率 16.6% 到 25.2%。',
    source: 'OpenAI × Molecule.one · c-027',
    claim: 'c-027',
    accent: '#B7E2D5',
    values: ['10,080 次反应', '16.6% → 25.2%'],
    kind: 'lab',
  },
  {
    month: '07',
    date: '2026.07.28',
    title: '接上工具以后',
    action: 'MCP 线缆接到工具，常做的步骤另存成 Skill。',
    detail: '工作目录、权限和交工检查被放在同一张 Harness 卡上。',
    source: 'MCP Community · 07.28 · c-077',
    claim: 'c-077',
    accent: blue,
    kind: 'protocol',
  },
  {
    month: '08',
    date: '2026.08.31',
    title: '做到一半能改向',
    action: 'Hermes 的箭头转向，已经留下的小格仍在看板上。',
    detail: 'v0.21.0 允许运行中调整子任务方向，也可以提前停止并保留部分结果。',
    source: 'Nous Research · v0.21.0 · c-090',
    claim: 'c-090',
    accent: '#FFB347',
    kind: 'kanban',
  },
  {
    month: '09',
    date: '2026.09.10 / 09.21 / 09.24',
    title: '价格、版本、停服',
    action: 'DeepSeek 价格表按峰谷换挡，Grok 4.7 的起价仍与 4.6 同列。',
    detail: 'Sora API 在 9 月 24 日停止，网页和 App 的日期回到 4 月 26 日。',
    source: 'DeepSeek · xAI · OpenAI 帮助页 · c-067/c-066/c-069',
    claim: 'c-067',
    accent: '#FFB347',
    values: ['峰时  0.04 / 2 / 8 元', '闲时  0.02 / 1 / 4 元', 'Grok 输入 2 / 输出 6 美元'],
    kind: 'price',
  },
  {
    month: '10',
    date: '2026.10.09 / 10.31',
    title: '题卷和原型',
    action: '物理题卷翻页，另一边的 GitHub 请求进入独立会话。',
    detail: 'TheoPhysEval 是预印本评测，DeepSeek dsh-superagent 明确标为研究原型。',
    source: 'arXiv 2610.16733 · DeepSeek Harness Team · c-023/c-088',
    claim: 'c-088',
    accent: blue,
    values: ['预印本 · 50 道题', '研究原型 · 非正式产品'],
    kind: 'math',
  },
  {
    month: '11',
    date: '2026.11.17 / 11.20 / 11.21',
    title: '宣称、检查、核验',
    action: '作者主张、形式化代码、学界核验被拆成三张纸。',
    detail: '黎曼猜想的证明宣称与 Lean FRO / Mathlib 检查分开标注。',
    source: 'Lean FRO / Mathlib · 11.21 · c-018/c-019/c-020',
    claim: 'c-019',
    accent: '#D9B5FF',
    values: ['作者主张', '代码检查通过', '学界核验继续'],
    kind: 'math',
  },
  {
    month: '12',
    date: '2026.12.11',
    title: '回到同一套题',
    action: '四个有日期的榜单点逐次亮起，最后两点停在同一条水平线上。',
    detail: 'ARC-AGI-2 semi-private：02-19 77.1%，09-02 95.0%，11-17 95.8%，12-11 95.8%。',
    source: 'ARC Prize · c-001/c-004/c-002',
    claim: 'c-002',
    accent: amber,
    values: [
      '02.19  Gemini 3.1 Pro  ·  77.1%',
      '09.02  GPT-6 Astra  ·  95.0%',
      '11.17  GPT-6.2 Astra  ·  95.8%',
      '12.11  GPT-6.3 Astra  ·  95.8%',
    ],
    kind: 'arc',
  },
];

export const yearFrames = yearMonths.length * 300;
const active = (f: number) => Math.min(yearMonths.length - 1, Math.floor(f / 300));
function Icon({kind, f, accent}: {kind: Month['kind']; f: number; accent: string}) {
  const p = ease(f, 20, 90);
  const common = {stroke: accent, strokeWidth: 5, fill: 'none'};
  if (kind === 'shops')
    return (
      <g transform="translate(1210 350)">
        {range(3).map((i) => (
          <g key={i} transform={'translate(' + i * 230 + ' 0)'}>
            <path d="M0 360V60H180V360" stroke="#214451" strokeWidth="12" fill="#0A1B24" />
            <path d="M-20 74H200L170 22H10Z" fill={i === 1 ? accent : '#285465'} />
            <rect x="25" y="115" width="130" height="14" fill={accent} opacity=".35" />
            <rect x="25" y="165" width={90 * p} height="12" fill={accent} />
          </g>
        ))}
        <path d="M210 290h110l28 70H240z" {...common} />
        <circle cx="250" cy="383" r="15" {...common} />
        <circle cx="315" cy="383" r="15" {...common} />
      </g>
    );
  if (kind === 'tea')
    return (
      <g transform="translate(1330 190) rotate(-4)">
        <path d="M-110 0L-80 430Q0 470 80 430L110 0Z" fill="#C56A39" stroke={white} strokeWidth="6" />
        <ellipse cy="0" rx="115" ry="27" fill="#F6EFE0" stroke={white} strokeWidth="5" />
        <path d="M36 0V-180" stroke="#EF7447" strokeWidth="18" />
        <circle cx="-34" cy="245" r="19" fill="#3A1E18" />
        <circle cx="24" cy="300" r="19" fill="#3A1E18" />
        <rect x="-62" y="90" width="124" height="78" fill="#FFF4D6" />
        <text x="-40" y="142" fill="#9D3724" fontSize="28" fontFamily={mono}>
          免单
        </text>
      </g>
    );
  if (kind === 'robot')
    return (
      <g transform="translate(1280 280)">
        <path d="M0 380H500" stroke="#244F60" strokeWidth="7" />
        <path d="M380 60L160 150L290 280" stroke="#214451" strokeWidth="80" fill="none" />
        <path d="M380 60L160 150L290 280" stroke={accent} strokeWidth="20" fill="none" />
        <path d="M130 310Q250 250 390 310L360 360H150Z" fill="#C86E39" stroke={white} strokeWidth="5" />
      </g>
    );
  if (kind === 'kanban')
    return (
      <g transform="translate(1150 270)">
        {range(3).map((i) => (
          <g key={i} transform={'translate(' + i * 220 + ' 0)'}>
            <rect
              width="180"
              height="300"
              rx="8"
              fill="#0A1C25"
              stroke={i === 1 ? accent : '#315465'}
              strokeWidth="4"
            />
            <text x="20" y="45" fill={accent} fontFamily={mono} fontSize="22">
              {['TODO', 'WORKER', 'DONE'][i]}
            </text>
            {range(3).map((j) => (
              <rect
                key={j}
                x="18"
                y={80 + j * 66}
                width="144"
                height="40"
                fill={j === i ? accent : '#234452'}
                opacity={j === i ? 0.9 : 0.45}
              />
            ))}
          </g>
        ))}
        <path d={'M180 170H' + (80 + 260 * p)} stroke={white} strokeWidth="5" markerEnd="url(#arrow)" />
      </g>
    );
  if (kind === 'lab')
    return (
      <g transform="translate(1120 300)">
        <path d="M0 390H650" stroke="#315465" strokeWidth="7" />
        <path
          d="M80 390V120H160V390M250 390V170H330V390M420 390V80H500V390"
          stroke={accent}
          strokeWidth="6"
        />
        <path d="M80 120H160M250 170H330M420 80H500" stroke={white} strokeWidth="9" />
      </g>
    );
  if (kind === 'protocol')
    return (
      <g transform="translate(1150 340)">
        {['MCP', 'SKILL', 'HARNESS'].map((t, i) => (
          <g key={t} transform={'translate(' + i * 220 + ' 0)'}>
            <rect
              width="180"
              height="105"
              rx="12"
              fill="#0A1C25"
              stroke={i === 1 ? amber : accent}
              strokeWidth="4"
            />
            <text x="90" y="65" textAnchor="middle" fill={white} fontFamily={mono} fontSize="25">
              {t}
            </text>
            {i < 2 && <path d="M180 52H220" stroke={white} strokeWidth="4" />}
          </g>
        ))}
      </g>
    );
  if (kind === 'price')
    return (
      <g transform="translate(1130 260)">
        {range(3).map((i) => (
          <g key={i} transform={'translate(' + i * 205 + ' 0)'}>
            <rect width="170" height="320" fill="#0A1C25" stroke={i === 1 ? amber : accent} strokeWidth="4" />
            <text x="85" y="48" textAnchor="middle" fill={white} fontFamily={mono} fontSize="20">
              {['命中', '未命中', '输出'][i]}
            </text>
            <rect x="30" y="110" width="110" height={100 + i * 35} fill="#3A6070" />
            <rect x="30" y={220 - i * 35} width="110" height={80 + i * 25} fill={accent} />
            <text x="85" y="295" textAnchor="middle" fill={white} fontFamily={mono} fontSize="20">
              峰 / 闲
            </text>
          </g>
        ))}
      </g>
    );
  if (kind === 'arc')
    return (
      <g transform="translate(1080 210)">
        {[77.1, 95, 95.8, 95.8].map((v, i) => (
          <g key={i} transform={'translate(0 ' + i * 115 + ')'} opacity={ease(f, 20 + i * 22, 62 + i * 22)}>
            <text x="0" y="32" fill={soft} fontFamily={mono} fontSize="23">
              {['02.19', '09.02', '11.17', '12.11'][i]}
            </text>
            <rect x="150" y="2" width="590" height="38" fill="#1B3A48" />
            <rect x="150" y="2" width={(590 * v) / 100} height="38" fill={i > 1 ? amber : accent} />
            <text x="770" y="32" fill={i > 1 ? amber : white} fontFamily={mono} fontSize="29">
              {v}%
            </text>
          </g>
        ))}
      </g>
    );
  return (
    <g transform="translate(1150 260)">
      <path d="M0 420L160 80L320 420L480 80L640 420" stroke={accent} strokeWidth="8" fill="none" />
      <circle cx={160} cy="80" r="14" fill={white} />
      <circle cx={480} cy="80" r="14" fill={amber} />
    </g>
  );
}

function MonthCard({m, f}: {m: Month; f: number}) {
  const local = f % 300;
  const inP = ease(local, 0, 25);
  return (
    <AbsoluteFill
      style={{
        background: 'radial-gradient(ellipse at 70% 46%,' + m.accent + '28,#061018 72%)',
        color: white,
        fontFamily: sans,
      }}
    >
      <div
        style={{
          position: 'absolute',
          left: 112,
          top: 78,
          fontFamily: mono,
          fontSize: 30,
          letterSpacing: 4,
          color: m.accent,
          opacity: inP,
        }}
      >
        {m.date}
      </div>
      <div
        style={{
          position: 'absolute',
          left: 112,
          top: 170,
          fontFamily: serif,
          fontSize: 72,
          fontWeight: 700,
          opacity: ease(local, 10, 35),
        }}
      >
        {m.month} · {m.title}
      </div>
      <div
        style={{
          position: 'absolute',
          left: 120,
          top: 340,
          width: 780,
          fontFamily: serif,
          fontSize: 38,
          lineHeight: 1.55,
          opacity: ease(local, 35, 60),
        }}
      >
        {m.action}
      </div>
      <div
        style={{
          position: 'absolute',
          left: 120,
          top: 535,
          width: 740,
          fontFamily: sans,
          fontSize: 27,
          lineHeight: 1.7,
          color: '#bed6d8',
          opacity: ease(local, 48, 72),
        }}
      >
        {m.detail}
      </div>
      <div
        style={{
          position: 'absolute',
          left: 120,
          top: 867,
          fontFamily: mono,
          fontSize: 21,
          color: '#bed6d8',
          opacity: ease(local, 64, 82),
        }}
      >
        {m.source}
      </div>
      <svg width="1920" height="1080" style={{position: 'absolute', inset: 0}}>
        <defs>
          <marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto">
            <path d="M0 0L8 3L0 6Z" fill={white} />
          </marker>
        </defs>
        <Icon kind={m.kind} f={local} accent={m.accent} />
      </svg>
      {m.values && (
        <div
          style={{
            position: 'absolute',
            right: 120,
            top: 770,
            fontFamily: mono,
            fontSize: 22,
            color: m.accent,
            lineHeight: 1.7,
            textAlign: 'right',
            opacity: ease(local, 85, 110),
          }}
        >
          {m.values.map((v) => (
            <div key={v}>{v}</div>
          ))}
        </div>
      )}
      <div
        style={{position: 'absolute', right: 116, top: 82, fontFamily: mono, fontSize: 18, color: '#bed6d8'}}
      >
        SOURCE / {m.claim}
      </div>
    </AbsoluteFill>
  );
}

export const FullYear: React.FC<{captions?: boolean}> = ({captions = true}) => {
  const f = useCurrentFrame();
  const m = yearMonths[active(f)];
  const local = f % 300;
  return (
    <AbsoluteFill>
      <MonthCard m={m} f={f} />
      <Texture f={f} />
      {captions && (
        <div
          style={{
            position: 'absolute',
            left: 112,
            bottom: 44,
            fontFamily: serif,
            fontSize: 25,
            color: '#FFF4D6',
            opacity: ease(local, 90, 115),
          }}
        >
          {m.action}
        </div>
      )}
      <div
        style={{
          position: 'absolute',
          right: 112,
          bottom: 44,
          fontFamily: mono,
          fontSize: 17,
          color: '#bed6d8',
        }}
      >
        {active(f) + 1} / 12 · 300f
      </div>
    </AbsoluteFill>
  );
};
