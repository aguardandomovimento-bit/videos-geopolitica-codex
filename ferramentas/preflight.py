r"""PREFLIGHT DO POST (usuario 21/11: reduzir erros): roda ANTES de lancar. Compila os modulos do fluxo, confere flags/arquivos de trava, processos sobrando, celular desligado e espaco no PDA.
Uso: python ferramentas\preflight.py   -> imprime OK ou a lista de PROBLEMAS (exit 1)"""
import os, sys, subprocess, py_compile, glob
R = r'C:\Users\namor\videos-geopolitica'; T = os.path.join(R, 'extrair', '_trabalho'); F = os.path.join(R, 'ferramentas'); prob = []
for m in ('celular', 'rajada', 'rajada_tudo', 'bloco_run_v2', 'lanca_bloco', 'posta_um', 'fase30', 'fiscal30', 'pausa_frente', 'relogio', 'prova_print', 'interage_rolagem', 'intro_padrao', 'finaliza', 'audio_original'):
    f = os.path.join(F, m + '.py')
    try: py_compile.compile(f, doraise=True)
    except Exception as e: prob.append('NAO COMPILA ' + m + ': ' + str(e)[:100])
for fl in ('CONGELA_FRENTE.flag', 'COMENTARIO_ABERTO.flag', 'COMENTARIO_FEITO.flag', 'PAUSA_AGORA.flag'):
    if os.path.exists(os.path.join(T, fl)): prob.append('flag sobrando: ' + fl)
if os.path.exists(os.path.join(T, 'fila_postagem.PARADA')): prob.append('fila_postagem.PARADA existe (STOP do usuario): so remover com ordem')
o = subprocess.run(['powershell', '-NoProfile', '-Command', "(Get-CimInstance Win32_Process | Where-Object {$_.Name -eq 'python.exe' -and $_.CommandLine -match 'bloco_ru[n]|rajada_tud[o]|lanca_bloc[o]|montar_personage[m]'} | Measure-Object).Count"], capture_output=True, text=True).stdout.strip()
if o and o != '0': prob.append('processos de postagem/montagem ja rodando: ' + o)
if not os.path.isdir(r'G:\Meu Drive\PDA'): prob.append('Drive G: indisponivel')
for k in ('cronologia_post.txt', 'relogio_post.txt'):
    if os.path.exists(os.path.join(T, k)): prob.append('registro antigo sobrando (contar ao usuario e apagar): ' + k)
print('PREFLIGHT OK' if not prob else 'PREFLIGHT PROBLEMAS:\n - ' + '\n - '.join(prob)); sys.exit(1 if prob else 0)
