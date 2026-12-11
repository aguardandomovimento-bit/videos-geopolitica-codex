r"""PALAVRA MESTRE "GARI" (usuario 14/11 noite): usuario escreveu GARI = o(s) video(s) que o Code pos no PDA foram aprovados/usados ->
tira do PDA, tira da maquina (master/copias/testes) e tira do banco de audios o video-fonte do audio usado. Sem perguntar. banco\ e banco_novo\ NUNCA.
Lista de pendentes: extrair\_trabalho\pda_pendentes.txt (o entrega_pda.py grava cada realN que pos no PDA).
uso: python ferramentas\gari.py            (todos os pendentes)
     python ferramentas\gari.py 311 315    (so esses)"""
import os, sys, subprocess
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); P = 'extrair/_trabalho/pda_pendentes.txt'
pend = [l.strip() for l in open(P, encoding='utf-8')] if os.path.exists(P) else []
alvo = [a for a in sys.argv[1:] if a.isdigit()] or [p for p in dict.fromkeys(pend) if p]
if not alvo: sys.exit('GARI: nada pendente no PDA')
subprocess.run([sys.executable, 'ferramentas/sai_da_maquina.py', *alvo, '--pda'])
open(P, 'w', encoding='utf-8').write(''.join(p + '\n' for p in pend if p and p not in alvo))
print('GARI feito:', ', '.join('real' + a for a in alvo))
