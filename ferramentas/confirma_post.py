r"""(usuario 25/11 23:18) CONFIRMACAO OBRIGATORIA DO POST NO PERFIL. Post que o script NAO constatou so fecha com este comando, depois de eu ver o VIDEO no perfil (prova_print conf + Read com o celular ligado).
Uso: python ferramentas\confirma_post.py <realN> <postado|nao_postado|desconhecido> "<o que vi na tela>"
Exige: conferencia de tela < 90 s (prova_print conf). Grava extrair\_trabalho\PERFIL_CONFIRMADO_<N>.txt (status, hora Brasilia, o que vi). 'postado' so se eu descrevi o video visto no perfil."""
import os, sys, time
R = r'C:\Users\namor\videos-geopolitica'; T = os.path.join(R, 'extrair', '_trabalho')
n = sys.argv[1].lower().replace('real', ''); st = sys.argv[2]; obs = ' '.join(sys.argv[3:]).strip()
if st not in ('postado', 'nao_postado', 'desconhecido'): sys.exit('status invalido')
if st == 'postado' and len(obs) < 15: sys.exit('RECUSADO: descreva o video que voce VIU no perfil (min. 15 caracteres).')
try: idade = time.time() - float(open(os.path.join(T, 'ULTIMA_CONFERENCIA.txt')).read().strip())
except Exception: idade = 1e9
if st == 'postado' and idade > 90: sys.exit(f'RECUSADO: sem conferencia de tela recente ({int(min(idade, 9999))} s). Rode prova_print.py conf e Read, depois repita.')
open(os.path.join(T, f'PERFIL_CONFIRMADO_{n}.txt'), 'w', encoding='utf-8').write(f"{time.strftime('%d/%m %H:%M:%S')} real{n} {st} | {obs}\n")
print(f'CONFIRMADO real{n}: {st}')
