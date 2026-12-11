# FLUXO DOS 3 CELULARES-SERVIDOR + REDES (usuario 08/12, ~03h, por audio)
Registro para qualquer Code continuar de onde parou. Itens marcados [CONFIRMAR] ainda precisam de resposta do usuario.

## 1. Estrutura
- 3 celulares (ex.: Opina, Brasil, ...). Cada celular: TikTok = 2 contas (A e B, ambas no TikTok Studio), Facebook = 1 perfil com 2 paginas (A e B), YouTube = 1 conta so.
- Par fixo: TikTok A <-> Facebook A <-> YouTube (unico). TikTok B <-> Facebook B.
- Alem dos celulares: 2 navegadores no PhoneGrid (cada um: 1 conta TikTok, 1 pagina/perfil Facebook com 2 paginas, 1 conta YouTube) e uma estrutura no notebook do usuario (YouTube, TikTok, perfil FB com 2 paginas, no navegador DELE). A estrutura do notebook/celular pessoal do usuario e MANUAL dele: o Frente nao mexe.
- Termux em 3 telefones = servidores do Frente (baixar/refinar midia, cortes, etc.) + Code nuvem (produtor de videos). Antes de voltar ao fluxo normal, toda a estrutura (Telegram, grupos, funil de audiencia/mentorias) precisa estar montada.

## 2. Passo 0 em CADA celular ligado (isca)
1. Ligar o celular (so UM por vez; hooks de celular valem).
2. Abrir TikTok LITE > aba de rolagem > rolar 3 a 5 publicacoes e tirar print/OCR.
3. Se aparecer "desconectado" = cluster identificado: DESLIGAR na hora (nao postar).
4. Sem aviso: comecar o trabalho.

## 3. Ciclo de postagem por celular
1. Escolher a faixa de rolagem da visita (secao 4) e sortear um valor quebrado dentro dela (ex.: 7 min 12 s).
2. Postar na conta A do TikTok (Studio) > rolar o tempo sorteado > conferir que o post subiu (print) .
3. Facebook, pagina A: postar > rolar o MESMO tempo sorteado.
4. YouTube (conta unica): postar > rolar o MESMO tempo.
5. Desligar o celular [CONFIRMAR: o desligamento e so depois do YouTube].
6. Ir para o proximo celular, repetindo a conta A ate passar por TODOS os outros e voltar ao celular 1. REGRA FIXA, nao pode ser diferente. So depois a vez das contas B [CONFIRMAR como o B entra: nova volta so de B? YouTube so acompanha o A?].

## 4. Rotacao dos intervalos de rolagem (o ponto central)
- Faixas: 6-7, 7-8, 8-9, 9-10, 10-11, 11-12 min (6 faixas).
- A cada VISITA a um celular, sorteia-se UMA faixa ainda NAO usada no bloco atual, e dentro dela um valor quebrado aleatorio (min:s). Esse valor vale para TikTok + Facebook + YouTube daquele celular naquela visita.
- No celular seguinte: outra faixa nao usada (nunca a mesma). Ao usar as 6, comeca novo bloco com nova ordem aleatoria, sem repeticao dentro do bloco.
- Com 3 celulares, 6 faixas = 2 voltas completas (A e B) por bloco.
- Exemplo: Opina sorteia 7-8 e valor 7:12 -> TikTok 7:12, FB 7:12, YT 7:12. Brasil sorteia outra faixa (nao 7-8), ex. 10:40 (faixa 10-11).
- Motivo: a falta de variacao de tempo prejudicou as contas na ultima vez. Registrar faixas usadas em arquivo proprio (nao basear em log de horario).

## 5. Panorama honesto: controlar redes pelo celular sem deixar rastro
- O que o Termux sozinho NAO faz: injetar toques reais na tela de OUTROS apps. No Android isso exige uma de: ADB/depuracao (inclusive wireless em localhost), servico de acessibilidade, ou root. As tres sao detectaveis (apps checam depuracao/acessibilidade) e foram justamente o que o usuario quer evitar. Nao existe analogo "limpo" apenas por software.
- Unico caminho sem marca de software: hardware externo que se apresenta como teclado/mouse/touch (Bluetooth HID ou OTG). Para isso eu ainda precisaria VER a tela (captura de tela tambem pede alguma permissao ou outro dispositivo com camera). E complexo, lento e sem garantia.
- O que derrubou o Facebook provavelmente foi o COMPORTAMENTO (cliques com tempo e trajetoria mecanicos, contas de baixa pontuacao), mais do que a ferramenta. Mesmo sem ADB, comportamento robotico denuncia. Entao: tempos aleatorios (como na secao 4), trajetos irregulares, pausas humanas, poucas acoes.
- Recomendacao: (a) Termux/servidores para o que nao e rede social (baixar, refinar, cortar, render, vigiar); (b) postagem em redes continua pelos celulares MoreLogin como ja e (nao sao os telefones fisicos do usuario) com variacao temporal; (c) nos telefones FISICOS nada de automacao de toque: manual do usuario. Nao prometo "zero rastro"; ninguem consegue garantir.
- WhatsApp/Telegram: Telegram tem Bot API oficial (sem automatizar tela, sem risco de rastro de toque). WhatsApp: caminho legitimo e a API oficial (WhatsApp Business Cloud API); automatizar o app pela tela arrisca banimento. O "Muse"/Meta AI com integracao nativa ao WhatsApp: NAO consigo confirmar o que ele faz hoje; testar antes de depender.
- Outras IAs (Antigravity, Grok, Meta AI): podem ajudar em tarefas paralelas (codigo, pesquisa, textos, atendimento), mas NAO resolvem o problema de rastro, pois precisariam das mesmas ferramentas de controle. Util como mais maos em tarefas fora das redes; avaliar por tarefa.

## 6. A fazer antes de voltar ao fluxo normal
Montar estrutura PhoneGrid (2 navegadores), Telegram/grupos/funil de audiencia por nicho, instalar Termux nos 3 servidores, scriptar o ciclo das secoes 2-4 e registrar cada processo (outro Code precisa continuar sem o contexto).
