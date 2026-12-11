r"""CAMADA DE IA DO FISCAL DA POSTAGEM (usuario 18/11, modo sombra): 1x por hora o Codex (gpt-6-luna) le o relatorio do fiscal (FISCAL_POSTAGEM.md) + logs do dia e procura o que as regras fixas NAO pegam: padroes de falha, gargalos, desperdicio de tempo, riscos de flag/alcance, sugestoes. SO LE (sandbox read-only). Saida: extrair\_trabalho\FISCAL_IA.md (curto).
uso: python ferramentas\fiscal_ia.py [--loop]   (--loop = a cada 60 min)"""
import os,sys,time,subprocess
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); T=os.path.join(R,'extrair','_trabalho')
PROMPT=r"""Voce e o FISCAL-IA da postagem (modo sombra, SO LEITURA; nao execute nada que mude arquivo/celular, nao use o celular). Projeto C:\Users\namor\videos-geopolitica.
PRIMEIRO leia INTEIRO extrair\_trabalho\base_usuario.md (TODOS os registros do usuario: regras, reclamacoes, notas, fluxo, observacoes; nao resuma, aplique) e use extrair\_trabalho\indice_fontes.md + Grep para consultar os demais registros por assunto. Leia: extrair\_trabalho\FISCAL_POSTAGEM.md, extrair\_trabalho\relatorio_rodadas.csv (so as linhas de hoje), extrair\falhas_rajada.txt (so hoje), os extrair\_trabalho\plano_*.log mais recentes (cauda), extrair\_trabalho\ledger_dia.json, PASSAGEM_DA_FAIXA\REGRAS_PERMANENTES_DO_USUARIO.md (secao 18/11) e o fim de PASSAGEM_DA_FAIXA\18_RECLAMACOES_DO_USUARIO_13-11.md.
Procure o que as regras fixas NAO pegam: padroes repetidos de falha (mesmo passo, mesmo celular), tempo perdido (conta com muitas tentativas), rolagem/likes desproporcionais, risco de flag/alcance (intervalos curtos, repeticao de legenda/capa/hashtags entre contas), gargalos do script, e o que o usuario reclamou e ainda nao foi resolvido.
Escreva extrair\_trabalho\FISCAL_IA.md com NO MAXIMO 15 linhas: (1) 3 achados mais importantes com evidencia (arquivo/linha), (2) 2 sugestoes de ajuste concretas no script, (3) nivel de risco do dia (baixo/medio/alto). Sem enrolacao."""
def uma_vez():
    subprocess.run([sys.executable,os.path.join(R,'ferramentas','construir_base_usuario.py')])
    subprocess.run([r'C:\Users\namor\AppData\Local\Programs\OpenAI\Codex\bin\codex.exe','exec','-s','read-only','--skip-git-repo-check','-m','gpt-6-luna','-c','model_reasoning_effort=high','-C',R,'-'],input=PROMPT,text=True,encoding='utf-8',timeout=900,capture_output=True)
    open(os.path.join(T,'fiscal_ia.log'),'a',encoding='utf-8').write(time.strftime('%H:%M')+' fiscal_ia rodou\n')
if __name__=='__main__':
    while True:
        try: uma_vez()
        except Exception as e: open(os.path.join(T,'fiscal_ia.log'),'a',encoding='utf-8').write(time.strftime('%H:%M')+' erro '+str(e)[:100]+'\n')
        if '--loop' not in sys.argv: break
        time.sleep(3600)
