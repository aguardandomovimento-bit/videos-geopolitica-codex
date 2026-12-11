# Fluxo Completo do Usuário (11/12)

> Registrado em tempo real conforme áudios enviados pelo usuário.

## Parte 1 — Estrutura de Contas e Distribuição de Vídeos
- **Meta futura (MoreLogin):** 20 contas monetizadas nos **10 celulares virtuais** do MoreLogin.
  - Por celular virtual: **2 contas TikTok (A e B)** + **2 páginas Facebook (A e B)** + **1 canal YouTube**.
  - **Regra de espelhamento (tudo vídeo curto / Short):**
    - Vídeo do **TikTok A** → mesmo vídeo postado na **Página Facebook A**.
    - Vídeo do **TikTok B** → mesmo vídeo postado na **Página Facebook B**.
    - **Ambos (A e B)** → postados no **canal do YouTube** do mesmo celular virtual (ex.: 2 vídeos/dia por TikTok = 4 Shorts/dia no YouTube).
- **PhoneGrid (2 navegadores):** cada navegador possui 1 conta TikTok, 1 conta YouTube e 1 conta Facebook com 2 páginas.
- **Navegador local do PC (Edge):** 1 conta TikTok, 1 Facebook e 1 YouTube.
- **Celular físico do usuário (operação externa):** administrado por fora pelo usuário, mas também será abastecido pela produção com vídeos dark de política no mesmo estilo.

## Parte 2 — Intervalos, Proteção de IP/Datacenter e Teste Canário (TikTok Lite)
- **Intervalos de segurança:**
  - Intervalo geral entre operações: **30 minutos**.
  - Mesmo celular virtual / mesmo IP (TikTok A e TikTok B): após postar no **TikTok A**, aguardar **pelo menos 1 hora** antes de postar no **TikTok B** do mesmo celular.
  - Motivo: proxies ISP compartilharem mesma infraestrutura de datacenter; comportamento atípico ou intervalo curto pode flagar e derrubar a **cadeia inteira** (como ocorreu com *Patriota*, *Poder* e *Nando Nobre*).
- **Protocolo obrigatório antes das postagens (Canário no TikTok Lite):**
  - Como o TikTok aplica a *flag* antes e a queda acontece ao entrar/interagir, **sempre** abrir primeiro a conta reserva no **TikTok Lite** e rolar o feed por **~20 segundos** para testar se a infraestrutura está limpa.
  - Se ficar normal: tirar print e prosseguir com as postagens. Se cair/desconectar: **abortar antes de entrar nas contas principais/monetizadas**.
- **Anticruzamento visual:** manter layout exclusivo por conta (`janela_contas.json`), pois o TikTok cruza vídeo, áudio e estilo.

## Parte 3 — Legendas, Hashtags (Anticluster) e Rolagem Quebrada
- **Revisão obrigatória de lote pelo usuário:** ao produzir um bloco (ex.: 20 vídeos), enviar ao usuário a lista com **tema + legenda + hashtags** de cada vídeo para revisão/seleção antes de postar.
- **Legendas:** usar **legendas genéricas sem palavras sensíveis**, mas **sem repetir** a mesma legenda entre vídeos.
- **Hashtags:** evitar repetir sempre o mesmo pool fixo; variar de acordo com o tema específico de cada vídeo para não gerar *fingerprint* e agrupar contas no mesmo cluster (cuidado redobrado pois o proxy ISP de datacenter é fraco).
- **Rolagem pós-postagem (6 a 12 min):** ao postar numa conta TikTok, rolar o feed entre **6 e 12 minutos**, sorteando uma faixa (6–7, 7–8, 8–9, 9–10, 10–11, 11–12) com **segundos quebrados** (ex.: `6m12s`, `6m59s`), evitando repetir o mesmo padrão entre celulares *(continua no próximo áudio)*.

## Parte 4 — Sequência por Celular Virtual e Regra do Bloco de Rolagem (6–12 min)
- **Sequência obrigatória em cada abertura de celular virtual (ciclo A ou B):**
  1. **TikTok (A ou B):** postar + rolar na faixa sorteada (ex.: `6m01s`).
  2. **Página Facebook correspondente (A ou B):** postar o mesmo vídeo + rolar em outra faixa (ex.: `7m02s`).
  3. **YouTube:** postar o mesmo vídeo (Short) + rolar em outra faixa (ex.: `8m04s`).
  4. **Desligar o celular virtual** ao finalizar as 3 redes.
- **Regra anti-repetição do bloco (`6–7`, `7–8`, `8–9`, `9–10`, `10–11`, `11–12`):**
  - Não repetir nenhuma das 6 faixas antes de esgotar o bloco (ex.: Celular 1 usa `6–7`, `7–8`, `8–9`; Celular 2 usa `9–10`, `10–11`, `11–12`; só depois reinicia o bloco).
  - Mesmo nas menores faixas (`6 + 7 + 8 = 21 min` só de rolagem + upload/legenda/hashtag), cada celular consome **~30 minutos**, impedindo rajadas rápidas de postagem no mesmo IP/datacenter.

## Parte 5 — Plano de Contingência / Trava de Bandeira Vermelha (Circuit Breaker)
- **Contexto do risco:** proxies ISP compartilham datacenter/geolocalização e têm baixa confiança nas Big Techs; se um datacenter for flagado, pode contaminar o bloco inteiro.
- **Trava obrigatória (Hook de parada total):**
  - Se ao entrar no **TikTok Lite** (~20s de feed) a conta for **desconectada / deslogada / flagada**, considerar **BANDEIRA VERMELHA**.
  - **Paralisar 100% da operação de postagem imediatamente** (não entrar em nenhuma outra conta, nem monetizada nem reserva), registrar/avisar e **aguardar o usuário** assumir a verificação dos demais TikToks Lite para salvar as contas.

## Parte 6 — Blocos (Manhã/Tarde/Noite), Diferenciação Profunda de Fingerprint e Economia de Tokens
- **Blocos e âncora de horário:** operação dividida em blocos (**Manhã, Tarde e Noite**) ancorados no **horário de Brasília**, sem rajadas curtas (nunca postar a cada 12–15 min em sequência).
- **Diferenciação real de fingerprint (além da "capinha"):**
  - Não basta mudar apenas a cor/fundo da conta; variar de vídeo para vídeo: **colorização/filtros**, posição/movimento/entrada do **cutout**, estilos de **animação**, ritmo de cortes, layout/enquadramento, estilo de **legenda**, além de **legendas genéricas únicas** e **hashtags diferenciadas por tema**.
- **Eficiência e cota semanal de tokens:** na operação contínua (blocos de 12h durante os 7 dias da cota), rodar **via scripts Python/agendamento com supervisão enxuta**, evitando gasto excessivo de tokens por vídeo.

## Parte 7 — Regra 1:1 do Banco e Diluição / Hibernação Econômica (12h)
- **Qualidade e limpeza do banco (Regra 1 por 1):**
  - Nunca extrair dezenas de takes do mesmo vídeo (evita *slop* repetitivo); extrair no máximo **2 a 4 takes** por vídeo fonte (YouTube/Instagram).
  - **Troca 1:1:** cada take bom novo adicionado substitui 1 take ruim descartado (`para_lixo.py`/`gari.py`).
- **Diluição ao longo das 12 horas:**
  - Proibido concentrar postagens em rajada (ex.: 20 vídeos das 5h às 8h). Diluir os envios espaçadamente entre **manhã, tarde e noite**.
- **Hibernação econômica entre ciclos:** nos intervalos entre postagens, executar apenas manutenção leve via script (ou aguardar em hibernação/`schedule`) para não queimar a cota de tokens *(continua no próximo áudio)*.

## Parte 8 — Autonomia Contínua (10h–24h), Relatórios Leves e Divisão PC × Celulares
- **Execução autônoma em blocos longos (10h, 12h, 15h, 20h, até 24h):** fluxo determinístico via scripts ("se A → faz B"), exigindo mínima intervenção humana — só parar/chamar em caso de falha ou Bandeira Vermelha.
- **Relatórios econômicos:** enviar apenas feedback enxuto de marco/fim de bloco (em bloco de notas / log local ou grupo separado no WhatsApp pelo celular), evitando relatórios longos no chat para poupar tokens.
- **Divisão de carga PC × 3 Celulares:**
  - **PC:** fica dedicado a **postar** (MoreLogin, PhoneGrid e Edge já consomem bastante RAM/CPU/GPU), evitando renderizar vídeos comuns no PC durante as postagens para não travar nem superaquecer.
  - **3 Celulares (Termux):** funcionam como extensão contínua de **produção/renderização** (inclusive de madrugada e em paralelo às postagens), deixando o PC apenas para vídeos especiais quando necessário.

## Parte 9 — Panorama Pós-Reestruturação e Política de Custo
- **Panorama ativo:** **20 contas nos celulares virtuais (MoreLogin)** + **contas no PhoneGrid** + **contas no navegador local (Edge)** + **abastecimento do celular físico do usuário**.
- **Substituição da nuvem pelos celulares:** não depender mais de nuvem paralela para renderização — os **3 celulares físicos** assumem essa produção.
- **Economia de subagentes e tokens:** evitar subagentes desnecessários e raciocínio repetitivo em loop; manter o fluxo apoiado em scripts locais para fechar os blocos da semana dentro da cota.

## Parte 10 — Volume Diário de Produção e Encaixe do PhoneGrid
- **Volume diário estimado:**
  - **20 contas no MoreLogin:** 20 vídeos por rodada; com meta de **2 a 3 vídeos/dia por conta**, são **40 a 60 vídeos/dia** apenas nos celulares virtuais, **mais** os vídeos de **PhoneGrid**, **navegador local** e **celular físico**.
- **Encaixe nos intervalos:**
  - Como cada celular virtual respeita o ciclo de ~30–40 min (TikTok + Facebook + YouTube + rolagem), as postagens do **PhoneGrid** e do **navegador local** entram nos intervalos entre um celular virtual e outro *(continua no próximo áudio)*.

## Parte 11 — Celular Físico e Novo Formato Humanizado (Rosto do Usuário em Círculo)
- **Celular físico do usuário:** abastecer com **3 a 4 vídeos/dia** (para TikTok + Facebook dele; há também uma página em inglês a definir).
- **Testes supervisionados iniciais:** começar validando aos poucos no MoreLogin e PhoneGrid, mantendo tudo documentado na máquina para continuidade entre agentes.
- **Novo formato (vídeos gravados pelo usuário com roteiro nosso):**
  - Além dos vídeos baseados em **áudios virais** (lista de contas da máquina), haverá **gravações próprias do usuário** seguindo roteiro/enredo gerado por nós.
  - **Visual:** mantém o padrão JANELA (personagens, cutouts, B-rolls, fotos, animações), inserindo o **vídeo do rosto do usuário em um círculo organizado** (estilo avatar/âncora de jornal), gerando áudio original e humanização.

## Parte 12 — Duração por Plataforma (~30s vs +61s), Ganchos, CTAs e Estilos
- **Regra de duração por plataforma (obrigatória):**
  - **TikTok monetizado:** vídeo **longo (`> 61s`, ~62–64s)** — vídeo longo fica **exclusivamente no TikTok**.
  - **TikTok pré-monetização:** vídeo **curtinho (`~30s`)** para ganhar seguidores rápido.
  - **Facebook e YouTube Shorts:** **SEMPRE ~30 segundos** para maximizar views; se a matriz do TikTok for longa (`> 61s`), **recortar para ~30s** antes de postar no Facebook e no YouTube.
- **Diferenciação de estilos e roteiro:**
  - Além do **Dark com áudio viral** e do **Humanizado (rosto em círculo)**, usar **roteiros sensacionalistas** na linha editorial de direita (esperança, contra o antagonista, enaltecimento da causa).
  - **Gancho + entonação:** abrir com frases de impacto + macetes de alongamento/exclamação na voz do CapCut/narrador para dar ênfase, + gatilho de curiosidade.
  - **CTA estilizado (nunca genérico/batido):** evitar *"curta, comente e compartilhe"*; usar variações naturais (*"Está gostando? Deixa seu joinha"*, *"O que você acha de tudo isso?"*) + **setinha nos últimos 10s**.
  - **Custo de voz:** ElevenLabs não compensa financeiramente *(continua no próximo áudio)*.

## Parte 13 — Dobradinha com Codex/CapCut (Voz IA + Música sem ElevenLabs)
- **Fluxo de geração de voz IA gratuita via CapCut:**
  1. Geramos o roteiro completo (gancho forte, gatilhos, tema em alta, CTA estilizado) + escolha da voz (ex.: Adam, Bill, Dave).
  2. Enviamos para o **Codex** operar no **CapCut da máquina**: coloca um take de 2s na timeline + o texto na voz IA do CapCut (+ música da biblioteca do CapCut quando aplicável) e exporta.
  3. Extraímos o áudio desse export e montamos o vídeo final no padrão JANELA (nos celulares ou PC).
- **Regra de copyright de música (CapCut/ByteDance):** manter áudio com música apenas em vídeos **abaixo de 1 minuto** (ex.: curtinhos de ~30s no YouTube Shorts/Facebook).
- ## Parte 14 — Gravações do Usuário (Bolinha) e Novos Estilos de Edição (Anticluster)
- **Pipeline com gravação própria do usuário:**
  1. Nós enviamos **~5 temas/roteiros** para o usuário gravar (~1 min, com entonação forte e gestos).
  2. Usamos **apenas a voz do usuário** (ou música só se definida), inserindo o rosto dele em **círculo/bolinha** sobre a edição rica (personagens, cutouts, fotos, B-rolls, animações).
  3. Foco inicial: testar nas **contas em pré-monetização** para acelerar crescimento e monetização.
- **Novos estilos planejados (evitar mesmo fingerprint em todas as contas):**
  - Desenvolver estilos distintos por conta/grupo além do JANELA atual: **documentário**, **"E se..." (mapas geopolíticos)**, **GPS**, **desenho / stick** (conforme registros já salvos na máquina).

## Parte 15 — Separação por Maturidade de Conta e As 3 Linhas de Produção
- **Contas já monetizadas** (TikTok do celular físico, página FB monetizada e contas monetizadas do MoreLogin): permanecem no **Dark tradicional** (que já funciona e monetiza).
- **Contas em pré-monetização (foco em ~30s para TikTok/FB/YT):** combinar 3 linhas (com proporção exata a definir juntos ao final):
  1. **Dark com áudio viral** (reaproveitamento da lista de contas).
  2. **Gravação do usuário em bolinha** (roteiro escrito por nós no Bloco de Notas do PC para o usuário gravar lendo; a decidir entre rosto aberto ou personagem mascarado/óculos escuros).
  3. **Voz IA + música via Codex/CapCut** (ex.: voz do Adam + biblioteca de música CapCut para vídeos < 1 min).

## Parte 16 — Vertical de Segurança Pública, Canal no Telegram (Bot) e Mapas (Google My Maps)
- **Nova vertical (Segurança Pública / Comunidades RJ e Brasil):** conteúdo jornalístico e analítico sério (sem distorção pró-facção), com visão de futuro para monetização (análises/lives, comunidade e futuro jogo de estratégia).
- **Canal no Telegram via Bot:** automação para monitorar fontes oficiais (ex.: X da PMERJ e mídia), reescrever com qualidade jornalística (não copiar/colar seco) e publicar via **Telegram Bot API**.
- **Uso dos mapas do Google My Maps nos vídeos:** transformar mapas detalhados de áreas (RJ e outros estados) — via exportação KML/KMZ ou captura em alta resolução + animação de zoom/pan/setas/destaques — em base visual e B-rolls para os vídeos dessa vertical.

## Parte 17 — Mapas em 3D (Gmail `Amorosos Poemas`) e Ecossistema WhatsApp/Telegram/YouTube
- **Fonte dos mapas:** conta Google **`Amorosos Poemas`** (camadas integradas ao Google Maps / My Maps com regiões do RJ, ex.: Complexo de Israel, Cinco Bocas, Quitungo, Aporé, Praça Seca).
- **Evolução desejada (substituir gravação de tela manual):**
  - Exportar/ler as regiões desse mapa e gerar **animações de mapa em 3D estilo cinema/documentário** (ex.: Remotion / Three.js / mapa 3D vetorial com sobrevoo, destaque de zonas e efeitos), com o vídeo/recorte do usuário narrando inserido direto em `9:16` (Shorts/Reels/TikTok) ou `16:9` (YouTube longo).
- **Canais de comunidade:** estruturar **canal de notícias no Telegram** + **canal no WhatsApp** + **YouTube** para base de comunidade, consultoria, mentoria e produtos futuros.

## Parte 18 — Segmentação de Público, Canais (Telegram/WhatsApp/ManyChat) e YouTube API
- **Segmentação de públicos e verticais:**
  - **Público 1 (45+ / sênior):** **Política Nacional + Geopolítica** (guerra partidária/ideológica nacional e conflitos globais).
  - **Público 2 (14 a 35 anos):** **Segurança Pública / Geopolítica das Facções (RJ e Brasil)** (+ teologia como linha paralela constante).
- **Dúvida estratégica do usuário:** unir tudo em um só funil ou **separar em dois funis/comunidades** (Telegram + grupo/canal de WhatsApp separados por público).
- **Automação de canais e APIs:**
  - Considera usar **ManyChat** para Instagram, WhatsApp e Facebook (integração Meta) e **API do YouTube** na máquina para YouTube.
  - Telegram comandado por Bot automatizado.

## Parte 19 — Política Sem Máscara, Atualização de Contas e Trilha Sonora via Codex/CapCut
- **Política e Geopolítica (sem máscara):** usuário grava de rosto limpo e voz firme sobre temas trazidos por nós; o vídeo do usuário entra em bolinha com o próprio áudio dele.
- **Atualização imediata de `janela_contas.json` (layouts e marcas d'água):**
  - Remover contas caídas (`Nando Nobre`, `Raquel Mantz` e as outras 2 que caíram — conferir registros na máquina).
  - Cadastrar os nomes e layouts exclusivos das **contas novas** (celulares **Patriota** e **Poder**, conferindo os nomes no MoreLogin).
- **Trilha sonora sob demanda via Codex/CapCut:**
  - Pesquisar músicas em alta no CapCut e pedir ao **Codex** para colocar um take mutado na timeline + a música com **duração do vídeo + 2s de folga** em volume baixo (**10, 15 ou 20**), exportar, extrair o áudio e mixar por baixo da gravação (respeitando corte `< 1 min` / ~30s para Facebook/YouTube).

## Parte 20 — Fechamento do Ecossistema (3º Celular, ManyChat × Nós, Funil de Grupos)
- **Pendências de setup:**
  - Configurar o **3º celular Termux (`cel3`)** quando for liberado pela esposa.
  - Criar **grupo no WhatsApp** (público 45+ Política/Geopolítica) e **canal/grupo no Telegram** (público 14–35 Segurança Pública / Mapas).
- **Divisão de responsabilidade por ecossistema:**
  - **ManyChat:** cuida do **WhatsApp** (atendimento em escala nos grupos) e das integrações **Meta (Facebook/Instagram)** na infraestrutura física/PC (sem entrar no MoreLogin).
  - **Nós (scripts locais):** cuidamos do **YouTube** (API v3 / navegador) e da **automação gratuita do Telegram (Bot)**.
## Parte 21 — Correção (Muse), Separação Definitiva de Grupos, Proporção 50/50 e Checklist de Pendências
- **IA da Meta = Muse** (não ManyChat): responsável pelo **WhatsApp** e **Facebook** na operação física.
- **Separação definitiva dos funis:**
  - **WhatsApp:** apenas **Grupo da Terceira Idade (45+ — Política e Geopolítica)**.
  - **Telegram:** apenas **Grupo/Canal de Comunidade (14–35 — Segurança Pública e Mapas)**, gerenciado por nós via Bot.
- **Proporção oficial de produção:**
  - **Canais monetizados:** **100% Dark** (estilo áudio viral atual).
  - **Canais em pré-monetização:** **50% com rosto do usuário (bolinha)** + **50% com roteiro próprio sensacionalista/viral via Codex/CapCut (voz Adam)** *(continua no próximo áudio)*.
- **Hierarquia PC × Celulares para estilos diferentes:**
  - **Celulares (Termux):** estilos mais leves/simples (JANELA e variações).
  - **PC:** estilos pesados (Remotion, mapas 3D complexos).
- **Checklist do que falta:**
  1. Subir o 3º celular Termux (`cel3`).
  2. Criar o grupo no WhatsApp (terceira idade).
  3. Criar o grupo/canal no Telegram (comunidade).
  4. Cadastrar o Bot do Telegram.
  5. Assinar o **Muse** e colocá-lo a par da operação.
  6. Criar o ponto de comunicação direta com o **Codex** na máquina (igual ao Code).
  7. Atualizar `janela_contas.json` (remover contas caídas e cadastrar contas novas de *Patriota* e *Poder*).
  8. Retomar e finalizar o projeto de diferenciação de estilos de vídeo (hierarquia leve no celular × pesado no PC).

## Parte 22 — Missão Imediata e Preparação para Amanhã
- **Funil de captação (cuidado antispam):** após postar vídeos no Facebook, fixar/incluir chamada e link para os grupos de forma variada (evitando repetição idêntica que gere flag de spam).
- **Hierarquia prática:** PC livre (quando não está postando) pode renderizar estilos pesados (Remotion / 3D / mapas); celulares (`cel1`, `cel2`, e amanhã `cel3`) rodam os estilos leves (JANELA + variações).
- **Missão imediata desta noite:**
  1. Localizar a lista de contas TikTok de referência (*Bastidores da Fama*, *Mente Milionária*, *Noca News*, etc.) e o catálogo de estilos do Code na máquina.
  2. Baixar **5 a 6 áudios virais recentes** dessas contas e produzir **5 a 6 vídeos novos** nos celulares (e/ou PC livre) testando estilos/variações diferentes em `I:\Meu Drive\PDA\`.
  3. Deixar prontos os **enredos/roteiros** em Bloco de Notas para o usuário gravar amanhã ao acordar.
- **Regra obrigatória de retrabalho (11/12):** todo vídeo rejeitado pelo usuário **precisa ser refeito até aprovação** (descartar o rejeitado apenas via `para_lixo.py`/`gari.py`, corrigir a causa no script e reentregar). Priorizar execução nos celulares (com tela desligada) sempre que possível.
- **Padrão técnico fixado nos scripts (`cel_janela_v2.py`, `documentario.py`, `linha_tempo.py`):**
  - **Alta sincronia obrigatória:** ancorar cada cena/take/foto/B-roll **diretamente nos timestamps e frases reais da transcrição (`segs.json`)**, baixando fotos reais do assunto no Pixabay (proibido gerar cenas genéricas `#1/#2` ou repetir o mesmo fundo).
  - **Cutout gigante (2–3 por vídeo):** alfa **100% sólido (`0/255`)** aplicado após o resize final, atravessando o vídeo (`lr`, `rl`, `diag`).
  - **Takes novos:** máximo **2 takes por vídeo-fonte** (~17–18 fontes distintas por vídeo de 34 takes), zero looping (`-stream_loop -1` proibido).
  - **Visuais fixos:** setinha sólida (`bloco`) sempre, 2–3 post-its **apenas nas laterais inferiores**, 4–5 animações 2D, e salvar sempre `base_sem_legenda.mp4`.
  - **Áudio sem vinheta final:** sempre cortar os últimos segundos caso o áudio fonte tenha vinheta final do TikTok.
  - **Gráficos ricos:** em `documentario.py`/`linha_tempo.py`, usar **10 a 12 barras/itens** nos gráficos (nunca só 2–3) e manter movimento contínuo (zoom/pan) em **todos** os cartões e fotos (zero elemento estático).
- **Feedback de correção obrigatória (11/12 — tarde):**
  1. **Pool substancial e inédito por vídeo:** nunca reciclar sistematicamente o mesmo pool pequeno entre vídeos; baixar material novo sob demanda (YouTube/Pixabay/IG) específico para cada tema.
  2. **Zero looping:** proibido repetir ou girar os mesmos clipes curtos dentro de um vídeo ou entre vídeos seguidos.
  3. **Post-it / cards longe do rosto:** `SLOTS` fixados apenas nas laterais inferiores (`y >= 1140`), nunca sobre o rosto do personagem.
  4. **Animações completas no tempo certo:** gráficos/listas/barras devem concluir 100% dos elementos até ~55%–65% da duração da cena (sem cortar no meio e sem ficar tempo demais parado).
  5. **Alta sincronia literal:** cada take, foto e B-roll deve ilustrar exatamente o trecho da narração naquele segundo.
  6. **Setinha sólida (`bloco`) automática nos 10s finais:** fixada diretamente no loop de render de `documentario.py` e `linha_tempo.py` (`t >= D - 10.0`) para nunca mais ser esquecida.
  7. **Feedback 11/12 (fim da tarde) — 3 correções permanentes:**
     - **Zero looping/clipes curtos:** `dl_fresh.py` deve baixar trechos de **6s (`*10-16`)** (nunca 3s) para sobrar metragem sem congelar/repetir.
     - **Post-it/cards nos cantos extremos (`w=320`, `y >= 1180`):** encolher `cartao()` para `w=320` e jogar `SLOTS` para as bordas inferiores extremas (`x=20` / `x=720`) para nunca tampar rosto.
     - **Trilha sonora obrigatória nos áudios do Codex:** todo pedido de voz Adam no CapCut deve exigir música de fundo da biblioteca em **volume 12–18%** (ou mixar trilha em `0.15` antes de renderizar).
     - **Setinha sólida apontando para a DIREITA (`→`):** sempre apontar para os botões laterais do TikTok (`y` na altura exata dos botões, **revisar coordenada exata** para não ficar fora de posição), nunca para baixo.
     - **Pool grande + vídeos reais dos personagens + tela cheia de animações:** baixar `25` clipes YouTube (`ytsearch30`, `6s`) + `36` fotos + `10` B-rolls por vídeo, priorizando os personagens citados na narração e mantendo animações 2D ricas preenchendo a tela toda.
     - **Triagem de takes (`filtra_takes.py`) + Hub 2 Codex:** rodar `ferramentas\filtra_takes.py` para descartar clipes escuros/estáticos antes do render; fluxo completo unificado em `CODEX\FLUXO_UNICO_CODEX.md` com dois Codex (`CODEX_1_PRODUCAO.md` e `CODEX_2_CAPCUT_CONTROLE.md`) via `CODEX\PAINEL_CODEX.md`.





