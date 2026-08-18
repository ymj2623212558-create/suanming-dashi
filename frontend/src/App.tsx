import { useState, useEffect, useMemo, memo, useRef } from "react";

const API = "/api";
type Tab = "bazi" | "tarot" | "meihua" | "chouqian";
const TABS: { id: Tab; label: string; emoji: string }[] = [
  { id: "bazi", label: "八字", emoji: "🎯" },{ id: "tarot", label: "塔罗", emoji: "🃏" },{ id: "meihua", label: "梅花", emoji: "🌸" },{ id: "chouqian", label: "抽签", emoji: "🥢" },
];
interface HistoryItem { type: Tab; time: string; result: any; aiReading?: string; question?: string; }

// ═══════════ 八字命盘 SVG 组件 ═══════════
function BaziChart({ pillars, dayMaster, dayMasterWuxing, wuxingMap }: {
  pillars: Record<string, string>;
  dayMaster: string;
  dayMasterWuxing: string;
  wuxingMap: Record<string, string>;
}) {
  const stars = useMemo(() => {
    const result: { x: number; y: number; r: number; o: number }[] = [];
    for (let i = 0; i < 50; i++) {
      const x = 8 + ((i * 137.508 + 43) % 384);
      const y = 12 + ((i * 283.147 + 71) % 416);
      const dx = x - 200, dy = y - 225;
      if (Math.sqrt(dx * dx + dy * dy) < 48) continue;
      result.push({ x, y, r: 0.3 + (i % 5) * 0.35, o: 0.12 + (i % 9) * 0.07 });
    }
    return result;
  }, []);
  const wuxingColors: Record<string, string> = { 金: "#ffd700", 木: "#4caf50", 水: "#64b5f6", 火: "#ef5350", 土: "#ff9800" };
  const wuxingNames = ["金", "木", "水", "火", "土"];
  const pillarNames: Record<string, string> = { year: "年柱", month: "月柱", day: "日柱", hour: "时柱" };
  const pillarsOrder = ["year", "month", "day", "hour"];
  const angles: Record<string, number> = { year: -90, month: 0, day: 90, hour: 180 };
  const pos = (angle: number, dist: number) => ({ x: 200 + dist * Math.cos(angle * Math.PI / 180), y: 225 + dist * Math.sin(angle * Math.PI / 180) });

  return (<svg viewBox="0 0 400 440" style={{ maxWidth: "100%", height: "auto", display: "block", margin: "0 auto" }} role="img" aria-label="八字命盘">
    <defs>
      <radialGradient id="bgGradBz" cx="50%" cy="50%"><stop offset="0%" stopColor="#0d1b3e"/><stop offset="55%" stopColor="#080d1f"/><stop offset="100%" stopColor="#030610"/></radialGradient>
      <radialGradient id="centerGlowBz" cx="50%" cy="50%"><stop offset="0%" stopColor="rgba(255,215,0,0.28)"/><stop offset="60%" stopColor="rgba(255,215,0,0.04)"/><stop offset="100%" stopColor="rgba(255,215,0,0)"/></radialGradient>
      <filter id="glowBz"><feGaussianBlur stdDeviation="2.5" result="blur"/><feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
      <filter id="glowStrongBz"><feGaussianBlur stdDeviation="5" result="blur"/><feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
      <linearGradient id="ringGradBz" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stopColor="rgba(100,180,255,0.15)"/><stop offset="50%" stopColor="rgba(180,140,255,0.1)"/><stop offset="100%" stopColor="rgba(100,180,255,0.15)"/></linearGradient>
    </defs>
    <rect width="400" height="440" fill="url(#bgGradBz)" rx="16"/>
    {stars.map((s, i) => <circle key={i} cx={s.x} cy={s.y} r={s.r} fill="white" opacity={s.o}/>)}
    <circle cx={200} cy={225} r={175} fill="none" stroke="rgba(255,255,255,0.04)" strokeWidth="0.5"/>
    <circle cx={200} cy={225} r={165} fill="none" stroke="url(#ringGradBz)" strokeWidth="1.2" strokeDasharray="5 12"/>
    <circle cx={200} cy={225} r={110} fill="none" stroke="rgba(255,255,255,0.06)" strokeWidth="0.5" strokeDasharray="2 6"/>
    {wuxingNames.map((w, i) => {
      const angle = -90 + i * 72 + 36;
      const p = pos(angle, 151);
      let count = 0;
      if (wuxingMap) Object.values(wuxingMap).forEach(v => { if (v.includes(w)) count++; });
      const color = wuxingColors[w] || "#fff";
      return (<g key={w}>
        <circle cx={p.x} cy={p.y} r={18} fill="rgba(10,16,30,0.85)" stroke={color} strokeWidth="1.3" filter="url(#glowBz)"/>
        <text x={p.x} y={p.y - 3} textAnchor="middle" fill={color} fontSize="12" fontWeight="700" fontFamily="system-ui, -apple-system, sans-serif">{w}</text>
        <text x={p.x} y={p.y + 11} textAnchor="middle" fill="rgba(255,255,255,0.45)" fontSize="9" fontFamily="system-ui, -apple-system, sans-serif">{count}</text>
      </g>);
    })}
    {pillarsOrder.map(k => {
      const value = pillars?.[k] || "——";
      const angle = angles[k];
      const p = pos(angle, 100);
      const isDay = k === "day";
      const r = isDay ? 22 : 19;
      return (<g key={k}>
        <line x1={200} y1={225} x2={p.x} y2={p.y} stroke="rgba(255,255,255,0.08)" strokeWidth="0.7"/>
        <circle cx={p.x} cy={p.y} r={r} fill="rgba(8,14,28,0.92)" stroke={isDay ? "#ffd700" : "rgba(255,255,255,0.2)"} strokeWidth={isDay ? "1.4" : "0.7"}/>
        <text x={p.x} y={p.y - 6} textAnchor="middle" fill="rgba(255,255,255,0.4)" fontSize="9" fontFamily="system-ui, -apple-system, sans-serif">{pillarNames[k]}</text>
        <text x={p.x} y={p.y + 8} textAnchor="middle" fill="white" fontSize="12" fontWeight="700" fontFamily="system-ui, -apple-system, sans-serif">{value}</text>
      </g>);
    })}
    <circle cx={200} cy={225} r={48} fill="url(#centerGlowBz)" opacity="0.7"/>
    <circle cx={200} cy={225} r={31} fill="rgba(8,12,26,0.96)" stroke="#ffd700" strokeWidth="1.6" filter="url(#glowStrongBz)"/>
    <text x={200} y={216} textAnchor="middle" fill="rgba(255,215,0,0.7)" fontSize="10" fontWeight="600" fontFamily="system-ui, -apple-system, sans-serif">日 主</text>
    <text x={200} y={235} textAnchor="middle" fill="white" fontSize="18" fontWeight="800" fontFamily="system-ui, -apple-system, sans-serif">{dayMaster}</text>
    <text x={200} y={251} textAnchor="middle" fill="rgba(255,255,255,0.45)" fontSize="10" fontFamily="system-ui, -apple-system, sans-serif">{dayMasterWuxing}命</text>
    <text x={200} y={26} textAnchor="middle" fill="rgba(255,255,255,0.45)" fontSize="10" letterSpacing="5" fontFamily="system-ui, -apple-system, sans-serif">八 字 命 盘</text>
    <text x={200} y={418} textAnchor="middle" fill="rgba(255,255,255,0.15)" fontSize="7" fontFamily="system-ui, -apple-system, sans-serif">✦ 仅供娱乐参考 ✦</text>
  </svg>);
}

// ═══════════ 动态背景 ═══════════
const ChouqianFX = memo(function() {
  const sticks = useMemo(() => Array.from({ length: 100 }, (_, i) => ({ id: i, top: 5 + Math.random() * 80, delay: i * 0.12, duration: 1.2 + Math.random() * 1.5, length: 250 + Math.random() * 150, angle: -8 + Math.random() * 16, opacity: 0.25 + Math.random() * 0.4 })), []);
  return (<>{sticks.map(s => <div key={s.id} style={{ position: "absolute", left: "-440px", top: `${s.top}%`, width: s.length, height: "5px", background: `linear-gradient(90deg, transparent, rgba(210,185,130,${s.opacity}) 8%, rgba(220,195,145,${s.opacity + 0.1}) 40%, rgba(230,200,150,${s.opacity + 0.15}) 100%)`, borderRadius: "0 3px 3px 0", transform: `rotate(${s.angle}deg)`, opacity: 0, animation: `stickFly2 ${s.duration}s ${s.delay}s linear infinite`, pointerEvents: "none" }}/>)}
    <style>{`@keyframes stickFly2 { 0% { transform: translateX(0) rotate(var(--a,0deg)); opacity:0; } 2% { opacity:0.7; } 15% { opacity:0.9; } 85% { opacity:0.5; } 100% { transform: translateX(calc(100vw + 880px)) rotate(var(--a,0deg)); opacity:0; } }`}</style>
  </>);
});
const TarotFX = memo(function() {
  const symbols = ["★","☽","☀","♆","☿","♃","♄","⬡","✦","◈","△","◎"];
  const cards = useMemo(() => Array.from({ length: 78 }, (_, i) => ({ id: i, angle: i / 78 * 360, distance: 400 + Math.random() * 500, delay: i / 78 * 10, duration: 4 + Math.random() * 3, rotate: -30 + Math.random() * 60, symbol: symbols[Math.floor(Math.random() * symbols.length)], bg: `rgba(${60 + Math.random() * 60},${20 + Math.random() * 40},${100 + Math.random() * 80},${0.4 + Math.random() * 0.4})` })), []);
  return (<div className="bg-layer" style={{ pointerEvents: "none", display: "flex", alignItems: "center", justifyContent: "center" }}>
    {cards.map(c => { const rad = (c.angle - 90) * Math.PI / 180; const x = Math.cos(rad) * c.distance; const y = Math.sin(rad) * c.distance; return (
      <div key={c.id} style={{ position: "absolute", left: `calc(50% + ${x}px)`, top: `calc(50% + ${y}px)`, width: "44px", height: "62px", borderRadius: "4px", background: c.bg, border: "2px solid rgba(180,150,220,0.35)", transform: `rotate(${c.rotate}deg)`, opacity: 0, animation: `cardBurst ${c.duration}s ${c.delay}s ease-out infinite` }}><span style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", fontSize: "18px", color: "rgba(255,255,255,0.8)" }}>{c.symbol}</span></div>
    ); })}
    <style>{`@keyframes cardBurst { 0% { transform: scale(0.3) rotate(${0}deg); opacity: 0; } 10% { opacity: 0.9; } 90% { opacity: 0.4; } 100% { transform: scale(1) rotate(var(--r,20deg)) translateY(-40px); opacity: 0; } }`}</style>
  </div>);
});
const MeihuaFX = memo(function() {
  const petals = useMemo(() => Array.from({ length: 25 }, (_, i) => ({ id: i, left: Math.random() * 100, size: 6 + Math.random() * 8, delay: Math.random() * 10, duration: 5 + Math.random() * 8, color: `rgba(${210 + Math.random() * 45},${150 + Math.random() * 50},${160 + Math.random() * 40},${0.35 + Math.random() * 0.35})` })), []);
  return (<>{petals.map(p => <div key={p.id} style={{ position: "absolute", left: `${p.left}%`, top: "-20px", width: p.size, height: p.size, borderRadius: "50% 0 50% 50%", background: p.color, opacity: 0, animation: `petalFall ${p.duration}s ${p.delay}s ease-in-out infinite` }}/>)}
    <style>{`@keyframes petalFall { 0% { transform: translateY(0) rotate(0deg); opacity: 0; } 10% { opacity: 0.8; } 100% { transform: translateY(105vh) rotate(360deg); opacity: 0; } }`}</style>
  </>);
});
const BaziFX = memo(function() {
  const heavens = ["甲","乙","丙","丁","戊","己","庚","辛","壬","癸","子","丑","寅","卯","辰","巳","午","未","申","酉","戌","亥"];
  return (<div style={{ pointerEvents: "none", position: "absolute", inset: 0 }}>
    <div style={{ position: "absolute", left: "50%", top: "50%", transform: "translate(-50%,-50%)", width: "640px", height: "640px", borderRadius: "50%", animation: "compassInner 20s linear infinite" }}>
      {heavens.map((c, i) => { const rad = (i / 22 * 360 - 90) * Math.PI / 180; return <span key={i} style={{ position: "absolute", left: 320 + 300 * Math.cos(rad) - 10, top: 320 + 300 * Math.sin(rad) - 11, fontSize: "20px", color: "rgba(220,200,140,0.5)", fontFamily: "serif", fontWeight: "bold" }}>{c}</span>; })}
    </div>
    {["rgba(255,255,240,0.15)","rgba(150,210,170,0.12)","rgba(100,140,220,0.12)","rgba(230,130,100,0.12)","rgba(210,180,100,0.12)"].map((color, i) => (
      <div key={i} style={{ position: "absolute", left: "50%", top: "50%", width: `${380 + i * 70}px`, height: `${380 + i * 70}px`, transform: "translate(-50%,-50%)", borderRadius: "50%", border: `2px dashed ${color}`, animation: `compassOrbit ${18 - i * 3}s linear ${i % 2 ? "normal" : "reverse"} infinite` }}/>
    ))}
    <style>{`@keyframes compassInner { from{transform:translate(-50%,-50%) rotate(0deg)} to{transform:translate(-50%,-50%) rotate(360deg)} } @keyframes compassOrbit { from{transform:translate(-50%,-50%) rotate(0deg)} to{transform:translate(-50%,-50%) rotate(360deg)} }`}</style>
  </div>);
});
function Background({ tab }: { tab: Tab }) {
  const particles = useMemo(() => {
    switch (tab) {
      case "chouqian": return Array.from({ length: 40 }, (_, i) => ({ id: i, left: Math.random() * 100, top: 50 + Math.random() * 50, size: 2 + Math.random() * 4, delay: Math.random() * 6, duration: 3 + Math.random() * 6, color: `rgba(${220 + Math.random() * 35},${170 + Math.random() * 50},${50 + Math.random() * 50},${0.5 + Math.random() * 0.4})` }));
      case "tarot": return Array.from({ length: 100 }, (_, i) => { const big = Math.random() < 0.15; return { id: i, left: Math.random() * 100, top: Math.random() * 100, size: big ? 2.5 + Math.random() * 3 : 0.8 + Math.random() * 2, delay: Math.random() * 5, duration: big ? 2 + Math.random() * 3 : 1 + Math.random() * 4, color: Math.random() < 0.5 ? "rgba(255,255,255,0.9)" : Math.random() < 0.75 ? "rgba(200,180,255,0.7)" : "rgba(150,200,255,0.6)" }; });
      case "meihua": return Array.from({ length: 25 }, (_, i) => ({ id: i, left: Math.random() * 100, top: Math.random() * 100, size: 6 + Math.random() * 8, delay: Math.random() * 10, duration: 5 + Math.random() * 8, color: `rgba(${210 + Math.random() * 45},${150 + Math.random() * 50},${160 + Math.random() * 40},${0.35 + Math.random() * 0.35})` }));
      default: return Array.from({ length: 50 }, (_, i) => ({ id: i, left: Math.random() * 100, top: Math.random() * 100, size: 2 + Math.random() * 4, delay: Math.random() * 8, duration: 4 + Math.random() * 8, color: ["rgba(255,255,240,0.7)","rgba(150,220,180,0.55)","rgba(100,130,220,0.5)","rgba(240,140,100,0.55)","rgba(220,190,100,0.55)"][i % 5] }));
    }
  }, [tab]);
  return (<>
    <div className={`bg-layer bg-${tab}`}/>
    <div className="bg-layer" style={{ pointerEvents: "none" }}>
      {tab === "chouqian" && <ChouqianFX/>}
      {tab === "tarot" && <TarotFX/>}
      {tab === "meihua" && <MeihuaFX/>}
      {tab === "bazi" && <BaziFX/>}
    </div>
    <div className="bg-layer" style={{ pointerEvents: "none" }}>
      {particles.map(p => <div key={p.id} style={{ position: "absolute", left: `${p.left}%`, top: `${p.top}%`, width: p.size, height: p.size, borderRadius: "50%", background: p.color, opacity: 0, animation: `${tab === "chouqian" ? "smokeUp" : tab === "meihua" ? "petalFall" : tab === "bazi" ? "floatDrift" : "twinkle"} ${p.duration}s ${p.delay}s ease-in-out infinite` }}/>)}
    </div>
  </>);
}

// ═══════════ AI Carousel（三段式解读）═══════════
function AICarousel({ reading }: { reading: string }) {
  const [page, setPage] = useState(0);
  const touchStart = useRef(0);
  const titles = ["【你现在的处境】","【给你的建议】","【接下来的走向】"];
  const icons = ["🔍","💡","🔮"];
  const themes = [
    { bg: "#eff6ff", border: "#3b82f6", text: "#1e40af" },
    { bg: "#fef3c7", border: "#92400e", text: "#92400e" },
    { bg: "#ecfdf5", border: "#10b981", text: "#065f46" },
  ];
  const sections: { title: string; body: string }[] = [];
  let rest = reading;
  for (let i = 0; i < titles.length; i++) {
    const start = rest.indexOf(titles[i]);
    if (start === -1) continue;
    const title = titles[i].replace(/【|】/g, "");
    const nextIdx = titles.slice(i + 1).map(t => rest.indexOf(t)).filter(x => x > 0);
    const end = nextIdx.length > 0 ? Math.min(...nextIdx) : rest.length;
    const body = rest.slice(start + titles[i].length, end).trim();
    sections.push({ title, body });
  }
  if (sections.length === 0) return (
    <div className="mt-4">
      <p className="text-xs font-semibold mb-2" style={{ color: "var(--apple-blue)" }}>🤖 AI 解读</p>
      <div className="text-sm leading-relaxed whitespace-pre-line" style={{ color: "var(--text)", fontSize: 15 }}>{reading}</div>
    </div>
  );
  return (
    <div className="mt-4">
      <p className="text-xs font-semibold mb-3" style={{ color: "var(--apple-blue)", letterSpacing: "-0.12px" }}>🤖 AI 解读 · 左滑翻页</p>
      <div className="swipe-container" style={{ overflow: "hidden", borderRadius: 16, position: "relative" }}
        onTouchStart={e => { touchStart.current = e.touches[0].clientX; }}
        onTouchEnd={e => { const d = touchStart.current - e.changedTouches[0].clientX; if (d > 50) setPage(Math.min(page + 1, sections.length - 1)); if (d < -50) setPage(Math.max(page - 1, 0)); }}>
        <div style={{ display: "flex", transition: "transform 0.35s cubic-bezier(0.22,0,0.2,1)", transform: `translateX(-${page * 100}%)` }}>
          {sections.map((s, i) => (
            <div key={i} style={{ flex: "0 0 100%", minHeight: 200, background: themes[i].bg, padding: "20px 16px", borderLeft: `4px solid ${themes[i].border}` }}>
              <div style={{ fontWeight: 700, fontSize: 17, color: themes[i].text, marginBottom: 10 }}>{icons[i]} {s.title}</div>
              <div style={{ fontSize: 15, lineHeight: 1.8, whiteSpace: "pre-line", color: "var(--text)" }}>{s.body}</div>
            </div>
          ))}
        </div>
        <div style={{ display: "flex", justifyContent: "center", gap: 8, padding: "12px 0" }}>
          {sections.map((_, i) => <div key={i} onClick={() => setPage(i)} style={{ width: 8, height: 8, borderRadius: "50%", cursor: "pointer", background: i === page ? themes[i].border : "#d1d5db", transition: "background 0.3s" }}/>)}
        </div>
      </div>
      <div style={{ display: "flex", justifyContent: "space-between", marginTop: 8 }}>
        <button onClick={() => setPage(Math.max(page - 1, 0))} disabled={page === 0} style={{ background: "none", border: "none", color: page === 0 ? "#d1d5db" : "var(--apple-blue)", cursor: page === 0 ? "default" : "pointer", fontSize: 24 }}>‹</button>
        <span style={{ fontSize: 13, color: "var(--text-tertiary)" }}>{page + 1} / {sections.length}</span>
        <button onClick={() => setPage(Math.min(page + 1, sections.length - 1))} disabled={page === sections.length - 1} style={{ background: "none", border: "none", color: page === sections.length - 1 ? "#d1d5db" : "var(--apple-blue)", cursor: page === sections.length - 1 ? "default" : "pointer", fontSize: 24 }}>›</button>
      </div>
    </div>
  );
}

// ═══════════ 启动页（ORACLE + 四卡选择）═══════════
function Splash({ onEnter }: { onEnter: (tab: Tab) => void }) {
  const [show, setShow] = useState(false);
  useEffect(() => { const t = setTimeout(() => setShow(true), 2300); return () => clearTimeout(t); }, []);
  const cards = [
    { tab: "chouqian" as Tab, emoji: "🥢", name: "观音灵签", delay: 0 },
    { tab: "tarot" as Tab, emoji: "🃏", name: "塔罗占卜", delay: 0.1 },
    { tab: "meihua" as Tab, emoji: "🌸", name: "梅花易数", delay: 0.2 },
    { tab: "bazi" as Tab, emoji: "🎯", name: "八字排盘", delay: 0.3 },
  ];
  return (
    <div className="splash-screen">
      <svg className="oracle-svg" viewBox="0 0 500 120" width={320} height={78} style={{ marginBottom: 40 }}>
        <defs>
          <linearGradient id="mintBlue" x1="0" y1="0" x2="500" y2="0" gradientUnits="userSpaceOnUse">
            <stop offset="0%" stopColor="#5EBFB4"/><stop offset="60%" stopColor="#6BAFD0"/><stop offset="100%" stopColor="#7D99E0"/>
          </linearGradient>
          <linearGradient id="topShine" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="rgba(255,255,255,0.5)"/><stop offset="45%" stopColor="rgba(255,255,255,0.05)"/><stop offset="100%" stopColor="rgba(255,255,255,0)"/>
          </linearGradient>
          <filter id="softShadow"><feDropShadow dx="0" dy="4" stdDeviation="8" floodColor="rgba(0,0,0,0.3)" floodOpacity="0.3" result="white"/><feComposite in="white" in2="blur" operator="in" result="glow"/><feMerge><feMergeNode in="glow"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
          <clipPath id="sweepMask"><rect x="0" y="0" width="500" height="120" className="sweep-rect"/></clipPath>
        </defs>
        <g fontFamily="'Nunito','Segoe UI',system-ui,sans-serif" fontSize="62" fontStyle="italic" fontWeight="900" textAnchor="middle" clipPath="url(#sweepMask)">
          <text x="250" y="72" fill="rgba(0,0,0,0.05)" filter="url(#softShadow)">ORACLE</text>
          <text x="250" y="70" fill="url(#mintBlue)" filter="url(#glassEdge)">ORACLE</text>
          <text x="250" y="70" fill="url(#topShine)">ORACLE</text>
        </g>
      </svg>
      <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "center", gap: 24, maxWidth: 340, opacity: show ? 1 : 0, transition: "opacity 0.8s ease-out", pointerEvents: show ? "auto" : "none" }}>
        {cards.map((c, i) => (
          <div key={i} className="leather-card" onClick={() => onEnter(c.tab)} style={{ animationDelay: `${2.3 + c.delay}s`, width: 140, height: 170, position: "relative" }}>
            <div className="thumbtack"/>
            <div className="leather-paper"><div className="paper-inner">
              <div style={{ fontSize: 36, lineHeight: 1, marginBottom: 8 }}>{c.emoji}</div>
              <div style={{ fontSize: 15, fontWeight: 700, letterSpacing: "0.5px", color: "#3d2b1f" }}>{c.name}</div>
            </div></div>
          </div>
        ))}
      </div>
      <style>{`
        .leather-card { cursor: pointer; animation: cardFloatIn 0.6s ease-out both; }
        .leather-card:nth-child(1) { animation: cardFloatIn 0.6s ease-out both, swayRight 5s ease-in-out infinite; }
        .leather-card:nth-child(2) { animation: cardFloatIn 0.6s ease-out both, swayLeft 4s ease-in-out infinite; animation-delay: 0s, 0.8s; }
        .leather-card:nth-child(3) { animation: cardFloatIn 0.6s ease-out both, swayRotate 6s ease-in-out infinite; animation-delay: 0s, 1.5s; }
        .leather-card:nth-child(4) { animation: cardFloatIn 0.6s ease-out both, swayJitter 3.5s ease-in-out infinite; animation-delay: 0s, 0.3s; }
        .thumbtack { position: absolute; top: -4px; left: 50%; transform: translateX(-50%); z-index: 2; width: 22px; height: 22px; border-radius: 50%; background: linear-gradient(135deg, #e8e8ec 0%, #a0a0a8 40%, #d0d0d4 60%, #909098 100%); box-shadow: 0 2px 6px rgba(0,0,0,0.3), inset 0 1px 2px rgba(255,255,255,0.5); }
        .thumbtack::after { content: ''; position: absolute; top: 14px; left: 50%; transform: translateX(-50%); width: 2px; height: 12px; background: linear-gradient(180deg, #c0c0c8, transparent); }
        .leather-paper { margin-top: 12px; width: 100%; height: 100%; background: linear-gradient(175deg, #dcd3c0 0%, #d4c5a9 15%, #cbb999 30%, #d0c0a5 50%, #c8b592 70%, #d4c5a9 85%, #ddd4c2 100%); border-radius: 4px; box-shadow: 2px 3px 12px rgba(0,0,0,0.2), inset 0 0 30px rgba(139,119,90,0.08); position: relative; overflow: hidden; }
        .leather-paper::before { content: ''; position: absolute; inset: 0; background: repeating-linear-gradient(0deg, transparent, transparent 2px, rgba(139,119,90,0.03) 2px, rgba(139,119,90,0.03) 3px); pointer-events: none; }
        .leather-paper::after { content: ''; position: absolute; top: 0; left: 0; right: 0; bottom: 0; background: radial-gradient(ellipse at 50% 0%, rgba(255,255,255,0.08) 0%, transparent 60%); pointer-events: none; }
        .paper-inner { display: flex; flex-direction: column; align-items: center; justify-content: center; height: 100%; position: relative; z-index: 1; }
        @keyframes cardFloatIn { from { opacity: 0; transform: translateY(30px) scale(0.9); } to { opacity: 1; transform: translateY(0) scale(1); } }
        @keyframes swayRight { 0%, 100% { transform: rotate(0.5deg) translate(0,0); } 30% { transform: rotate(3deg) translate(4px,-3px); } 60% { transform: rotate(1deg) translate(8px,-1px); } 85% { transform: rotate(2.5deg) translate(3px,-4px); } }
        @keyframes swayLeft { 0%, 100% { transform: rotate(-0.5deg) translate(0,0); } 35% { transform: rotate(-3.5deg) translate(-6px,-4px); } 65% { transform: rotate(-1deg) translate(-3px,-2px); } 90% { transform: rotate(-2.5deg) translate(-7px,-1px); } }
        @keyframes swayRotate { 0%, 100% { transform: rotate(0deg) translate(0,0); } 25% { transform: rotate(2deg) translate(2px,-2px); } 50% { transform: rotate(-1.5deg) translate(-2px,-1px); } 75% { transform: rotate(1deg) translate(1px,-3px); } }
        @keyframes swayJitter { 0%, 100% { transform: translate(0,0); } 15% { transform: translate(5px,-4px); } 35% { transform: translate(-3px,-6px); } 55% { transform: translate(6px,-2px); } 75% { transform: translate(-5px,-5px); } 90% { transform: translate(2px,-1px); } }
      `}</style>
    </div>
  );
}

// ═══════════ 主应用 ═══════════
export default function App() {
  const [entered, setEntered] = useState(false);
  const [initialTab, setInitialTab] = useState<Tab>("chouqian");
  if (!entered) return <Splash onEnter={t => { setInitialTab(t); setEntered(true); }} />;
  return <MainApp initialTab={initialTab} />;
}

function MainApp({ initialTab }: { initialTab: Tab }) {
  const [tab, setTab] = useState<Tab>(initialTab);
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState<Record<Tab, any>>({} as Record<Tab, any>);
  const [aiReadings, setAiReadings] = useState<Record<Tab, string>>({} as Record<Tab, string>);
  const [aiLoading, setAiLoading] = useState(false);
  const [showHistory, setShowHistory] = useState(false);
  const [showSettings, setShowSettings] = useState(false);
  const [history, setHistory] = useState<HistoryItem[]>([]);
  const [apiKey, setApiKey] = useState("");
  const [apiBase, setApiBase] = useState("");
  const [apiModel, setApiModel] = useState("");
  const [darkMode, setDarkMode] = useState(false);

  useEffect(() => { document.documentElement.setAttribute("data-theme", darkMode ? "dark" : "light"); }, [darkMode]);
  useEffect(() => {
    setApiKey(localStorage.getItem("fortune_api_key") || "");
    setApiBase(localStorage.getItem("fortune_api_base") || "");
    setApiModel(localStorage.getItem("fortune_api_model") || "");
    try { const h = localStorage.getItem("fortune_history"); if (h) setHistory(JSON.parse(h)); } catch {}
  }, []);
  useEffect(() => {
    const bg: Record<Tab, string> = { chouqian: "#2a180e", tarot: "#0a0418", meihua: "#08140e", bazi: "#050a15" };
    document.body.style.background = bg[tab];
  }, [tab]);

  const result = results[tab];
  const aiReading = aiReadings[tab] || "";
  const setResult = (v: any) => setResults(prev => ({ ...prev, [tab]: v }));
  const setAiReading = (v: string) => setAiReadings(prev => ({ ...prev, [tab]: v }));

  function addHistory(type: Tab, r: any, aiReading?: string, question?: string) {
    const item: HistoryItem = { type, time: new Date().toLocaleString("zh-CN"), result: r, aiReading, question };
    const next = [item, ...history].slice(0, 50);
    setHistory(next);
    localStorage.setItem("fortune_history", JSON.stringify(next));
  }
  function clearHistory() { setHistory([]); localStorage.removeItem("fortune_history"); }

  const [wish, setWish] = useState("");
  const [tarotQuestion, setTarotQuestion] = useState("");
  const [spreadType, setSpreadType] = useState<"single"|"three"|"celtic">("three");
  const [n1, setN1] = useState("");
  const [n2, setN2] = useState("");
  const [n3, setN3] = useState("");
  const [meihuaWish, setMeihuaWish] = useState("");
  const [by, setBy] = useState("1990");
  const [bm, setBm] = useState("1");
  const [bd, setBd] = useState("1");
  const [bh, setBh] = useState("12");
  const [gender, setGender] = useState("male");
  const [baziWish, setBaziWish] = useState("");

  async function doChouqian() {
    setLoading(true); setResult(null);
    try {
      const res = await fetch(`${API}/chouqian?wish=${encodeURIComponent(wish)}`, { method: "POST" });
      const data = await res.json();
      const full = { type: "chouqian", ...data };
      setResult(full); setLoading(false);
      addHistory("chouqian", full, undefined, wish);
    } catch { setLoading(false); setAiReading("占卜失败，请重试"); }
  }
  async function doTarot() {
    setLoading(true); setResult(null);
    try {
      const res = await fetch(`${API}/tarot/draw?spread=${spreadType}`, { method: "POST" });
      const data = await res.json();
      const full = { type: "tarot", ...data };
      setResult(full); setLoading(false);
      addHistory("tarot", full, undefined, tarotQuestion);
    } catch { setLoading(false); setAiReading("占卜失败，请重试"); }
  }
  async function doMeihua() {
    setLoading(true); setResult(null);
    try {
      const params = new URLSearchParams();
      if (n1) params.set("num1", n1);
      if (n2) params.set("num2", n2);
      if (n3) params.set("num3", n3);
      const res = await fetch(`${API}/meihua?${params}`, { method: "POST" });
      const data = await res.json();
      const full = { type: "meihua", wish: meihuaWish, ...data };
      setResult(full); setLoading(false);
      addHistory("meihua", full, undefined, meihuaWish);
    } catch { setLoading(false); setAiReading("占卜失败，请重试"); }
  }
  async function doBazi() {
    setLoading(true); setResult(null);
    try {
      const params = new URLSearchParams({ year: by, month: bm, day: bd, hour: bh, gender });
      const res = await fetch(`${API}/bazi?${params}`, { method: "POST" });
      const data = await res.json();
      const full = { type: "bazi", wish: baziWish, ...data };
      setResult(full); setLoading(false);
      addHistory("bazi", full, undefined, baziWish);
    } catch { setLoading(false); setAiReading("占卜失败，请重试"); }
  }

  function handleSubmit() {
    console.log("handleSubmit called, tab=", tab);
    setAiReading(""); setResult(null);
    ({ chouqian: doChouqian, tarot: doTarot, meihua: doMeihua, bazi: doBazi })[tab]();
  }

  async function doAIRead() {
    if (!result) return;
    const count = parseInt(localStorage.getItem("fortune_free_count") || "0");
    if (!apiKey && count >= 8) {
      setAiReading("🔒 免费次数已用完（共8次）。请在右上角⚙️设置中填入自己的 API Key 继续使用。");
      return;
    }
    setAiLoading(true); setAiReading("");
    try {
      const params = new URLSearchParams();
      params.set("typ", result.type);
      if (result.type === "chouqian") {
        params.set("number", result.number); params.set("ji_xiong", result.ji_xiong);
        params.set("poem", result.poem); params.set("interpret", result.interpret);
        params.set("wish", result.wish || "");
      } else if (result.type === "tarot") {
        params.set("question", tarotQuestion);
        params.set("cards_json", JSON.stringify(result.cards));
      } else if (result.type === "meihua") {
        if (result.wish) params.set("wish", result.wish);
        params.set("numbers", JSON.stringify(result.numbers));
        params.set("upper_gua", result.upper_gua); params.set("lower_gua", result.lower_gua);
        params.set("gua_number", String(result.gua_number)); params.set("changing_line", String(result.changing_line));
        params.set("ti_gua", result.ti_gua); params.set("yong_gua", result.yong_gua);
      } else if (result.type === "bazi") {
        params.set("birth", result.birth); params.set("gender", result.gender);
        if (result.wish) params.set("wish", result.wish);
        params.set("year_pillar", result.pillars?.year || "");
        params.set("month_pillar", result.pillars?.month || "");
        params.set("day_pillar", result.pillars?.day || "");
        params.set("hour_pillar", result.pillars?.hour || "");
        params.set("day_master", result.day_master);
        params.set("day_master_wuxing", result.day_master_wuxing);
        params.set("wuxing_json", JSON.stringify(result.wuxing_map));
      }
      if (apiKey) params.set("apikey", apiKey);
      if (apiBase) params.set("apibase", apiBase);
      if (apiModel) params.set("apimodel", apiModel);
      const text = await (await fetch(`${API}/ai/stream?${params}`, { method: "POST" })).text();
      setAiReading(text.replace(/\*/g, ""));
      const next = [...history];
      if (next[0]) { next[0].aiReading = text; setHistory(next); localStorage.setItem("fortune_history", JSON.stringify(next)); }
      if (!apiKey) { const c = parseInt(localStorage.getItem("fortune_free_count") || "0"); localStorage.setItem("fortune_free_count", String(c + 1)); }
    } catch { setAiReading("AI解读失败"); }
    setAiLoading(false);
  }

  const info = (title: string, text: string) => (
    <div className="mt-4 p-4 rounded-lg text-left" style={{ background: "var(--card-bg-solid)" }}>
      <p className="text-xs font-semibold mb-1" style={{ color: "var(--text)", letterSpacing: "-0.15px" }}>📖 {title}</p>
      <p className="text-xs leading-relaxed" style={{ color: "var(--text-secondary)", letterSpacing: "-0.12px" }}>{text}</p>
    </div>
  );

  return (<>
    <Background tab={tab}/>
    <style>{`@media(max-width:768px){.hero-black h1{font-size:32px!important}.hero-black p{font-size:16px!important;margin-top:4px!important}.card-apple.p-1{padding:.5rem!important}.tab-apple{padding:6px 10px!important;font-size:13px!important}.text-4xl{font-size:2.5rem!important}h2{font-size:24px!important}.grid-cols-2{grid-template-columns:1fr!important}}`}</style>
    <nav className="nav-glass px-6"><div className="flex items-center gap-4"><button onClick={()=>{setShowHistory(true);setShowSettings(false)}} style={{background:"none",border:"none",color:"white",cursor:"pointer",fontSize:16}}>📜</button></div><div className="font-semibold" style={{fontSize:15,letterSpacing:"-0.3px"}}>算命大师</div><div className="flex items-center gap-3"><button onClick={()=>setDarkMode(!darkMode)} style={{background:"none",border:"none",color:"white",cursor:"pointer",fontSize:16}}>{darkMode?"☀️":"🌙"}</button><button onClick={()=>{setShowSettings(true);setShowHistory(false)}} style={{background:"none",border:"none",color:"white",cursor:"pointer",fontSize:16}}>⚙️</button></div></nav>
    <div className="hero-black" style={tab==="chouqian"?{background:"linear-gradient(180deg,#4a3020 0%,#3a2218 40%,#2a180e 100%)"}:tab==="tarot"?{background:"linear-gradient(180deg,#1a1030 0%,#120828 40%,#0a0418 100%)"}:tab==="meihua"?{background:"linear-gradient(180deg,#1a2820 0%,#101e18 40%,#08140e 100%)"}:{background:"linear-gradient(180deg,#0a0a18 0%,#081020 40%,#050a15 100%)"}}><h1 style={{fontSize:40,fontWeight:600,lineHeight:1.1,letterSpacing:"-0.28px"}}>🔮 算命大师</h1><p style={{fontSize:21,fontWeight:400,lineHeight:1.19,marginTop:8,color:"rgba(255,255,255,0.8)",letterSpacing:"0.231px"}}>心有疑虑，不妨一问</p></div>
    <div style={{maxWidth:600,margin:"0 auto",padding:"0 16px",marginTop:-20,position:"relative",zIndex:1}}>
      <div className="card-apple p-1 flex gap-1 justify-center mb-6">{TABS.map(t=>(<button key={t.id} onClick={()=>{setResult(null);setAiReading("");setTab(t.id)}} className={`tab-apple ${tab===t.id?"active":""}`} style={{padding:"8px 14px"}}>{t.emoji} {t.label}</button>))}</div>
      <div className="card-apple p-6 anim-in">
        {tab==="chouqian"&&<div className="space-y-4 text-center"><div className="text-4xl">📜</div><h2 style={{fontSize:28,fontWeight:400,lineHeight:1.14,letterSpacing:"0.196px"}}>观音灵签</h2><p style={{fontSize:14,color:"var(--text-tertiary)",letterSpacing:"-0.224px"}}>心中默念所求之事，然后摇签</p><input value={wish} onChange={e=>setWish(e.target.value)} placeholder="你想问什么？" className="input-apple w-full text-center"/>{info("关于观音灵签","共 100 签，系统随机摇出一签。AI 结合你的心愿做白话解读。")}</div>}
        {tab==="tarot"&&<div className="space-y-4 text-center"><div className="text-4xl">🃏</div><h2 style={{fontSize:28,fontWeight:400,lineHeight:1.14,letterSpacing:"0.196px"}}>塔罗占卜</h2><p style={{fontSize:14,color:"var(--text-tertiary)",letterSpacing:"-0.224px"}}>默念你的问题，选择牌阵</p><input value={tarotQuestion} onChange={e=>setTarotQuestion(e.target.value)} placeholder="你心中所想的问题..." className="input-apple w-full"/><div className="flex gap-2 justify-center">{[{k:"single",n:"单张"},{k:"three",n:"时间之箭"},{k:"celtic",n:"凯尔特十字"}].map(s=>(<button key={s.k} onClick={()=>setSpreadType(s.k as any)} style={{fontSize:13,padding:"6px 14px",border:spreadType===s.k?"none":"1px solid var(--card-border)",background:spreadType===s.k?"var(--near-black)":"transparent",color:spreadType===s.k?"#fff":"var(--near-black)",borderRadius:980,cursor:"pointer"}}>{s.n}</button>))}</div>{info("关于塔罗占卜","78 张牌含 22 张大阿尔卡纳。系统随机抽牌，每张牌有正位/逆位两种含义。")}</div>}
        {tab==="meihua"&&<div className="space-y-4 text-center"><div className="text-4xl">🌸</div><h2 style={{fontSize:28,fontWeight:400,lineHeight:1.14,letterSpacing:"0.196px"}}>梅花易数</h2><p style={{fontSize:14,color:"var(--text-tertiary)",letterSpacing:"-0.224px"}}>随意三个数字（不填则随机）</p><div className="flex gap-3 justify-center"><input value={n1} onChange={e=>setN1(e.target.value)} placeholder="一" className="input-apple w-20 text-center text-lg"/><input value={n2} onChange={e=>setN2(e.target.value)} placeholder="二" className="input-apple w-20 text-center text-lg"/><input value={n3} onChange={e=>setN3(e.target.value)} placeholder="三" className="input-apple w-20 text-center text-lg"/></div><input value={meihuaWish} onChange={e=>setMeihuaWish(e.target.value)} placeholder="你想问什么？" className="input-apple w-full text-center"/>{info("关于梅花易数","源于北宋邵雍。三数除以 8 得上下卦、除以 6 得动爻。体卦代表自己，用卦代表所问之事。")}</div>}
        {tab==="bazi"&&<div className="space-y-4 text-center"><div className="text-4xl">🎯</div><h2 style={{fontSize:28,fontWeight:400,lineHeight:1.14,letterSpacing:"0.196px"}}>八字排盘</h2><p style={{fontSize:14,color:"var(--text-tertiary)",letterSpacing:"-0.224px"}}>输入你的出生时间</p><div className="grid grid-cols-2 gap-3 text-left">{[{l:"年",v:by,s:setBy,p:"1990"},{l:"月",v:bm,s:setBm,p:"1"},{l:"日",v:bd,s:setBd,p:"1"},{l:"时(0-23)",v:bh,s:setBh,p:"12"}].map(f=>(<div key={f.l}><label className="text-xs" style={{color:"var(--text-tertiary)",fontSize:12,letterSpacing:"-0.12px"}}>出生{f.l}</label><input value={f.v} onChange={e=>f.s(e.target.value)} className="input-apple w-full" placeholder={f.p}/></div>))}</div><input value={baziWish} onChange={e=>setBaziWish(e.target.value)} placeholder="你想问哪方面？" className="input-apple w-full text-center"/><div className="flex gap-3 justify-center">{["male","female"].map(g=>(<button key={g} onClick={()=>setGender(g)} style={{fontSize:13,padding:"6px 14px",border:gender===g?"none":"1px solid var(--card-border)",background:gender===g?"var(--near-black)":"transparent",color:gender===g?"#fff":"var(--near-black)",borderRadius:980,cursor:"pointer"}}>{g==="male"?"♂ 男":"♀ 女"}</button>))}</div>{info("关于八字排盘","根据出生年月日时排出四柱八字。日主代表命主本人，五行生克揭示性格特点和运程走向。")}</div>}
        <button onClick={handleSubmit} disabled={loading} className="btn-dark w-full mt-6" style={{padding:"14px",fontSize:17,fontWeight:500}}>{loading?"✨ 正在占卜中... (约 3 秒)":"✨ 开始占卜"}</button>
      </div>
      {result&&<div className="card-apple p-6 mt-6 anim-in" style={{background:"var(--card-bg-solid)",color:"var(--text)",backdropFilter:"none",WebkitBackdropFilter:"none"}}>
        {result.type==="chouqian"&&<div className="text-center space-y-3"><div className="text-5xl">🥢</div><h2 style={{fontSize:21,fontWeight:600,letterSpacing:"0.231px"}}>第 {result.number} 签 — <span style={{color:result.ji_xiong?.includes("上")?"#0071e3":result.ji_xiong?.includes("下")?"rgba(0,0,0,0.48)":"var(--near-black)"}}>{result.ji_xiong}</span></h2><p className="text-sm leading-relaxed whitespace-pre-line italic" style={{color:"var(--text)",fontSize:15,letterSpacing:"-0.2px"}}>{result.poem}</p><hr style={{border:"none",borderTop:"1px solid var(--card-border)",margin:"16px 0"}}/><p className="text-sm leading-relaxed text-left" style={{color:"var(--text-secondary)",fontSize:14,letterSpacing:"-0.224px"}}>{result.interpret}</p></div>}
        {result.type==="tarot"&&<div className="space-y-3"><h2 style={{fontSize:21,fontWeight:600,textAlign:"center",letterSpacing:"0.231px"}}>{result.spread}</h2>{result.cards?.map((c:any,i:number)=>(<div key={i} className="p-4 rounded-lg" style={{background:c.reversed?"rgba(200,60,60,0.15)":"rgba(60,120,220,0.15)"}}><div className="flex justify-between items-start"><div><span className="text-xs" style={{color:"var(--text-tertiary)"}}>{c.position}</span><div className="font-semibold" style={{fontSize:17,letterSpacing:"-0.374px"}}>{c.name}</div><div className="text-xs" style={{color:"var(--text-tertiary)"}}>{c.element} · {c.reversed?"逆位":"正位"}</div></div><div className="text-2xl">🃏</div></div><p className="text-sm mt-2 leading-relaxed" style={{color:"var(--text-secondary)",fontSize:14,letterSpacing:"-0.224px"}}>{c.meaning}</p></div>))}</div>}
        {result.type==="meihua"&&<div className="text-center space-y-3"><div className="text-4xl">🌸</div><p className="text-sm" style={{color:"var(--text-tertiary)",fontSize:14,letterSpacing:"-0.224px"}}>数字：{result.numbers?.join(" · ")}</p><div className="text-2xl" style={{fontSize:28,fontWeight:400,letterSpacing:"0.196px"}}>{result.upper_gua}</div><div className="text-2xl" style={{fontSize:28,fontWeight:400,letterSpacing:"0.196px"}}>{result.lower_gua}</div><p className="text-sm" style={{color:"var(--text-tertiary)",fontSize:14,letterSpacing:"-0.224px"}}>第 {result.gua_number} 卦 · 动爻：第 {result.changing_line} 爻</p><p className="text-sm" style={{color:"var(--text-secondary)"}}>体卦：{result.ti_gua}　用卦：{result.yong_gua}</p></div>}
        {result.type==="bazi"&&<div className="space-y-3 text-center"><BaziChart pillars={result.pillars||{}} dayMaster={result.day_master} dayMasterWuxing={result.day_master_wuxing} wuxingMap={result.wuxing_map||{}} /><div className="text-3xl">🎯</div><p className="text-sm" style={{color:"var(--text-tertiary)"}}>{result.birth}</p><div className="grid grid-cols-4 gap-2">{result.pillars&&Object.entries(result.pillars as Record<string,string>).map(([k,v])=>(<div key={k} className="p-3 rounded-lg text-center" style={{background:"var(--card-bg-solid)"}}><div className="text-xs" style={{color:"var(--text-tertiary)",fontSize:12,letterSpacing:"-0.12px"}}>{k==="year"?"年柱":k==="month"?"月柱":k==="day"?"日柱":"时柱"}</div><div className="text-lg font-bold mt-1" style={{fontSize:21,fontWeight:600,letterSpacing:"0.231px"}}>{v}</div></div>))}</div><p style={{fontSize:17,letterSpacing:"-0.374px"}}>日主：<strong>{result.day_master}</strong>（{result.day_master_wuxing}命）</p>{result.wuxing_map&&<div className="text-xs space-y-1" style={{color:"var(--text-tertiary)",fontSize:12,letterSpacing:"-0.12px"}}>{Object.entries(result.wuxing_map as Record<string,string>).map(([k,v])=><div key={k}>{k}：{v}</div>)}</div>}</div>}
        {!aiReading&&<button onClick={doAIRead} disabled={aiLoading} className="ai-btn w-full mt-4">{aiLoading?"🤔 AI正在解读...":"🤖 AI 解读一下"}</button>}
        {aiReading&&<AICarousel reading={aiReading} />}
      </div>}
      {(()=>{const citation:Record<string,string>={chouqian:"📚 出自《观音灵签》· 中国民间信仰",tarot:"📚 塔罗牌义参考 Rider-Waite 体系",meihua:"📚 出自《梅花易数》· 北宋邵雍著",bazi:"📚 八字理论参考《三命通会》《滴天髓》"};return <p className="text-center mt-6 mb-1" style={{fontSize:11,color:"var(--text-tertiary)",letterSpacing:"-0.1px",fontStyle:"italic"}}>{citation[tab]}</p>})()}<p className="text-center my-10" style={{fontSize:12,color:"var(--text-tertiary)",letterSpacing:"-0.12px"}}>仅供娱乐 · 参考即可 · 生活由你掌握</p>
    </div>
    {showHistory&&<div className="fixed inset-0 z-50 flex items-center justify-center" onClick={()=>setShowHistory(false)} style={{background:"rgba(0,0,0,0.75)"}}><div className="card-apple w-72 max-h-[80vh] overflow-y-auto p-4 mx-4" onClick={e=>e.stopPropagation()} style={{background:"var(--card-bg-solid)",color:"var(--text)",backdropFilter:"none",WebkitBackdropFilter:"none"}}><div className="flex justify-between items-center mb-4"><h3 style={{fontSize:18,fontWeight:600,letterSpacing:"0.2px"}}>📜 历史记录</h3><button onClick={()=>setShowHistory(false)} style={{fontSize:22,background:"none",border:"none",cursor:"pointer",color:"var(--text)",padding:"0 4px"}}>✕</button></div>{history.length===0&&<p className="text-sm text-center" style={{color:"var(--text-tertiary)"}}>暂无记录</p>}{history.map((h,i)=>(<div key={i} className="card-apple p-4 mb-3" onClick={()=>{setTab(h.type);setResults(p=>({...p,[h.type]:h.result}));setAiReadings(p=>({...p,[h.type]:h.aiReading||""}));setShowHistory(false);}} style={{cursor:"pointer"}}><div className="flex justify-between text-xs" style={{color:"var(--text-tertiary)",fontSize:12,letterSpacing:"-0.12px"}}><span>{TABS.find(t=>t.id===h.type)?.emoji} {TABS.find(t=>t.id===h.type)?.label}</span><span>{h.time}</span></div>{h.question&&<p className="text-xs mt-1" style={{color:"var(--text-secondary)"}}>问：{h.question}</p>}{h.result?.number&&<p className="text-sm mt-1" style={{fontSize:15}}>第{h.result.number}签 {h.result.ji_xiong}</p>}{h.result?.spread&&<p className="text-sm mt-1">{h.result.spread} ({h.result.cards?.length}张)</p>}{h.result?.gua_number&&<p className="text-sm mt-1">第{h.result.gua_number}卦</p>}{h.result?.pillars&&<p className="text-sm mt-1">{h.result.pillars.year} {h.result.pillars.month} {h.result.pillars.day} {h.result.pillars.hour}</p>}{h.aiReading&&<p className="text-xs mt-2 leading-relaxed" style={{color:"var(--text-secondary)"}}>{h.aiReading.slice(0,80)}…</p>}</div>))}{history.length>0&&<button onClick={clearHistory} className="btn-dark w-full mt-3" style={{padding:"10px",fontSize:14}}>🗑 清空记录</button>}</div></div>}
    {showSettings&&<div className="fixed inset-0 z-50 flex items-center justify-center" onClick={()=>setShowSettings(false)} style={{background:"rgba(0,0,0,0.75)"}}><div className="card-apple p-6" style={{width:360,background:"var(--card-bg-solid)",color:"var(--text)",backdropFilter:"none",WebkitBackdropFilter:"none"}} onClick={e=>e.stopPropagation()}><div className="flex justify-between items-center mb-4"><h3 style={{fontSize:21,fontWeight:600,letterSpacing:"0.231px"}}>⚙️ 设置</h3><button onClick={()=>setShowSettings(false)} style={{fontSize:20,background:"none",border:"none",cursor:"pointer",color:"var(--text)"}}>✕</button></div><div className="space-y-4" style={{fontSize:14,letterSpacing:"-0.224px"}}><div><p className="font-semibold mb-2" style={{fontSize:15}}>🤖 AI 引擎</p><input value={apiKey} onChange={e=>{setApiKey(e.target.value);localStorage.setItem("fortune_api_key",e.target.value)}} placeholder="API Key（如 sk-xxx）" type="password" className="input-apple w-full mb-2" style={{fontSize:14}}/><input value={apiBase} onChange={e=>{setApiBase(e.target.value);localStorage.setItem("fortune_api_base",e.target.value)}} placeholder="Base URL" className="input-apple w-full mb-2" style={{fontSize:14}}/><input value={apiModel} onChange={e=>{setApiModel(e.target.value);localStorage.setItem("fortune_api_model",e.target.value)}} placeholder="Model" className="input-apple w-full" style={{fontSize:14}}/><p style={{fontSize:12,color:apiKey?"#34c759":"var(--text-tertiary)",marginTop:4}}>{apiKey?"✅ 已配置自定义 API":"留空使用系统默认"}</p><p style={{fontSize:12,color:"var(--text-tertiary)",marginTop:6,lineHeight:1.6}}>⚠️ API Key 即时存入本地浏览器，不会上传到服务器。他人使用同一设备可看到你的 Key，请勿在公共电脑输入。自定义 API 产生的费用由你自己的账号承担。</p></div><div><p className="font-semibold mb-1" style={{fontSize:15}}>📊 支持流派</p><p style={{color:"var(--text-secondary)"}}>观音灵签 · 塔罗占卜 · 梅花易数 · 八字排盘</p></div></div></div></div>}
  </>);
}