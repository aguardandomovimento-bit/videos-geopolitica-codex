r"""PREP DE BLOCO (07/11): pega audios NOVOS de G:\Meu Drive\Áudios (que ainda nao estao em modelos\audios_novos, por tamanho), numera (realN), extrai audio 44,1 kHz (adeclip+loudnorm),
transcreve todos de uma vez, calcula o CORTE (fim de frase 57,5-62,3 s) e escolhe um CTA do banco (comprimento certo p/ fechar ~62,5 s) e lista NOMES capitalizados com status OK/FALTA (banco/foto).
uso (venv-whisper): python ferramentas\bloco_prep.py [n_audios=6]   -> grava extrair\_trabalho\plano_prep.json e imprime resumo curto."""
import os, sys, re, json, glob, shutil, subprocess, unicodedata
ROOT = os.getcwd(); os.chdir(ROOT)
N = int(sys.argv[1]) if len(sys.argv) > 1 else 6
A = r'G:\Meu Drive\Áudios'; AN = 'modelos/audios_novos'
sizes = {os.path.getsize(f) for f in glob.glob(AN + '/*.mp4')}
novos = [os.path.join(A, '23219ebd5431422d24561582eae17f11.mp4')]
nums = [int(re.search(r'real(\d+)', f).group(1)) for f in glob.glob(AN + '/real*.mp4')]; n0 = max(nums) + 1
ns = []
for i, f in enumerate(novos):
    n = n0 + i; ns.append(n); shutil.copy(f, f'{AN}/real{n}.mp4')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{AN}/real{n}.mp4', '-vn', '-ac', '1', '-ar', '44100', '-af', 'volume=-8dB,adeclip=threshold=25:window=55:overlap=75,loudnorm=I=-17:TP=-2:LRA=9', '-c:a', 'libmp3lame', '-b:a', '160k', f'audios/real{n}_orig.mp3'], check=True)
    shutil.copy(f'audios/real{n}_orig.mp3', f'audios/real{n}.mp3')
subprocess.run([sys.executable, 'ferramentas/transcrever.py'] + [f'audios/real{n}_orig.mp3' for n in ns], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
ms = open('ferramentas/montar_sync.py', encoding='utf-8-sig').read()
PES = eval(re.search(r'PESSOAS = (\[.*?\])\nTEMAS', ms, re.S).group(1).replace('\n', ' '))
def norm(s): return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())
def conhecido(tok):
    t = norm(tok)
    for rx, p in PES:
        if re.fullmatch(rx, t):
            ok = glob.glob(f'banco_novo/{p}/*.mp4') or glob.glob(f'banco/{p}/*.mp4')
            return p, 'OK' if ok else 'SO_FOTO' if glob.glob(f'banco_novo/_fotos/{p}/*_zi.mp4') else 'FALTA'
    return None, None
CTAS = ["Comenta aqui o que você acha disso!", "Segue o perfil e comenta o que pensa!", "Salva esse vídeo e segue o perfil agora!",
        "Comenta de que lado você está e segue o perfil agora!", "Manda esse vídeo pra alguém que precisa ver isso!", "Segue o perfil pela setinha ao lado e não perde a próxima!",
        "Deixa sua opinião nos comentários e clica na setinha para seguir o perfil agora mesmo!", "Quem concorda comenta sim e segue o perfil pela setinha ao lado!", "Chama um amigo pra ver esse vídeo e segue o perfil na setinha!",
        "Isso ainda vai render muito. Clica na setinha ao lado, segue o perfil e não perde o próximo capítulo dessa história!", "Se você chegou até aqui, merece saber o resto. Segue o perfil na setinha e comenta o que achou!",
        "Esse assunto está longe de acabar. Segue o perfil pela setinha ao lado e comenta quem você acha que está certo!"]
usados = set(open('ferramentas/cta_usados.txt', encoding='utf-8').read().splitlines()) if os.path.exists('ferramentas/cta_usados.txt') else set()
STOP = set('Agora Mas Segundo Depois Isso Essa Esse Ele Ela Um Uma Os As O A Em No Na Para Por Com Se E De Do Da Que Como Quando Porque Só Até Já Nas Nos Todo Toda Estados Unidos Brasil Bomba Olha Veja Será Então Traduzindo Enquanto Durante Apenas Imediatamente Fontes Quem Mais Entre Também Cinco Deixe Comenta Foi Para'.split())
plano = []
for n in ns:
    d = json.load(open(f'extrair/_audio/real{n}_orig.json', encoding='utf-8')); w = d['words']; dur = d['q']['duracao']; ult = w[-1]['e']
    ends = [x['e'] for x in w if x['w'][-1] in '.!?']
    c = [e for e in ends if 57.5 <= e <= 62.3] or [e for e in ends if 48 <= e <= 62.3]
    corte = (max(c) + 0.05) if c else min(ult, 62.3)
    alvo = 62.6 - corte - 0.15
    cta = min([x for x in CTAS if x not in usados] or CTAS, key=lambda x: abs(len(x) / 15.0 - alvo))
    open('ferramentas/cta_usados.txt', 'a', encoding='utf-8').write(cta + '\n'); usados.add(cta)
    txt = ' '.join(x['w'] for x in w); nomes = {}
    for m in re.finditer(r"(?<![.!?]\s)(?<!^)\b([A-ZÁÉÍÓÚÂÊÔÃÕÇ][a-záéíóúâêôãõç]{2,})", txt):
        t = m.group(1)
        if t not in STOP: nomes[t] = nomes.get(t, 0) + 1
    st = {t: (conhecido(t)[1] or 'DESC') for t in nomes}
    plano.append({'n': n, 'dur': round(dur, 1), 'corte': round(corte, 2), 'cta': cta, 'nomes': {t: [nomes[t], st[t]] for t in nomes}, 'inicio': txt[:140]})
json.dump(plano, open('extrair/_trabalho/plano_prep.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for p in plano:
    print(f"real{p['n']} {p['dur']}s corte {p['corte']} | {p['inicio'][:100]}\n   nomes: {', '.join(t + ':' + v[1] for t, v in p['nomes'].items() if v[1] != 'OK')}")
