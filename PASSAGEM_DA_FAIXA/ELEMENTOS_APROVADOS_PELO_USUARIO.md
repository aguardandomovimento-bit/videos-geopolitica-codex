# ELEMENTOS VISUAIS E PRATICAS APROVADAS PELO USUARIO (22/11) — TODO CODE DEVE USAR E MELHORAR
Fonte: elogios do usuario aos videos real414, 416, 418, 415 ("melhor ja feito"), 401 ("excelente") e 402 ("mais uma obra-prima; nenhum erro grave; registrar como o melhor video ja feito por um Code"). Cada item diz ONDE esta no codigo (`ferramentas\montar_janela.py`) para outros Codes reaproveitarem.

## DESTAQUE MAXIMO
**TARJA NOME + CARGO deslizando sobre o take** (real402, print do usuario `REFERENCIA_VISUAL_real402_tarja_nome_cargo.png`): "um dos melhores elementos visuais ja inseridos no video ate hoje, eu adorei".
- Funcao `tarja_png(i, nome_k)` + dicts `NOMEP` (nome em caixa alta) e `CARGOS`; 4 por video em `LT_SLOTS` (quantis 0,12/0,40/0,66/0,90 dos segmentos de pessoa que nao tem cutout); nome vem do PREFIXO do arquivo do take; entra deslizando em 0,35 s, fica, sai deslizando 0,45 s antes do fim do segmento; fundo escuro + borda e faixa lateral na cor de ACENTO da conta, nome em branco 54 px, cargo 32 px; posicao y = CY+CH-300 (acima da legenda).
- Para pessoa nova: acrescentar em NOMEP e CARGOS (ex.: alckmin, luis_felipe).

## OUTROS ELEMENTOS APROVADOS
1. **Polaroid/post-it flutuante** ("bacana"): `polaroid_png`, `PL_SLOTS` (2 por video); foto da pessoa em moldura na cor de acento, inclinada, entra pela direita, flutua (seno) e sai.
2. **Cor do chip AO VIVO** (vermelho 220,30,40) = cor de referencia ("excelente"): as demais cores do layout devem ser fortes/saturadas como ela (nada pastel, branco ou transparente).
3. **Layout base do real419** ("perfeito"): cabecalho + data + AO VIVO, cantos, barra de progresso, chip, ticker, EM FOCO, equalizador, brilho nas margens, hexagonos, pilulas #PALAVRA-CHAVE, marca circular a esquerda. Template por conta em `janela_contas.json` (14 contas).
4. **Seta grossa e solida** entrando 10 s antes do fim, em y=975 (linha do "seguir"), com contorno branco (`arrow.png`).
5. **Transicoes todas diferentes** (xfade, lista SAFE de 42, sem repetir no video) — regra forte.
6. **Capa no 0 s** (manchete embaixo, 0,6 s, sai deslizando) + **punch-in suave** + **cutout gigante com rosto** cruzando; **so 1 cutout** na timeline.
7. **Animacoes 2D de palavra-chave** em 6 estilos (aneis, barras, radar, faixa, burst, grade), sem repetir no video, texto em faixa ou sombra.
8. **B-roll sincronizado com a fala** (so quando a palavra casa) + fotos sempre com zoom/pan; rateio probabilistico pela transcricao (~70% pessoas).
9. **Take inicial com rosto inteiro** (crop centrado no rosto com YuNet; auditoria dedicada).
10. **Legenda por conta** (fonte/cor/contorno/caixa/grupo) e **marca d'agua circular** (cor de acento + anel branco + nome).
11. **Audio cortado em fim de ideia** (62-64,8 s) com fade curto; sem trilha propria.

## LIBERDADE PARA TESTAR NOVOS ELEMENTOS (usuario 22/11)
"Ideias como essa voce pode testar sempre; se quiser testar novas no proximo video esta liberado; se eu gostar vou te avisar."
- Regra: pode inserir NOVOS elementos visuais/ideias em qualquer video novo (1 a 2 por video, pontuais, sem cobrir rosto, legenda, marca d'agua ou texto; sem quebrar as regras do modelo). Registrar o experimento em `PASSAGEM_DA_FAIXA\EXPERIMENTOS_VISUAIS.md` (data, video, o que foi, onde esta no codigo) e esperar o veredito do usuario; se aprovado, vira item desta lista (com a funcao no script).
- Ideias na fila (nao testadas): contador de valor Remotion (dolar/prazo/pena); cartao de citacao da fala; linha do tempo de data; selo EXCLUSIVO/URGENTE animado; barra de reacao/enquete "VOCE CONCORDA?"; mini-mapa com pino (cidade/estado); contador de dias; "VS" entre duas pessoas; selo de fonte ("segundo ...") sem citar fonte na narracao; zoom-in dirigido num detalhe do take; bandeira/partido ao lado do nome na tarja.
- O usuario avisa a aprovacao; NAO assumir aprovado sem o aviso.

## COMO OS OUTROS CODES DEVEM USAR ISTO
Ler este arquivo + `MELHOR_VIDEO_REAL415_22-11.md` (receita/licoes) + `MELHOR_VIDEO_REAL402_22-11.md` + `TEMPLATES_POR_CONTA_22-11.md` antes de montar. Montar com `montar_janela.py` (modelo congelado real402 em `PASSAGEM_DA_FAIXA\montar_janela_MELHOR_real402_22-11.py`).

## AJUSTES DO USUARIO (22/11 noite, patch_v20) — video do Nikolas (real400) "otimo, sem ajuste"
- **POLAROID nunca sobre o rosto**: antes ficava sempre no canto superior direito e as vezes cobria o rosto. Agora o script mede o rosto do take (YuNet, em coordenadas do cartao) e escolhe entre 6 posicoes (sup-esq, sup-dir, meio-esq, meio-dir, inf-esq, inf-dir) a de MENOR sobreposicao; se ainda tocar o rosto, encolhe o polaroid (1,0 -> 0,8 -> 0,65 -> 0,5) ate sobreposicao ZERO. Log: "polaroid <slot> <posicao> escala <x> sobreposicao com rosto 0".
- **CUTOUT SEMPRE 100% SOLIDO**: o aspecto "semi-solido" vinha do RGB do rembg (escurecido/blendado onde o alfa era parcial). Agora a cor vem do QUADRO ORIGINAL + alfa 0/255 (mascara erodida 5 px, sem franja). Vale para o cutout em movimento e para o gigante da abertura. Verificado em quadros.
