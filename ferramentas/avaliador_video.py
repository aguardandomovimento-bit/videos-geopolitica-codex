r"""AVALIADOR DE VIDEO (usuario 18/11, modo SOMBRA - NAO LIBERA PORTAO, so da nota): le a folha qc_realN.jpg + checklist_realN.md + regras e historico de notas do usuario e devolve nota 0-10, veredito (APROVAR/DUVIDA/REPROVAR) e motivos. Roda no Codex (gpt-6-luna) so p/ videos novos; resultado em extrair\_trabalho\avaliacoes\realN.json.
uso: python ferramentas\avaliador_video.py realN         -> avalia 1 video
     python ferramentas\avaliador_video.py --calibrar     -> compara avaliacoes x notas do usuario (NOTAS_PILOTOS.csv + vapor_folha aprovar/reprovar) e imprime acerto
Autonomia so apos calibrar (>= 80% de acerto em >= 20 videos) E permissao explicita do usuario (hoje so o usuario libera o portao do PDA)."""
import os,sys,re,json,time,glob,subprocess
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); T=os.path.join(R,'extrair','_trabalho'); D=os.path.join(T,'avaliacoes'); os.makedirs(D,exist_ok=True)
ler=lambda f,n=6000:(open(f,encoding='utf-8',errors='replace').read()[:n] if os.path.exists(f) else '')
if sys.argv[1:] and sys.argv[1]=='--calibrar':
    notas=ler(os.path.join(R,'PASSAGEM_DA_FAIXA','NOTAS_PILOTOS.csv'),99999); ok=tot=0
    for f in glob.glob(os.path.join(D,'real*.json')):
        j=json.load(open(f,encoding='utf-8')); n=os.path.basename(f)[:-5]; m=re.search(rf'{n};(aprovado|reprovado)',notas)
        if not m: continue
        tot+=1; ok+= (j.get('veredito')=='APROVAR')==(m.group(1)=='aprovado')
    print(f'calibracao: {ok}/{tot} acertos' + (' (amostra pequena)' if tot<20 else '')); sys.exit(0)
n=sys.argv[1]; folha=next(iter(glob.glob(os.path.join(R,'extrair','**',f'qc_{n}.jpg'),recursive=True)),'')
subprocess.run([sys.executable,os.path.join(R,'ferramentas','construir_base_usuario.py')])
prompt=rf"""Voce e o AVALIADOR DE VIDEO (modo sombra). Avalie o video {n}. Folha de quadros (imagem): {folha}. Checklist automatico: extrair\_trabalho\checklist_{n}.md. PRIMEIRO leia INTEIRO extrair\_trabalho\base_usuario.md (TODOS os registros do usuario: regras, reclamacoes, notas, fluxo, observacoes; nao resuma, aplique) e use extrair\_trabalho\indice_fontes.md + Grep para consultar os demais registros por assunto. Regras: PASSAGEM_DA_FAIXA\REGRAS_DE_OURO_1_PAGINA.md e REGRAS_PERMANENTES_DO_USUARIO.md; reclamacoes do usuario: PASSAGEM_DA_FAIXA\18_RECLAMACOES_DO_USUARIO_13-11.md; notas anteriores do usuario: PASSAGEM_DA_FAIXA\NOTAS_PILOTOS.csv.
Checklist de olhar: hook com cutout grande e rosto certo; sincronia take x pessoa citada; sem takes/fotos repetidos; sem flash/P&B/espelho; legenda queimada legivel; variedade de animacao; setinha; duracao>=61 s (longo) ou 20-35 s com CTA (curtinho).
Responda SOMENTE um JSON em extrair\_trabalho\avaliacoes\{n}.json: {{"video":"{n}","nota":0-10,"veredito":"APROVAR|DUVIDA|REPROVAR","motivos":["..."],"confianca":0-1}}. NAO mexa em nenhum arquivo de video nem libere portao."""
subprocess.run([r'C:\Users\namor\AppData\Local\Programs\OpenAI\Codex\bin\codex.exe','exec','-s','read-only','--skip-git-repo-check','-m','gpt-6-luna','-c','model_reasoning_effort=high','-C',R,'-'],input=prompt,text=True,encoding='utf-8',timeout=900)
print(ler(os.path.join(D,f'{n}.json')) or 'sem avaliacao gerada')
