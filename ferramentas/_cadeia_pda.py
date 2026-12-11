import subprocess, sys, os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PY = os.path.join('ferramentas', '.venv-whisper', 'Scripts', 'python.exe')
cad = {'A': [('noticia_esq_bolsa', 'lula', 'banco_novo/_dedo/lula/lula_chorando.png', 'lula,dilma'), ('curiosidade_esq_lula', 'lula', 'banco_novo/_dedo/lula/lula_grades.png', 'lula,dilma')],
       'B': [('noticia_dir_obras', 'tarcisio', 'banco_novo/_dedo/tarcisio/tarcisio_dedo.png', 'tarcisio,nunes')],
       'C': [('curiosidade_dir_michelle', 'michele', 'banco_novo/_dedo/michele/michele_dedo.png', 'michele,bolsonaro')]}[sys.argv[1]]
for i, (n, a, f, c) in enumerate(cad):
    with open(f'extrair/_trabalho/cad_{sys.argv[1]}_{i}.log', 'w', encoding='utf-8') as lg:
        subprocess.run([PY, 'ferramentas/_refaz_pda.py', n, a, f, c, sys.argv[2]], stdout=lg, stderr=subprocess.STDOUT, env={**os.environ, 'PYTHONIOENCODING': 'utf-8'})
