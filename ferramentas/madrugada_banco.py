r"""(usuario 22/11) ROTINA DA MADRUGADA DO BANCO: limpar com varias peneiras/filtros e SUBSTITUIR por takes novos e melhores do Instagram.
Parte LOCAL (este script, rodar de madrugada, 1 pasta por vez): conferencia de rosto + peneira (max 3 por fonte, duplicata, borrado, escuro, P&B...) -> tudo vai p/ _lixo\banco_limpeza_<data> com manifesto (nada e apagado).
Parte INSTAGRAM (o Code faz no Chrome, ver PASSAGEM_DA_FAIXA\MISSAO_MADRUGADA_BANCO_22-11.md): por pasta, 2-3 buscas sem acento -> extrair\_trabalho\baixa_pasta.sh <pasta> <ids> (baixa + rosto + peneira + troca 1x1 com MIN_FICAM).
uso (venv-whisper): python ferramentas\madrugada_banco.py [pasta1 pasta2 ...]   (sem args = todas as pastas de pessoas de banco_novo)"""
import os, sys, glob, subprocess, time
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
PY = sys.executable; D = time.strftime('%Y-%m-%d'); ENV = {**os.environ, 'PYTHONIOENCODING': 'utf-8'}
pastas = sys.argv[1:] or sorted(os.path.basename(p.rstrip('\/')) for p in glob.glob('banco_novo/*/') if not os.path.basename(p.rstrip('\/')).startswith('_') and glob.glob(os.path.join(p, '*.mp4')))
for p in pastas:
    n0 = len(glob.glob(f'banco_novo/{p}/*.mp4')); print(f'== {p} ({n0} takes)', flush=True)
    subprocess.run([PY, 'extrair/_trabalho/limpa_rosto.py', p], env=ENV)
    subprocess.run([PY, 'ferramentas/peneira_banco.py', p], env={**ENV, 'PENEIRA_MAXF': '3', 'PENEIRA_TAG': '_madrugada_' + p})
    csvp = f'extrair/_trabalho/peneira/PENEIRA_{D}_madrugada_{p}.csv'
    if os.path.exists(csvp): subprocess.run([PY, 'ferramentas/aplica_peneira.py', csvp], env=ENV)
    n1 = len(glob.glob(f'banco_novo/{p}/*.mp4')); print(f'   {p}: {n0} -> {n1} takes (faltam {max(0, 20 - n1)} p/ meta 20: baixar do Instagram)', flush=True)
