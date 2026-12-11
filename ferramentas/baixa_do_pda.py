r"""(usuario 22/11) TIRAR DO PDA UM POR UM, conforme o usuario AUTORIZAR a postagem de cada video.
uso (venv-whisper): python ferramentas\baixa_do_pda.py <realN | trecho do nome do arquivo> [postado|descartado]
Move o video do PDA (G:\Meu Drive\PDA) para _lixo\<data>_postados_pda (NADA e apagado de vez), marca o status no PASSAGEM_DA_FAIXA\DESTINO_VIDEOS_POR_CONTA.csv e mostra a conta de destino.
So rodar DEPOIS que o usuario mandou postar/autorizou aquele video (regra: PDA so se mexe com ordem)."""
import os, sys, glob, shutil, time
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
alvo = sys.argv[1]; status = sys.argv[2] if len(sys.argv) > 2 else 'postado'; PDA = r'G:\Meu Drive\PDA'
fs = [f for f in glob.glob(os.path.join(PDA, '*.mp4')) if alvo.lower() in os.path.basename(f).lower() and 'PILOTO' not in os.path.basename(f) and 'TESTE' not in os.path.basename(f)]
if len(fs) != 1: print('esperava 1 video, achei:', [os.path.basename(f) for f in fs]); sys.exit(1)
D = os.path.join('_lixo', time.strftime('%Y-%m-%d') + '_postados_pda'); os.makedirs(D, exist_ok=True); dst = os.path.join(D, os.path.basename(fs[0])); shutil.move(fs[0], dst)
CSV = 'PASSAGEM_DA_FAIXA/DESTINO_VIDEOS_POR_CONTA.csv'; conta = '?'
if os.path.exists(CSV):
    rows = [l.rstrip('\n').split(';') for l in open(CSV, encoding='utf-8')]
    for r in rows[1:]:
        if len(r) >= 5 and (alvo.lower() in r[0].lower() or alvo.lower() in r[2].lower()): r[3] = status; r[4] = time.strftime('%Y-%m-%d %H:%M'); conta = r[1]
    open(CSV, 'w', encoding='utf-8').write(''.join(';'.join(r) + '\n' for r in rows))
print(f'{os.path.basename(fs[0])} -> {dst} | conta {conta} | status {status}')
