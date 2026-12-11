import shutil
p = r'C:\Users\namor\videos-geopolitica\animacoes\src\MapaViagem.tsx'
shutil.copy(p, p + '.bak_zefiro')
s = open(p, encoding='utf-8').read()


def rep(a, b):
    global s
    assert a in s, a[:70]
    s = s.replace(a, b, 1)


rep("estilo?: string;", "estilo?: string; v?: number;")
rep("const V0 = {lon: 10, lat: 25, z: 1.0};", """const V0 = {lon: 10, lat: 25, z: 1.0};
// (ZEFIRO 11/11) VARIANTES: v = inteiro; decodifica paleta(12) x marcador(8) x camera(6) x fundo-fx(6) x rotulo(5) = 17280 visuais. v indefinido = visual original.
const PAL = [
  {bg: 'radial-gradient(circle at 50% 40%, #12294f 0%, #060d1e 70%, #02050d 100%)', terra: '#2c5f9e', borda: '#9fd0ff', grat: 'rgba(159,208,255,0.12)', hl: '255,60,48', hlb: '#ffd400', ac: '#ffd400', tx: '#ffd400'},
  {bg: 'radial-gradient(circle at 50% 40%, #0b2a17 0%, #04120a 75%)', terra: '#1f4d34', borda: '#7dffb0', grat: 'rgba(125,255,176,0.12)', hl: '255,140,0', hlb: '#ffe066', ac: '#7dffb0', tx: '#7dffb0'},
  {bg: 'radial-gradient(circle at 50% 40%, #3a0b25 0%, #12030b 75%)', terra: '#5a1a3a', borda: '#ff9ecb', grat: 'rgba(255,158,203,0.14)', hl: '255,215,0', hlb: '#ffffff', ac: '#ff4fa0', tx: '#ffd700'},
  {bg: 'radial-gradient(circle at 50% 40%, #f3e7c9 0%, #cdb78a 80%)', terra: '#b99a66', borda: '#5b3d17', grat: 'rgba(90,60,20,0.2)', hl: '170,20,20', hlb: '#4a0000', ac: '#8b0000', tx: '#ffffff'},
  {bg: 'radial-gradient(circle at 50% 40%, #1a0640 0%, #07011a 75%)', terra: '#2a1060', borda: '#b388ff', grat: 'rgba(179,136,255,0.15)', hl: '0,255,213', hlb: '#00ffd5', ac: '#ff2fd0', tx: '#00ffd5'},
  {bg: 'radial-gradient(circle at 50% 40%, #07334f 0%, #021320 75%)', terra: '#0f4c6b', borda: '#bff3ff', grat: 'rgba(191,243,255,0.15)', hl: '255,255,255', hlb: '#00e5ff', ac: '#00e5ff', tx: '#ffffff'},
  {bg: 'radial-gradient(circle at 50% 40%, #4a2208 0%, #1c0c02 75%)', terra: '#8a4b1f', borda: '#ffd29a', grat: 'rgba(255,210,154,0.15)', hl: '255,40,40', hlb: '#ffffff', ac: '#ffb300', tx: '#ffb300'},
  {bg: 'radial-gradient(circle at 50% 40%, #2b0505 0%, #0d0101 75%)', terra: '#4a1010', borda: '#ff6b6b', grat: 'rgba(255,107,107,0.14)', hl: '255,230,0', hlb: '#ffffff', ac: '#ff3b30', tx: '#ffe600'},
  {bg: 'radial-gradient(circle at 50% 40%, #003a3a 0%, #001010 75%)', terra: '#0b5d5d', borda: '#5ffbf1', grat: 'rgba(95,251,241,0.14)', hl: '255,99,71', hlb: '#fff200', ac: '#5ffbf1', tx: '#fff200'},
  {bg: 'radial-gradient(circle at 50% 40%, #1e3fa8 0%, #0a1a5e 80%)', terra: '#3a63d8', borda: '#ffffff', grat: 'rgba(255,255,255,0.2)', hl: '255,200,0', hlb: '#ffffff', ac: '#ffffff', tx: '#ffe066'},
  {bg: 'linear-gradient(#2b0a3d,#d9480f)', terra: '#7a2e5c', borda: '#ffd8a8', grat: 'rgba(255,216,168,0.18)', hl: '255,255,255', hlb: '#ffe066', ac: '#ffe066', tx: '#ffffff'},
  {bg: 'linear-gradient(#0d3b66,#1b998b)', terra: '#145c7a', borda: '#f4f1de', grat: 'rgba(244,241,222,0.18)', hl: '238,108,77', hlb: '#f4d35e', ac: '#f4d35e', tx: '#f4d35e'},
];
export const N_VARIANTES = 12 * 8 * 6 * 6 * 5;""")
rep("const est = ativo?.estilo || 'ondas'; const ez = Easing.out(Easing.cubic);", """const est = ativo?.estilo || 'ondas'; const ez = Easing.out(Easing.cubic);
  const vv = ativo?.v; const hasV = typeof vv === 'number'; const V = hasV ? (vv as number) : 0;
  const pal = PAL[hasV ? V % 12 : 0]; const mk = hasV ? Math.floor(V / 12) % 8 : 0; const cam = hasV ? Math.floor(V / 96) % 6 : 0; const fx = hasV ? Math.floor(V / 576) % 6 : 0; const lb = hasV ? Math.floor(V / 3456) % 5 : 0;""")
rep("const tilt = ativo ? (est === 'rota' ? 32 : est === 'conexao' ? 22 : est === 'linhas' ? 14 : 0) * Math.min(1, idade / 0.6) : 0;",
    "const tilt = ativo ? ((est === 'rota' ? 32 : est === 'conexao' ? 22 : est === 'linhas' ? 14 : 0) + [0, 18, 0, 40, 8, -14][cam]) * Math.min(1, idade / 0.6) : 0;")
rep("const rot = (est === 'linhas' ? -5 : est === 'bandeira' ? 4 : 0) * Math.sin(Math.min(1, idade) * 1.6) + 2.5 * Math.sin(t * 0.8);",
    "const rot = (est === 'linhas' ? -5 : est === 'bandeira' ? 4 : 0) * Math.sin(Math.min(1, idade) * 1.6) + 2.5 * Math.sin(t * 0.8) + [0, -6, 8, 0, -10, 5][cam] * Math.min(1, idade / 0.6) + (cam === 2 ? 4 * Math.sin(t * 2) : 0);")
rep("stroke={est === 'ondas' ? '#ffd400' : '#fff'}", "stroke={est === 'ondas' ? pal.ac : '#fff'}")
rep("fill={hl ? `rgba(255,60,48,${(neon ? Math.max(0, idade - 1.0) : 1) * (0.4 + 0.45 * pulso * Math.min(1, idade / 0.5))})` : '#2c5f9e'} stroke={hl ? (neon ? '#00ffd5' : '#ffd400') : '#9fd0ff'}",
    "fill={hl ? `rgba(${pal.hl},${(neon ? Math.max(0, idade - 1.0) : 1) * (0.4 + 0.45 * pulso * Math.min(1, idade / 0.5))})` : pal.terra} stroke={hl ? (neon ? '#00ffd5' : pal.hlb) : pal.borda}")
rep('stroke="rgba(159,208,255,0.12)" strokeWidth={1.5} />', "stroke={pal.grat} strokeWidth={1.5} />")
rep("background: globo ? '#02040c' : 'radial-gradient(circle at 50% 40%, #12294f 0%, #060d1e 70%, #02050d 100%)'", "background: globo ? '#02040c' : pal.bg")
rep('        {pin && <circle cx={pin[0]} cy={pin[1]} r={(12 + 10 * pulso) * Math.min(1, idade / 0.5)} fill="#ffd400" stroke="#000" strokeWidth={3} />}', """        {pin && mk === 0 && <circle cx={pin[0]} cy={pin[1]} r={(12 + 10 * pulso) * Math.min(1, idade / 0.5)} fill={pal.ac} stroke="#000" strokeWidth={3} />}
        {pin && mk === 1 && <g opacity={Math.min(1, idade / 0.3)}>{[34, 64].map((r, k) => <circle key={k} cx={pin[0]} cy={pin[1]} r={r * (0.9 + 0.1 * pulso)} fill="none" stroke={pal.ac} strokeWidth={6} />)}<line x1={pin[0] - 90} y1={pin[1]} x2={pin[0] + 90} y2={pin[1]} stroke={pal.ac} strokeWidth={4} /><line x1={pin[0]} y1={pin[1] - 90} x2={pin[0]} y2={pin[1] + 90} stroke={pal.ac} strokeWidth={4} /><circle cx={pin[0]} cy={pin[1]} r={8} fill="#fff" /></g>}
        {pin && mk === 2 && <g opacity={Math.min(1, idade / 0.3)}><circle cx={pin[0]} cy={pin[1]} r={150} fill="none" stroke={pal.ac} strokeWidth={3} opacity={0.6} /><path d={`M ${pin[0]} ${pin[1]} L ${pin[0] + 150 * Math.cos(t * 5)} ${pin[1] + 150 * Math.sin(t * 5)} A 150 150 0 0 0 ${pin[0] + 150 * Math.cos(t * 5 - 0.9)} ${pin[1] + 150 * Math.sin(t * 5 - 0.9)} Z`} fill={pal.ac} opacity={0.45} /><circle cx={pin[0]} cy={pin[1]} r={10} fill="#fff" stroke="#000" strokeWidth={3} /></g>}
        {pin && mk === 3 && <rect x={pin[0] - 24 * (0.8 + 0.4 * pulso)} y={pin[1] - 24 * (0.8 + 0.4 * pulso)} width={48 * (0.8 + 0.4 * pulso)} height={48 * (0.8 + 0.4 * pulso)} fill={pal.ac} stroke="#000" strokeWidth={4} transform={`rotate(${45 + t * 60} ${pin[0]} ${pin[1]})`} opacity={Math.min(1, idade / 0.3)} />}
        {pin && mk === 4 && <g opacity={Math.min(1, idade / 0.3)} transform={`translate(0 ${-14 * Math.abs(Math.sin(t * 5))})`}><path d={`M ${pin[0]} ${pin[1]} l -34 -70 l 68 0 z`} fill={pal.ac} stroke="#000" strokeWidth={5} strokeLinejoin="round" /><circle cx={pin[0]} cy={pin[1] + 8} r={9} fill="#fff" stroke="#000" strokeWidth={3} /></g>}
        {pin && mk === 5 && <polygon points={Array.from({length: 6}, (_, k) => `${pin[0] + (46 + 14 * pulso) * Math.cos(k * Math.PI / 3 + t)},${pin[1] + (46 + 14 * pulso) * Math.sin(k * Math.PI / 3 + t)}`).join(' ')} fill="none" stroke={pal.ac} strokeWidth={9} opacity={Math.min(1, idade / 0.3)} />}
        {pin && mk === 6 && <g opacity={Math.min(1, idade / 0.3)}><circle cx={pin[0]} cy={pin[1]} r={70} fill="none" stroke={pal.ac} strokeWidth={7} strokeDasharray="22 16" transform={`rotate(${t * 120} ${pin[0]} ${pin[1]})`} /><circle cx={pin[0]} cy={pin[1]} r={42} fill="none" stroke="#fff" strokeWidth={4} strokeDasharray="10 12" transform={`rotate(${-t * 160} ${pin[0]} ${pin[1]})`} /><circle cx={pin[0]} cy={pin[1]} r={12} fill={pal.ac} stroke="#000" strokeWidth={3} /></g>}
        {pin && mk === 7 && <g opacity={Math.min(1, idade / 0.3)} transform={`rotate(${t * 40} ${pin[0]} ${pin[1]})`}>{Array.from({length: 12}, (_, k) => <line key={k} x1={pin[0] + 36 * Math.cos(k * Math.PI / 6)} y1={pin[1] + 36 * Math.sin(k * Math.PI / 6)} x2={pin[0] + (k % 2 ? 70 : 100) * Math.cos(k * Math.PI / 6)} y2={pin[1] + (k % 2 ? 70 : 100) * Math.sin(k * Math.PI / 6)} stroke={pal.ac} strokeWidth={7} strokeLinecap="round" />)}<circle cx={pin[0]} cy={pin[1]} r={16} fill="#fff" stroke="#000" strokeWidth={3} /></g>}""")
rep("      </svg>\n      {sceneEl}", """      </svg>
      {hasV && fx === 1 ? <AbsoluteFill style={{backgroundImage: `radial-gradient(${pal.borda} 2px, transparent 2px)`, backgroundSize: '54px 54px', opacity: 0.22}} /> : null}
      {hasV && fx === 2 ? <AbsoluteFill style={{backgroundImage: 'repeating-linear-gradient(0deg, rgba(0,0,0,0.28) 0 3px, transparent 3px 7px)', opacity: 0.8}} /> : null}
      {hasV && fx === 3 ? <AbsoluteFill style={{backgroundImage: `linear-gradient(${pal.grat} 2px, transparent 2px), linear-gradient(90deg, ${pal.grat} 2px, transparent 2px)`, backgroundSize: '90px 90px', opacity: 0.9, transform: `translateY(${(t * 40) % 90}px)`}} /> : null}
      {hasV && fx === 4 ? <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 45%, transparent 45%, rgba(0,0,0,0.75) 100%)'}}><div style={{position: 'absolute', top: 0, width: '100%', height: 150, background: '#000'}} /><div style={{position: 'absolute', bottom: 0, width: '100%', height: 150, background: '#000'}} /></AbsoluteFill> : null}
      {hasV && fx === 5 ? <svg width={1080} height={1920} style={{position: 'absolute', inset: 0}}>{Array.from({length: 26}, (_, k) => <circle key={k} cx={(k * 211 + t * (20 + (k % 5) * 9)) % 1080} cy={(k * 389 - t * (30 + (k % 4) * 14) + 1920 * 4) % 1920} r={2 + (k % 4)} fill={pal.borda} opacity={0.35 + 0.3 * Math.sin(t * 3 + k)} />)}</svg> : null}
      {sceneEl}""")
rep('stroke="#00ffd5" strokeWidth={9} strokeLinejoin="round" style={{filter: \'drop-shadow(0 0 18px #00ffd5)\'}}',
    "stroke={hasV ? pal.hlb : '#00ffd5'} strokeWidth={9} strokeLinejoin=\"round\" style={{filter: `drop-shadow(0 0 18px ${hasV ? pal.hlb : '#00ffd5'})`}}")
rep("fill={`rgba(255,59,48,${Math.max(0, idade - 0.8) * 0.55})`}", "fill={`rgba(${hasV ? pal.hl : '255,59,48'},${Math.max(0, idade - 0.8) * 0.55})`}")
rep("rotateY(${-28 + 56 * Math.min(1, idade / 2.8)}deg) rotateX(12deg)", "rotateY(${(cam % 2 ? 1 : -1) * (-28 + 56 * Math.min(1, idade / 2.8))}deg) rotateX(${[12, 24, 0, -12, 18, 6][cam]}deg)")
rep("background: 'radial-gradient(circle at 50% 45%, #1b1030 0%, #07030f 75%)', opacity: sai}", "background: hasV ? pal.bg : 'radial-gradient(circle at 50% 45%, #1b1030 0%, #07030f 75%)', opacity: sai}")
rep("const N = 24; const W = 1080 / N;", "const N = hasV ? [12, 24, 36, 48, 18][lb] : 24; const W = 1080 / N;")
rep("background: k % 2 ? '#ff3b30' : '#ffd400', opacity: 0.9, transform: `rotate(-12deg)",
    "background: k % 2 ? (hasV ? pal.ac : '#ff3b30') : (hasV ? pal.hlb : '#ffd400'), opacity: 0.9, transform: `rotate(${hasV ? [-12, 8, -20, 15, -6, 22][cam] : -12}deg)")
rep("<div style={{position: 'absolute', top: 170, width: '100%', display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: lab, transform: `scale(${0.6 + 0.4 * lab})`}}>",
    "<div style={{position: 'absolute', top: lb === 2 && pin ? Math.min(1500, pin[1] + 120) : lb === 3 ? 230 : 170, width: '100%', display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: lab, transform: `scale(${0.6 + 0.4 * lab}) ${lb === 3 ? 'rotate(-8deg)' : ''}`, ...(lb === 1 ? {background: pal.ac, padding: '14px 0', top: 150, boxShadow: '0 10px 30px #000a'} : {})}}>")
rep("<div style={{marginTop: 18, color: '#ffd400', fontSize: 74, WebkitTextStroke: '6px #000', paintOrder: 'stroke fill', textAlign: 'center', padding: '0 30px'}}>{ativo.rotulo}</div>",
    "<div style={{marginTop: 18, color: lb === 1 ? '#000' : pal.tx, fontSize: lb === 3 ? 96 : 74, WebkitTextStroke: lb === 1 || lb === 4 ? '0px' : '6px #000', paintOrder: 'stroke fill', textAlign: 'center', padding: lb === 2 ? '8px 26px' : '0 30px', ...(lb === 2 ? {background: '#000c', border: `5px solid ${pal.ac}`, width: 'auto'} : {}), ...(lb === 3 ? {border: `8px solid ${pal.tx}`, padding: '6px 28px', background: '#000a'} : {}), ...(lb === 4 ? {textShadow: `0 0 12px ${pal.tx}, 0 0 28px ${pal.tx}`, letterSpacing: 6} : {})}}>{ativo.rotulo}</div>")
open(p, 'w', encoding='utf-8').write(s)
print('ok')
