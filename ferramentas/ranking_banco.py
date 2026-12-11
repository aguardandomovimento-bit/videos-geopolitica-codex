r"""Ranking dos personagens do modelo PERSONAGEM UNICO por material (takes + fotos em banco_novo). REGRA (usuario 13/11): ao CRIAR audios de noticia, PRIORIZAR quem tem MUITO material.
uso: python ferramentas\ranking_banco.py [n=15]   (importavel: ranking() -> [(pasta, takes, fotos)])"""
import os, glob, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PERSONAGENS = ['trump','putin','xi','macron','bukele','milei','delcy','rubio','vance','netanyahu','moraes','lula','mendonca','bolsonaro','dino','flavio','eduardo','gilmar','michele','nikolas','janones','gusttavo','zeze','moro','tarcisio','ciro','tabata','dilma','alckmin','fux','nunes','nunes_marques','marina','deltan','magno','erika_hilton','lindbergh','pavinato','romario','campopiano','marcal','malafaia','janja']
NOMES = {'valdemar': r'valdemar|costa neto', 'motta': r'hugo mott?a|\bmott?a\b', 'cunha': r'eduardo cunha|\bcunha\b', 'trump': 'trump', 'putin': 'putin', 'xi': 'xi jinping', 'macron': 'macron', 'bukele': 'bukele', 'milei': 'milei', 'delcy': 'delcy', 'rubio': 'rubio', 'vance': '\\bvance', 'netanyahu': 'netanyahu', 'moraes': 'moraes', 'lula': '\\blula\\b', 'mendonca': 'mendon[cç]a', 'bolsonaro': 'jair bolsonaro|\\bbolsonaro\\b', 'dino': 'fl[aá]vio dino|\\bdino\\b', 'flavio': 'fl[aá]vio bolsonaro|\\bfl[aá]vio\\b', 'eduardo': 'eduardo bolsonaro', 'gilmar': 'gilmar', 'michele': 'michelle', 'nikolas': r'nikolas|nicol[aá]s ferreira|\bnicol[aá]s\b', 'janones': 'janones', 'gusttavo': 'gusttavo lima', 'zeze': 'zez[eé] di', 'moro': 'sergio moro|s[eé]rgio moro', 'tarcisio': 'tarc[ií]sio', 'ciro': 'ciro gomes', 'tabata': 't[aá]bata', 'dilma': 'dilma', 'alckmin': 'alckmin', 'fux': '\\bfux\\b', 'nunes_marques': 'nunes marques', 'nunes': r'ricardo nunes|\bnunes\b(?! marques)', 'marina': 'marina silva', 'deltan': 'deltan', 'magno': 'magno malta', 'erika_hilton': 'erika hilton', 'lindbergh': 'lindbergh', 'pavinato': 'pavinato', 'romario': 'rom[aá]rio', 'campopiano': 'campopiano', 'marcal': 'marcal|marçal', 'malafaia': 'malafaia', 'janja': 'janja', 'vorcaro': 'vorcaro', 'davi': 'alcolumbre', 'guterres': 'guterres', 'khamenei': 'khamenei', 'maduro': '\\bmaduro', 'kim': 'kim jong', 'erdogan': 'erdogan', 'pezeshkian': 'pezeshkian', 'obama': '\\bobama', 'tebet': 'simone tebet', 'valdemar': 'valdemar', 'marinho': 'rogerio marinho', 'cleitinho': 'cleitinho', 'jeronimo': 'jeronimo', 'damares': 'damares', 'biden': '\\bbiden', 'zelensky': 'zelensk'}   # regex (texto normalizado, sem acento) -> pasta de banco_novo; compartilhado por criar_audio.py e montar_personagem.py
def ranking():
    r = []
    for p in PERSONAGENS:
        t = len([f for f in glob.glob(os.path.join(ROOT, 'banco_novo', p, '*.mp4')) if '_zi' not in f])
        f = len(glob.glob(os.path.join(ROOT, 'banco_novo', '_fotos', p, '_raw', '*.jpg')))
        r.append((p, t, f))
    return sorted(r, key=lambda x: -(x[1] + 3 * x[2]))
if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 15
    for p, t, f in ranking()[:n]: print(f'{p}: {t} takes, {f} fotos')
    print('SEM MATERIAL (<15 takes):', [p for p, t, f in ranking() if t < 15])
