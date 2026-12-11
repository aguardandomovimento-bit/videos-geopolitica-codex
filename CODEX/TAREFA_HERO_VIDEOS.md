# TAREFA DO MATUTO (usuario 17/11): GERAR VIDEOS/FOTOS DE GANCHO (hook)
Entre no GPT/ChatGPT (sua infraestrutura) e gere, por personagem (Lula, Moraes, Trump, Bolsonaro, Flavio, Dilma, Michele, Putin...):
1) HERO VIDEO 9:16 curto (3-5 s): o personagem CHORANDO, ATRAS DAS GRADES, DEDO DO MEIO, APONTANDO PARA A CAMERA ou GARGALHADA. Rosto fiel as fotos do banco, sem texto/marca. Salvar: banco_novo\_dedo\<pessoa>\<pessoa>_hero_<acao>_NN.mp4 (hook_fx.py usa em cima, y=0..810, nos 2 s do gancho).
2) FOTO de baixo (ou video): <pessoa>_dedo_NN.png / _chorando_NN.png / _grades_NN.png / _gargalhada_NN.png (preenche TODA a metade inferior, y=1110..1920; fogos por cima). Pode ser o adversario/pessoa citada.
Conferir rosto com ferramentas\rosto_id.py. Lista do que falta: banco_novo\_dedo\_faltam_chatgpt.txt (linhas pessoa|tipo; hero_video = falta o video). Nao postar, nao mexer em banco\, relatorio de 3 linhas ao Frente.

## ORIENTACOES EXTRAS (usuario 17/11 noite, apos ver o teste do gancho 'Flavio em cima + Lula dedo do meio embaixo': 'ficou excelente, perfeito')
- O MODELO ESTA APROVADO: so ir melhorando a partir dele. A foto do teste (lula_dedo.png) JA ERA do banco: o MATUTO TEM QUE FAZER AS DELE, NOVAS (varias por personagem), geradas no GPT dele; nao reaproveitar as do banco.
- ELE PODE (e deve, quando der) GERAR VIDEO no lugar da foto: ex. Lula chorando atras das grades, ou dando o DEDO DO MEIO em video, HORIZONTAL (preenche a metade de baixo, 1080x810, cover). hook_fx.py ja aceita .mp4 embaixo (qualquer *dedo*/*chorando*/*grades*/*fogos* .png) e em cima (banco_novo\_dedo\<pessoa>\*.mp4). Video embaixo: salvar como <pessoa>_dedo_NN.mp4 (ou _chorando/_grades) - hook_fx.py JA le .mp4 embaixo (17/11). O video de CIMA deve ter "hero" no nome (<pessoa>_hero_<acao>_NN.mp4).
- Efeito de introducao (linhas de velocidade + zoomblur nos 0,4 s, pulo de entrada, fogos por cima, saida deslizando): JA existe no hook_fx.py.
- AVISAR o Frente quando entregar fotos/videos novos (relatorio de 3 linhas) para eu conferir rosto e ligar no gancho.
