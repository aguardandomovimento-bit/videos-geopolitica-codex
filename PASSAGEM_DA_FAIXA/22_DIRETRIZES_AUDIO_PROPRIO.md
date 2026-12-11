# DIRETRIZES DO AUDIO PROPRIO (texto do Code) - achadas na maquina 13/11 noite
Fontes: .claude/skills/producao-video/SKILL.md (linhas 12-13,15), PASSAGEM_DA_FAIXA/00_PROTOCOLO_FIXO.md (regra 46), ORDENS_DO_USUARIO.md (linhas 123,170,176), textos/*.txt (exemplos: curiosidade_dir_michelle, esperanca_*).
1. Mistura: 80% curiosidade/esperanca (esq ou dir) + 20% noticia. Pesquisa de noticia: abrir a HOME dos portais (Chrome logado).
2. Texto LEVE, UNICO, SEM numeros, sem citar fonte, sem palavras/temas sensiveis; CTA forte e VARIADO (ferramentas\cta_usados.txt, nao repetir).
3. Arquivo: textos\realN.txt -> voz GRATIS: python ferramentas\voz_edge.py realN pt-BR-AntonioNeural 62  (VARIAR a voz: Francisca/Thalita/Duarte/Raquel; piper offline). ElevenLabs DESCARTADO (nao pagar).
4. Duracao >= 61 s (alvo 62, max ~64): voz e takes terminam juntos; setinha em todo video; legenda queimada sem tarja; legenda do post generica (sem CTA/emoji).
5. Gera audios\realN.mp3 + extrair\_audio\realN.json (palavras com tempo) -> montar_personagem.py realN PESSOA.
6. Personagem unico (19_MODELO...), priorizar pastas com MUITO material (ranking_banco.py). Nunca audio de terceiros neste modelo.
LACUNA: a ESCRITA do texto (pesquisar noticia + redigir) hoje e feita pelo Code; para o script fazer sozinho precisa de chave de LLM (ANTHROPIC_API_KEY no .env) - nao existe ainda.

## ONDE PESQUISAR NOTICIA (achado 13/11, em docs\CLAUDE_COMPLETO_08-11.md l.174/180 e PASSAGEM_DA_FAIXA\_arquivo_aurora\02_ESTADO l.33/44)
Direita: O Antagonista, Gazeta do Povo, Revista Oeste, Crusoe, Veja, R7, Blog do Claudio Dantas. Esquerda: qualquer jornal. Politica geral: Poder360, Congresso em Foco, Agencia Brasil, Agencia Senado.
WebSearch devolve materia antiga: abrir DIRETO a HOME do portal (web-fetch/Chrome). Ancorar em noticia DO DIA, linha pro-direita; NAO citar o veiculo na narracao (so em textos\<nome>_postagem.txt).
EVITAR (sensiveis): TSE, eleicao/eleicoes, fraude, faccoes criminosas, preso, ditador, oposicao (usar "votacao", "urnas"). Texto ~940-1000 caracteres cobre 60 s.

## GANCHO (usuario 14/11: "tenta melhorar o gancho, resultado deles ainda esta fraco") - NO SCRIPT: criar_audio.valida reprova
- 1a frase CURTA (ate 12 palavras), com o NOME do personagem e um CONFLITO, SURPRESA, PERGUNTA ou CONSEQUENCIA para quem assiste. Ex.: "Moro ganhou o Parana, e agora todo mundo quer saber o proximo passo." / "Ninguem esperava esse recado de Trump para o Brasil." / "Michelle chegou ao Senado, e um detalhe esta incomodando muita gente."
- 2a frase promete a revelacao ("e o motivo pouca gente percebeu"; "e o que vem depois pode mudar tudo"). So depois o contexto.
- PROIBIDO abrir descrevendo cargo/perfil (lote 14/11 abriu assim e rendeu pouco): "O ministro X tem um estilo...", "X e um dos nomes mais...", "X virou uma das vozes...", "A deputada X e...", "O governador X comanda...".
