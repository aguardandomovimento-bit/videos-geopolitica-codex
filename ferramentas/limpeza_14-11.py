r"""(Opus 14/11, ORDEM DO USUARIO: "limpar nosso estoque de video, apagar o estoque de audios para extrair, limpa o banco de videos (videos prontos antigos + arquivos de trabalho)"
e "Sim por favor" para ESVAZIAR essa leva do _lixo DE VEZ). Rodar SO depois do bloco 1 de postagem terminar.
Move pelo para_lixo.py (LIXO_USUARIO=1) e depois apaga SO os arquivos que esta limpeza moveu (snapshot do destino antes).
NAO toca: banco_novo, banco, broll, musica, animacoes, audios\ (narracoes), clipes_originais, contas\pereira, curtinhos, Suporte, H:\, Drive.
Em extrair\_trabalho so sai MIDIA (mp4/mov/mkv/webm/png/jpg/jpeg/wav/mp3/m4a); logs/json/csv/md/txt ficam (A11 e LOTE_USADOS dependem deles)."""
import os, sys, glob, subprocess, time, shutil
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
PY = os.path.join(R, 'ferramentas', '.venv-whisper', 'Scripts', 'python.exe')
MID = ('.mp4', '.mov', '.mkv', '.webm', '.png', '.jpg', '.jpeg', '.wav', '.mp3', '.m4a')
alvo = []
alvo += glob.glob('extrair/postar/*')                                                   # estoque de video (pasta postar)
for d in ('extrair/_dl_novos', 'extrair/_novos_09-11', 'extrair/_postar_08', 'audios_fila_nao_usados'):   # fontes de audio
    alvo += [f for f in glob.glob(f'{d}/**/*', recursive=True) if os.path.isfile(f)]
for d in ('aprovados_maquina', 'banco_aprovados_modelo', 'triagem_videos', 'refinamento', 'videos_pra_postar', 'aprovados_separados_pda_12-11'):   # videos prontos antigos
    alvo += [f for f in glob.glob(f'{d}/**/*', recursive=True) if os.path.isfile(f) and f.lower().endswith(MID)]
alvo += [f for f in glob.glob('extrair/_trabalho/**/*', recursive=True) if os.path.isfile(f) and f.lower().endswith(MID)]   # renders de trabalho
alvo = sorted(set(alvo)); tam = sum(os.path.getsize(f) for f in alvo) / 1e9
print(f'{len(alvo)} arquivos, {tam:.1f} GB')
if '--seco' in sys.argv: sys.exit(0)
dest = os.path.join(R, '_lixo', time.strftime('%Y-%m-%d') + '_via_guarda'); antes = set(os.listdir(dest)) if os.path.isdir(dest) else set()
E = {**os.environ, 'LIXO_USUARIO': '1', 'PYTHONIOENCODING': 'utf-8'}
for i in range(0, len(alvo), 200): subprocess.run([PY, 'ferramentas/para_lixo.py', *alvo[i:i + 200]], env=E, capture_output=True)
novos = [f for f in os.listdir(dest) if f not in antes] if os.path.isdir(dest) else []
liberado = 0
for f in novos:
    p = os.path.join(dest, f)
    try: liberado += os.path.getsize(p); os.remove(p)
    except Exception as e: print('falhou apagar', f, e)
open('lixo_log.txt', 'a', encoding='utf-8').write(f"{time.strftime('%d/%m %H:%M')} LIMPEZA 14/11 (ordem do usuario): {len(novos)} arquivos APAGADOS de vez ({liberado / 1e9:.1f} GB) de {dest}\n")
restam = [f for f in alvo if os.path.exists(f)]
print(f'apagados {len(novos)} ({liberado / 1e9:.1f} GB); nao movidos: {len(restam)}', restam[:10])
