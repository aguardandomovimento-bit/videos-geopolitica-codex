r"""BASE DE CONHECIMENTO DO USUARIO p/ os AVALIADORES (usuario 18/11: 'coloque tudo que eu registrei na maquina para eles'). Gera:
  extrair\_trabalho\base_usuario.md  = TEXTO INTEGRAL (sem resumir) dos registros prioritarios: regras permanentes, regras de ouro, TODAS as reclamacoes, checklist, notas dos pilotos, CLAUDE.md, hierarquia, fluxo mestre/visao do usuario, observacoes, erros e correcoes, protocolo, modelos.
  extrair\_trabalho\indice_fontes.md  = lista de TODOS os demais registros (PASSAGEM_DA_FAIXA, docs, textos) com caminho e tamanho p/ consulta por Grep.
Rodar antes de cada avaliacao (os avaliadores chamam sozinhos)."""
import os,glob,time
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); T=os.path.join(R,'extrair','_trabalho')
P='PASSAGEM_DA_FAIXA/'
PRIOR=[P+'REGRAS_PERMANENTES_DO_USUARIO.md',P+'REGRAS_DE_OURO_1_PAGINA.md',P+'18_RECLAMACOES_DO_USUARIO_13-11.md',P+'CHECKLIST_PRODUCAO.md',P+'NOTAS_PILOTOS.csv','CLAUDE.md',P+'HIERARQUIA_DO_FLUXO.md',P+'05_FLUXO_MESTRE.md',P+'11_FLUXO_PERFEITO_VISAO_DO_USUARIO.md',P+'14_OBSERVACOES_DO_USUARIO_11-11_ZEFIRO.md',P+'15_ERROS_E_CORRECOES_POSTAGEM_E_MONTAGEM.md',P+'00_PROTOCOLO_FIXO.md',P+'MODELOS_REFERENCIA_15-11.md',P+'11_MODELOS_APROVADOS.md',P+'ANALISE_DEPURACAO_16-11.md',P+'19_MODELO_PERSONAGEM_UNICO_13-11.md',P+'22_DIRETRIZES_AUDIO_PROPRIO.md',r'C:\Users\namor\.claude\CLAUDE.md']
out=[f'# BASE DO USUARIO (gerada {time.strftime("%d/%m %H:%M")}; texto integral dos registros prioritarios)\n']
usados=set()
for f in PRIOR:
    if os.path.exists(f):
        usados.add(os.path.abspath(f)); out.append(f'\n\n=================== {f} ===================\n'+open(f,encoding='utf-8-sig',errors='replace').read())
open(os.path.join(T,'base_usuario.md'),'w',encoding='utf-8').write(''.join(out))
ind=['# INDICE DE FONTES (consulte por Grep por assunto)\n']
for pat in (P+'*.md',P+'*.csv',P+'*.txt','docs/*.md','CODEX/*.md','textos/*_postar.txt'):
    for f in sorted(glob.glob(pat)):
        if os.path.abspath(f) not in usados: ind.append(f'- {f} ({os.path.getsize(f)} bytes)')
open(os.path.join(T,'indice_fontes.md'),'w',encoding='utf-8').write('\n'.join(ind)+'\n')
print('base_usuario.md',os.path.getsize(os.path.join(T,'base_usuario.md')),'bytes |',len(ind)-1,'fontes no indice')
