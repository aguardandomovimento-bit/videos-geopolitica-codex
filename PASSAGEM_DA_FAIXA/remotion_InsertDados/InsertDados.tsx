import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig, Easing} from 'remotion';

// (22/11) INSERT DE DADOS para o modelo JANELA (cartao 980x1380): contador de valor / prazo / data, ligado a fala.
export type InsertDadosProps = {
  modo: 'contador';
  rotulo: string;      // ex.: DOLAR, DIVIDA PUBLICA
  prefixo: string;     // ex.: R$
  de: number;
  para: number;
  casas: number;       // casas decimais
  sufixo: string;      // ex.: TRILHOES, HORAS
  legenda: string;     // linha pequena embaixo
  c1: string; c2: string; ac: string;
  duracaoS: number;
};

const fmt = (v: number, casas: number) => v.toFixed(casas).replace('.', ',');

export const InsertDados: React.FC<InsertDadosProps> = (p) => {
  const f = useCurrentFrame();
  const {fps, width, height} = useVideoConfig();
  const t = f / fps;
  const cont = interpolate(t, [0.25, 1.7], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  const valor = p.de + (p.para - p.de) * cont;
  const entra = interpolate(t, [0, 0.35], [0, 1], {extrapolateRight: 'clamp', easing: Easing.out(Easing.back(1.6))});
  const pulso = 1 + 0.03 * Math.sin(t * 9);
  const sobe = p.para >= p.de;
  const barra = interpolate(t, [0.25, 1.7], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const aneis = [0, 1, 2, 3].map((k) => {
    const r = 140 + k * 150 + 30 * Math.sin(t * 5 + k);
    return <div key={k} style={{position: 'absolute', left: width / 2 - r, top: height / 2 - r, width: r * 2, height: r * 2, borderRadius: r, border: `6px solid ${p.ac}`, opacity: 0.55 - k * 0.1}} />;
  });
  const fontNum = String(fmt(p.para, p.casas)).length > 6 ? 210 : 270;
  return (
    <AbsoluteFill style={{background: `linear-gradient(180deg, ${p.c1}, ${p.c2})`, fontFamily: 'Arial Black, Arial, sans-serif', overflow: 'hidden'}}>
      {aneis}
      <div style={{position: 'absolute', top: 150, width, textAlign: 'center', transform: `translateY(${(1 - entra) * -120}px)`, opacity: entra}}>
        <span style={{background: p.ac, color: '#111', padding: '14px 44px', borderRadius: 40, fontSize: 58, fontWeight: 900, letterSpacing: 4}}>{p.rotulo}</span>
      </div>
      <div style={{position: 'absolute', top: 430, width, textAlign: 'center', transform: `scale(${pulso * (0.7 + 0.3 * entra)})`, opacity: entra}}>
        <div style={{color: '#fff', fontSize: 96, fontWeight: 900, textShadow: '0 8px 0 rgba(0,0,0,.45)'}}>{p.prefixo}</div>
        <div style={{color: '#fff', fontSize: fontNum, fontWeight: 900, lineHeight: 1.02, textShadow: '0 10px 0 rgba(0,0,0,.5)'}}>{fmt(valor, p.casas)}</div>
        <div style={{color: p.ac, fontSize: 92, fontWeight: 900, textShadow: '0 6px 0 rgba(0,0,0,.45)'}}>{p.sufixo}</div>
      </div>
      <div style={{position: 'absolute', top: 1010, left: 120, width: width - 240, height: 34, borderRadius: 17, background: 'rgba(0,0,0,.45)'}}>
        <div style={{width: `${barra * 100}%`, height: '100%', borderRadius: 17, background: p.ac}} />
      </div>
      <div style={{position: 'absolute', top: 1090, width, textAlign: 'center', color: '#fff', fontSize: 52, fontWeight: 900, opacity: interpolate(t, [0.8, 1.2], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}}>
        <span style={{color: p.ac, fontSize: 70}}>{sobe ? '▲' : '▼'}</span> {p.legenda}
      </div>
    </AbsoluteFill>
  );
};
