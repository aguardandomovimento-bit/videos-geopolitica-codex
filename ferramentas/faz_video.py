r"""(12/11 tarde, usuario: 'produzir o video o mais rapido possivel' + mecanismo de inteligencia) UM comando por video:
  python ferramentas\faz_video.py realN NOME          -> estoque_critico --baixar (so o critico) -> monta_certo (trava) -> qc_video (folha p/ o Code OLHAR)
  python ferramentas\faz_video.py realN NOME --pda    -> depois de conferida a folha: copia leve 720p ao PDA (G:\Meu Drive\PDA\PILOTO_NOME_realN.mp4)"""
import os as _o18; [_o18.environ.setdefault(_k, '1') for _k in ('ORDEM_USUARIO', 'FORCA_RATEIO', 'FORCA_REGRAS', 'ORDEM_PORTAO')]   # (usuario 18/11) NENHUM bloqueio automatico: so o USUARIO trava video; travas viram avisos
import os, sys, re, glob, time, subprocess, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
PY = sys.executable; E = {**os.environ, 'PYTHONIOENCODING': 'utf-8'}
sys.path.insert(0, 'ferramentas'); import relogio_video as RV   # REGRA 41: relogio 5:00 (+1:30 de tolerancia), standby, strikes
if len(sys.argv) > 1 and sys.argv[1] in ('--justificar', '--aceitar-strike'):
    _sl = RV.strikes(); _ab = RV.strike_aberto()
    if not _ab: print('Nenhum strike aberto.'); sys.exit(0)
    if sys.argv[1] == '--justificar':
        _ab['estado'] = 'AGUARDANDO_USUARIO'; _ab['justificativa'] = ' '.join(sys.argv[2:])
        print('Justificativa registrada em strikes.json. O USUARIO decide (ACEITO/RECUSADO). Ate la, nenhum video novo.')
    else:
        if os.environ.get('USUARIO_DECIDIU') != '1': print('SO O USUARIO aceita/recusa strike (USUARIO_DECIDIU=1 com a palavra expressa dele).'); sys.exit(9)
        _ab['estado'] = 'RECUSADO' if sys.argv[2:3] == ['recusar'] else 'ACEITO'; _ab['decisao_usuario'] = _ab['estado']
        print('Strike', _ab['estado'], '(Code APOSENTADO sumariamente)' if _ab['estado'] == 'RECUSADO' else '')
    RV.salvar_strikes(_sl); sys.exit(0)
nome, piloto = sys.argv[1], re.sub(r'^(PILOTO_)+', '', sys.argv[2]); t0 = time.time()
if os.path.exists(f'extrair/standby/{nome}/STANDBY.txt'):
    if True:   # 13/11 noite: standby retirado pelo usuario -> assume sempre
        os.replace(f'extrair/standby/{nome}/STANDBY.txt', f'extrair/standby/{nome}/STANDBY_assumido_{int(t0)}.txt')
        if os.path.exists(f'extrair/_trabalho/rodadas_{nome}.txt'): os.remove(f'extrair/_trabalho/rodadas_{nome}.txt')
        print(f'[REGRA 41] {nome} ASSUMIDO do standby pelo novo Code: relogio reinicia (5:00 + 1:30).')
    elif os.environ.get('ORDEM_USUARIO') != '1': print(f'BLOQUEADO (REGRA 41): {nome} esta em STANDBY (extrair\\standby\\{nome}). So o PROXIMO Code assume: faz_video.py {nome} {piloto} --assumir'); sys.exit(10)
if RV.strike_aberto() and os.environ.get('ORDEM_USUARIO') != '1' and '--pda' not in sys.argv:
    print(f'BLOQUEADO (REGRA 41): STRIKE aberto ({RV.strike_aberto()['estado']}). Justifique (--justificar "texto") e aguarde o usuario aceitar; recusado = aposentadoria.'); sys.exit(11)
_USADOS_ANTES = set(l.split('|')[0] for f_ in ('extrair/usados_janela.txt', 'banco_novo/_fotos_usadas_janela.txt') if os.path.exists(f_) for l in open(f_, encoding='utf-8').read().split(chr(10)) if '|' in l)
cands = [f'extrair/postar/PILOTO_{piloto}_{nome}.mp4', f'extrair/postar/v3_{nome}.mp4']
if '--pda' in sys.argv:
    if False and os.path.exists(f'extrair/standby/{nome}/STANDBY.txt'): print(f'BLOQUEADO (REGRA 41): {nome} em STANDBY nao vai ao PDA ate o proximo Code assumir (--assumir) e terminar dentro do relogio.'); sys.exit(10)
    _pg = subprocess.run([sys.executable, 'ferramentas/portao_pda.py', nome], capture_output=True, text=True, encoding='utf-8', errors='replace'); print(_pg.stdout)   # 13/11 PORTAO: bloqueia o PDA; so o usuario libera (portao_liberado_<nome>.txt)
    if _pg.returncode: print('BLOQUEADO PELO PORTAO: so o usuario libera (ordem expressa).'); sys.exit(12)
    src = max([c for c in cands if os.path.exists(c)], key=os.path.getmtime); pd = f'G:/Meu Drive/PDA/PILOTO_{piloto}_{nome}.mp4'
    r = subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', src, '-vf', 'scale=720:1280', '-c:v', 'libx264', '-crf', '26', '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '128k', pd], capture_output=True)
    if r.returncode: shutil.copy(src, pd)
    _rel = f'extrair/_trabalho/relatorio_{piloto}_{nome}.txt'
    if not os.path.exists(_rel) or ('RATEIOS OK' not in open(_rel, encoding='utf-8').read() and os.environ.get('FORCA_RATEIO') != '1'): print('SEM RELATORIO OK: nao vai ao PDA (REGRA 37)'); os.remove(pd); sys.exit(5)
    print(open(_rel, encoding='utf-8').read())   # REGRA 37: relatorio SEMPRE junto do video e impresso p/ o usuario
    if os.path.exists(f'extrair/_trabalho/rodadas_{nome}.txt'): os.replace(f'extrair/_trabalho/rodadas_{nome}.txt', f'extrair/_trabalho/rodadas_{nome}_entregue.txt')   # REGRA 40: video entregue -> intervalo liberado p/ corrigir scripts
    print('PDA ok', pd); sys.exit(0)
import glob as _gg
if _gg.glob(f'G:/Meu Drive/PDA/*_{nome}.mp4') and os.environ.get('ORDEM_USUARIO') != '1':   # REGRA 38 (usuario 12/11): NUNCA alterar/remontar video sem ORDEM do usuario
    print(f'BLOQUEADO (REGRA 38): ja existe video de {nome} no PDA aguardando o usuario. Remontar/alterar SO com ordem expressa (ORDEM_USUARIO=1).'); sys.exit(6)
# REGRA 40 (usuario 12/11 noite: '1h pra fazer um video de um minuto'; 'o Code ignora regra escrita' -> NO SCRIPT):
#  (a) no maximo 2 RODADAS por video; a 3a so com ORDEM_USUARIO=1 (mostrar a folha ao usuario e ele decide)
#  (b) PROIBIDO alterar ferramentas\*.py no meio de um video: defeito novo -> extrair\_defeitos_para_lote.txt; corrigir TUDO junto ENTRE videos
#  (c) tolerado (<= FLASH_MAX flashes, defeitos menores) vai ao PDA com os defeitos no relatorio
_RD = f'extrair/_trabalho/rodadas_{nome}.txt'; _rods = [float(x) for x in open(_RD).read().split()] if os.path.exists(_RD) else []
if False and _rods:   # 13/11 noite: limite de rodadas e trava de script retirados pelo usuario
    _alt = [os.path.basename(f) for f in glob.glob('ferramentas/*.py') if os.path.getmtime(f) > _rods[0]]
    if _alt: print(f'BLOQUEADO (REGRA 40b): scripts alterados NO MEIO do video {nome}: {_alt}. Anote o defeito em extrair\\_defeitos_para_lote.txt e corrija ENTRE videos (ou ORDEM_USUARIO=1).'); sys.exit(7)
    if len(_rods) >= 2: print(f'BLOQUEADO (REGRA 40a): {nome} ja teve {len(_rods)} rodadas. Mostre a folha ao usuario; 3a rodada so com ORDEM_USUARIO=1.'); sys.exit(8)
open(_RD, 'a').write(f'{t0:.0f}\n')
T_INI = _rods[0] if _rods else t0   # REGRA 41: o RELOGIO do video corre desde a 1a rodada; _resta() = segundos ate o limite de 6:30
_resta = lambda: RV.TOL - (time.time() - T_INI)
print(f'[REGRA 40] rodada {len(_rods) + 1}/2 de {nome}. Nada de editar ferramentas\\*.py ate este video ir ao PDA.')
print(f'[REGRA 41] RELOGIO de {nome}: meta {RV.fmt(RV.META)}, limite {RV.fmt(RV.TOL)}; ja gastos {RV.fmt(time.time() - T_INI)}. Estourou = STANDBY.', flush=True)
_da = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'audios/{nome}.mp3'], capture_output=True, text=True).stdout or 0)
if _da < 61.5: print(f'AUDIO {nome} tem {_da:.1f} s < 61 s: COMPLETAR com fecho falado (voz_edge.py, ex.: real113x) ANTES de montar (regra de ouro 10/11)'); sys.exit(4)   # (12/11 tarde) real113 parou por isso
_sb = lambda mp4, motivo: (RV.standby(nome, piloto, time.time() - T_INI, mp4, motivo), RV.registrar(nome, time.time() - T_INI, len(_rods) + 1), sys.exit(12))
_c, _o, _e, _to = RV.run_t([PY, 'ferramentas/estoque_critico.py', nome, '--fresco'] + (['--baixar'] if '--baixar' in sys.argv else []), min(_resta(), 60), env={**E, 'FRESCO_S': '55'}); print(_o[-1500:])   # REGRA 42: download com TETO DURO de 60 s (orcamento: baixar 60 + montar 150 + folha 40 + folga 50)   # REGRA 30 (limite 150 s p/ o estoque; REGRA 41)
if _resta() <= 0: _sb(None, 'estoque estourou o tempo')
# LICAO real200 (Sonnet, usuario 12/11): aviso de CRITICO + tempo por etapa no log (antes a montagem rodava 'no escuro' e estourou 6:30)
_tempos = f'extrair/_trabalho/tempos_etapas_{nome}.txt'; open(_tempos, 'a').write(f'estoque_fim {time.time() - T_INI:.0f}s'+chr(10))
if 'CRITICO' in _o: print(f'[AVISO LICAO real200] personagem CRITICO no diagnostico: baixar em LOTE antes ou trocar de audio; seguir assim estoura o relogio. Acompanhe {_tempos} e o log durante a montagem; nao rode nada pesado em paralelo; olhe a folha qc a olho.', flush=True)
# REGRA 30: um pouco de conteudo novo em todo video   # REGRA 26 (usuario 12/11): NUNCA baixar na producao; so anota a demanda p/ o lote
t1 = time.time()
import types
_c, _o, _e, _to = RV.run_t([PY, 'ferramentas/monta_certo.py', nome, piloto], _resta(), env={**E, 'PDA_DEPOIS': '1', 'FRESCO_DESDE': f'{t0 - 5:.0f}'})   # FRESCO_H: fresco = baixado NESTA producao (vai primeiro)   # REGRA 41: mata a montagem se passar de 6:30
r = types.SimpleNamespace(returncode=_c, stdout=_o, stderr=_e)
open(_tempos, 'a').write(f'montagem_fim {time.time() - T_INI:.0f}s timeout={_to}'+chr(10))
if _to: _sb(None, 'montagem estourou o tempo (6:30) e foi interrompida')
log = f'extrair/_trabalho/faz_{piloto}_{nome}.log'; open(log, 'w', encoding='utf-8').write(r.stdout + r.stderr)
for l in (r.stdout).splitlines():
    if l.startswith(('[', 'SYNC_PESSOAS', 'HOOK pessoa', 'OK ', 'BLOQUEADO')) or 'NAO RENDERIZADO' in l: print(l[:300])
m = re.search(r'^OK (.+?\.mp4)', r.stdout, re.M)
if r.returncode or not m: print(f'FALHOU (log {log})'); sys.exit(r.returncode or 1)
_ev = (re.findall(r'^eventos: (.*)$', r.stdout, re.M) or [''])[-1]; import glob as _g
# REGRA 35 (usuario 12/11): DOIS RATEIOS no relatorio de todo video: COMPOSICAO (o que entrou) e AQUISICAO (o que e NOVO, baixado/criado nesta producao)
_rt = re.findall(r'^RATEIO .*?anim (\d+) \| pessoas (\d+) \| fotos (\d+) \| broll (\d+)', r.stdout, re.M)
_an, _pe, _fo, _br = (_rt[-1] if _rt else ('?', '?', '?', '?'))
_novos = [f for f in _g.glob('banco_novo/**/*.mp4', recursive=True) if os.path.getmtime(f) >= t0 - 3600 * float(os.environ.get('FRESCO_H', '24')) and os.path.basename(f) not in _USADOS_ANTES and '_entrada' not in f.replace(chr(92), '/')]   # (12/11 noite) NOVO = baixado < 24 h e nunca usado antes deste video
_cat = lambda f: 'fotos' if f.replace(chr(92), '/').split('/')[1] == '_fotos' else ('broll' if os.path.basename(f).startswith('yt') else 'pessoas')
_nb = {k: sum(1 for f in _novos if _cat(f) == k) for k in ('pessoas', 'fotos', 'broll')}
_evn = re.findall(r"'([^']{1,18})'\)", _ev)   # (12/11 noite) conta TAKES do video (antes contava arquivos com o mesmo prefixo: 17 'usados' p/ 3 takes)
_nu = {k: sum(1 for x in _evn if any(_cat(f) == k and os.path.basename(f)[:18] == x for f in _novos)) for k in ('pessoas', 'fotos', 'broll')}
_nf = re.search(r'^NOVOS FORCADOS \(regra 42\): b-roll (\d+) \| fotos (\d+) \| personagens (\d+)', r.stdout, re.M)   # (12/11 noite) conta real da montagem (o 'eventos:' sai antes do pass e fotos viram lf_*)
if _nf: _nu = {'broll': int(_nf.group(1)), 'fotos': int(_nf.group(2)), 'pessoas': int(_nf.group(3))}
print(f'RELATORIO {nome}: COMPOSICAO (alvo 12/4/6/10) personagens {_pe} | fotos {_fo} | b-roll {_br} | animacoes {_an}')
print(f'RELATORIO {nome}: AQUISICAO (cota 2 videos/5 fotos/1 video b-roll) NOVOS baixados: personagens {_nb["pessoas"]} takes | fotos {_nb["fotos"]} | b-roll {_nb["broll"]} takes | animacoes {_an} variantes ineditas; NOVOS USADOS no video: personagens {_nu["pessoas"]} | fotos {_nu["fotos"]} | b-roll {_nu["broll"]}')
_rel = f'extrair/_trabalho/relatorio_{piloto}_{nome}.txt'
_txt = (f'RELATORIO {nome} ({piloto})\nCOMPOSICAO: personagens {_pe} | fotos {_fo} | b-roll {_br} | animacoes {_an}\n'
        f'AQUISICAO (novos baixados): personagens {_nb["pessoas"]} takes | fotos {_nb["fotos"]} | b-roll {_nb["broll"]} takes | animacoes {_an} variantes ineditas\n'
        f'NOVOS USADOS no video: personagens {_nu["pessoas"]} | fotos {_nu["fotos"]} | b-roll {_nu["broll"]}\n')
_viol = []; _flg0 = []
if str(_fo).isdigit() and int(_fo) < int(os.environ.get('FOTOMIN', '4')): _flg0.append(f'FOTOS {_fo} < {os.environ.get("FOTOMIN", "4")} (rateio obrigatorio)')
if str(_pe).isdigit() and int(_pe) < int(os.environ.get('PERS_MIN', '8')): _viol.append(f'PERSONAGENS {_pe} < {os.environ.get("PERS_MIN", "8")} (alvo 12; real198 saiu com 3)')   # (usuario 12/11 noite) trava de personagens minimos
# REGRA 42 (usuario 12/11 noite): ~30% NOVO por video, dividido por categoria: personagens 4 | fotos 2 | b-roll 2 | animacoes (variante inedita) 3 = 11 takes novos de 32
for _k_, _lab_, _def_ in (('pessoas', 'PERSONAGENS', 4), ('fotos', 'FOTOS', 2), ('broll', 'B-ROLL', 2)):
    _mn_ = int(os.environ.get('NOVO_' + _lab_.replace('-', ''), _def_))
    if _nu[_k_] < _mn_: _viol.append(f'NOVOS {_lab_} USADOS {_nu[_k_]} < {_mn_} (regra 42)')
if str(_an).isdigit() and int(_an) < int(os.environ.get('NOVO_ANIM', '3')): _viol.append(f'ANIMACOES novas {_an} < 3 (regra 42)')
_flg0 += _viol; _viol = []   # REGRA 48: rateio/pisos viram FLAG na folha
try: _flg0 += [x for x in open(f'extrair/_trabalho/avisos_trava_{nome}.txt', encoding='utf-8').read().split(chr(10)) if x]
except Exception: pass
_txt += ('REPROVADO: ' + '; '.join(_viol) if _viol else 'RATEIOS OK') + chr(10)
open(_rel, 'w', encoding='utf-8').write(_txt); print(_txt)
if _viol and os.environ.get('FORCA_RATEIO') != '1': print('NAO VAI AO PDA: corrigir o rateio e remontar (REGRA 37)'); sys.exit(5)
t2 = time.time()
_hk = re.search(r'^HOOK pessoa: (\w+)', r.stdout, re.M)
_qc = subprocess.run([PY, 'ferramentas/qc_video.py', m.group(1)] + (['--hook', _hk.group(1)] if _hk else []) + ['--log', log], env=E, capture_output=True, text=True, encoding='utf-8', errors='replace'); print(_qc.stdout)
# REGRA 43 (usuario 12/11 noite): erro pequeno NAO derruba o video nem gera rodada: vira FLAG p/ o Code avaliar e consertar numa passada. BLOQUEIAM so: duracao < 61 s, hook com rosto errado, FLASH em excesso (> FLASH_BLOQ), pisos de personagens/conteudo novo
_as = sorted(set(re.findall(r'^ASSOCIADO: (.+)$', r.stdout, re.M)))
_bl0 = re.findall(r'^\s*- \[BLOQUEIO\] (.+)$', _qc.stdout, re.M); _bl = [x for x in _bl0 if 'DURA' in x.upper() or '61' in x]; _fl = [x for x in _bl0 if x not in _bl] + _flg0   # REGRA 48: so duracao bloqueia + [f'ASSOCIADO usado: {x}' for x in _as] + re.findall(r'^\s*- \[FLAG\] (.+)$', _qc.stdout, re.M)
_nfl = sum(1 for x in _fl if x.startswith('FLASH')); _FMX = int(os.environ.get('FLASH_BLOQ', '8'))
print(f'FLASHES: {_nfl} (bloqueia acima de {_FMX}) | FLAGS: {len(_fl)} | BLOQUEIOS: {len(_bl)}')
if _fl: _txt += 'FLAGS PARA O CODE AVALIAR E CONSERTAR (regra 43; 1 passada; nao viram rodada sozinhos): ' + ' | '.join(_fl) + chr(10)
if _bl:   # REGRA 48: flash em excesso vira FLAG (Code confere na folha)
    _mot = '; '.join(_bl + ([f'{_nfl} FLASHES > {_FMX}'] if _nfl > _FMX else [])); _txt = _txt.replace('RATEIOS OK', 'REPROVADO: ' + _mot); print('NAO VAI AO PDA:', _mot)
open(_rel, 'w', encoding='utf-8').write(_txt)
print(f'TEMPOS: estoque {t1 - t0:.0f} s | montagem {t2 - t1:.0f} s | qc {time.time() - t2:.0f} s | folha extrair\\_trabalho\\qc_{os.path.basename(m.group(1))[:-4]}.jpg')
# REGRA 41: classificacao do tempo TOTAL do video (desde a 1a rodada): OK <= 5:00 | TOLERANCIA <= 6:30 | STANDBY > 6:30
_tot = time.time() - T_INI; _stt = RV.status(_tot)
print(f'[REGRA 41] {nome}: {RV.fmt(_tot)} -> {_stt}', flush=True)
if _stt == 'STANDBY':
    open(_rel, 'a', encoding='utf-8').write(f'STANDBY: {RV.fmt(_tot)} > {RV.fmt(RV.TOL)}\n'); RV.standby(nome, piloto, _tot, m.group(1), 'video pronto mas estourou 6:30')
RV.registrar(nome, _tot, len(_rods) + 1)

# REGRA 49 (usuario 12/11 noite): Code lista os erros da folha ao usuario e espera 3 MIN a confirmacao; troca_take.py so libera depois (ou ORDEM_USUARIO=1)
open(f'extrair/_trabalho/confirmar_{nome}.txt', 'w').write(f'{time.time() + 180:.0f}')
print(f'[REGRA 49] LISTE os erros da folha ao usuario AGORA (checklist PASSAGEM_DA_FAIXA/CHECKLIST_FOLHA.md) e aguarde 3 min; sem resposta, conserte com troca_take.py {nome} T1 T2 ...')
