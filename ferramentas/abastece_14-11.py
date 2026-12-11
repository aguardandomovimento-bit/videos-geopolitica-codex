r"""(Sonnet 14/11) ABASTECIMENTO EM LOTE do banco (regra 26: atacado, nunca durante a producao de um video). Caminho do 21_ARSENAL: baixa_pessoas_yt.py (takes) + fotos_pessoa.py (fotos).
Ordem = personagens que mais aparecem nas noticias e estao SEM MATERIAL / fracos. uso (venv-whisper): python ferramentas\abastece_14-11.py"""
import os, sys, subprocess, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
PY = os.path.join(ROOT, 'ferramentas', '.venv-whisper', 'Scripts', 'python.exe'); E = {**os.environ, 'PYTHONIOENCODING': 'utf-8', 'NVID': '6', 'PORVID': '2', 'MAXT': '40'}   # (14/11 usuario) varios videos DIFERENTES por pessoa, 2 takes de cada
PLANO = [   # cada pessoa: 3 buscas base + variantes (entrevista, debate, coletiva, ano) para trazer VIDEOS diferentes
 ('rubio', ['Marco Rubio discurso', 'Marco Rubio entrevista', 'Marco Rubio secretario de estado coletiva'], 'Marco Rubio'),
 ('vance', ['JD Vance discurso', 'JD Vance entrevista', 'Vice presidente JD Vance'], 'JD Vance'),
 ('xi', ['Xi Jinping discurso', 'Xi Jinping entrevista', 'Xi Jinping encontro'], 'Xi Jinping'),
 ('netanyahu', ['Benjamin Netanyahu discurso', 'Netanyahu entrevista', 'Netanyahu coletiva'], 'Benjamin Netanyahu'),
 ('macron', ['Emmanuel Macron discurso', 'Macron entrevista', 'Macron coletiva'], 'Emmanuel Macron'),
 ('bukele', ['Nayib Bukele discurso', 'Bukele entrevista', 'Bukele coletiva'], 'Nayib Bukele'),
 ('delcy', ['Delcy Rodriguez discurso', 'Delcy Rodriguez entrevista', 'Delcy Rodriguez vice presidente'], 'Delcy Rodriguez'),
 ('ciro', ['Ciro Gomes entrevista', 'Ciro Gomes discurso', 'Ciro Gomes debate'], 'Ciro Gomes'),
 ('erika_hilton', ['Erika Hilton discurso', 'Erika Hilton entrevista', 'Erika Hilton deputada'], 'Erika Hilton'),
 ('nikolas', ['Nikolas Ferreira discurso', 'Nikolas Ferreira entrevista', 'Nikolas Ferreira deputado'], 'Nikolas Ferreira'),
 ('dino', ['Flavio Dino entrevista', 'Flavio Dino discurso', 'Flavio Dino ministro STF'], 'Flavio Dino'),
]
for pasta, buscas, nome in PLANO:
    t0 = time.time(); print(time.strftime('%H:%M:%S'), '== abastecendo', pasta, flush=True)
    r = subprocess.run([PY, '-u', 'ferramentas/baixa_pessoas_yt.py', pasta, *buscas], env=E, capture_output=True, text=True, encoding='utf-8', errors='replace'); print((r.stdout + r.stderr)[-400:], flush=True)
    r = subprocess.run([PY, '-u', 'ferramentas/fotos_pessoa.py', pasta, nome, '8'], env=E, capture_output=True, text=True, encoding='utf-8', errors='replace'); print((r.stdout + r.stderr)[-250:], flush=True)
    print('   %s pronto em %.0f s' % (pasta, time.time() - t0), flush=True)
print('ABASTECIMENTO COMPLETO', time.strftime('%H:%M:%S'), flush=True)
