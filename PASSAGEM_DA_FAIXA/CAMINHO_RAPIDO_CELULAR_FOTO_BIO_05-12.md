# CAMINHO RAPIDO: mexer no celular MoreLogin (foto de perfil, bio, paginas FB) - 05/12
Licao de 05/12 (22:30-23:50): o Code novo levou ~1h20 numa tarefa de ~10 min por nao usar o metodo do antecessor. O usuario reclamou varias vezes ("demora intoleravel"). LEIA ISTO ANTES de tocar no celular.

## >>> 10 MACETES PARA SER RAPIDO (validados 06/12 00:17; usuario: "agora voce fez rapido")
1. Python = ferramentas\.venv-whisper\Scripts\python.exe (nunca pip install).
2. 1 passo = 1 chamada: touch PRINT_AUTORIZADO.txt + _m.clk(x,y) + print + Read. Sem OCR da tela inteira a cada toque.
3. Print SO da janela do celular (bbox = GetWindowRect da 'AMIGO.SECRET...'): coordenada da imagem + canto da janela = clique exato.
4. Print da tela inteira: salvar reduzido em (960,600) -> fator 2 exato nos dois eixos (tela 1920x1200; reduzir p/ 564 de altura errava o y).
5. Pode encadear 2-3 cliques conhecidos numa chamada (ex.: escolher imagem + desmarcar Feed) e conferir com 1 print no fim.
6. Nada de loop/espera automatica (hook SEM DETECTOR); quem confere e o agente pelo print.
7. ChatGPT: colar (Set-Clipboard + Ctrl+V), conferir o texto na caixa, enviar no MESMO processo com SetForegroundWindow + clique no botao; conferir a mensagem no chat (seta v = rolar).
8. Logo do GPT: botao direito > Copiar imagem > grabclipboard. Capa: visualizador > seta baixar > Baixar imagem > Salvar como.
9. Dialogos Abrir/Salvar como: preencher por WM_SETTEXT + BM_CLICK (ferramentas\celular_rapido\abrir.py / salvar2.py), sem depender de foco; dialogo sobrando invisivel rouba cliques -> fechar.
10. Botao do MoreLogin nao responde = coordenada errada ou janela invisivel por cima; nao insistir 3x no mesmo ponto: conferir escala/janelas e assumir na mao.

## 1. METODO CERTO (rapido) = PRINT + READ + CLIQUE FISICO (sem adb)
- Python certo: `ferramentas\.venv-whisper\Scripts\python.exe` (o `python` padrao 3.15 e o `py -3.12` NAO tem numpy/PIL/rapidocr; NAO rodar pip install).
- Helper do antecessor: `extrair\_trabalho\_m.py` -> `_m.clk(x, y, espera)` = clique em COORDENADA FISICA de tela (DPI aware).
- Achar a janela do celular: EnumWindows titulo 'AMIGO.SECRET...' + GetWindowRect (com SetProcessDpiAwareness(2)). Ex. 05/12: (211,279,617,1145).
- Ciclo por passo (1 chamada Bash): `touch extrair\_trabalho\PRINT_AUTORIZADO.txt` -> `_m.clk(L+x, T+y)` -> `ImageGrab.grab(bbox=janela).save('extrair\_trabalho\provas\p1.png')` -> Read do png -> proximo clique com x,y lidos da imagem (somar L,T da janela).
- Usuario AUTORIZOU print e "o caminho mais facil, so nao pode adb" (05/12 23:46).
- NAO fazer: abrir Python novo com OCR da tela inteira a cada toque (10-20 s por passo); `celular.clicar()` espera coordenada de REFERENCIA (soma offset sozinho) - se passar coordenada absoluta erra o alvo.

## 2. LOGO NO CHATGPT (app desktop, conversa "Criar logo e capa")
- Janela titulo 'ChatGPT'. Se abrir em outra conversa (ex.: Codex 'Retomar protocolo...'), ir na barra lateral > Recentes > "Criar logo e capa".
- ENVIAR: maximizar, clicar na caixa "Trabalhe com o ChatGPT" (~1300,935 com janela maximizada), colar o texto via Set-Clipboard + Ctrl+V, CONFERIR por OCR que o texto esta na caixa, e no MESMO processo dar SetForegroundWindow(ChatGPT) + clicar o botao de enviar (~1734,1062) ou Enter real (keybd_event 0x0D). SendKeys com parenteses/+ quebra; Enter de outro processo vai para a janela do celular (ela rouba o foco).
- CONFERIR que o pedido apareceu no chat (botao vira "parar"; seta "v" de rolar para baixo = ha conteudo novo abaixo). Erro cronico de 05/12: dar como enviado sem conferir.
- BAIXAR: botao direito na imagem > "Copiar imagem" > `ImageGrab.grabclipboard().save('C:\Users\namor\Downloads\<NOME>_logo_<INI>.png')` (o "Baixar uma copia" abre "Salvar como" que perde o foco). Miniatura ao lado troca a imagem grande quando o GPT gera 2.
- Cores ja usadas (nao repetir): MC roxo/amarelo, DC azul, SS vinho/laranja, TV verde/amarelo, FC vinho/dourado, CO azul/turquesa, GD verde, RT verde/dourado, MO verde-escuro/dourado, TR preto/vermelho, DF azul-royal/laranja, JM, NM roxo, BF, PM, LV, SB, ND, MF, DT, CM, JS azul-petroleo/ciano, ST bordo/ambar, SF esmeralda/dourado, OJ grafite/cobre, VC floresta/menta, PA ardosia/ambar, MD roxo/magenta, SR vinho/coral, GA royal/ouro, TL azul-marinho/ciano, MC2 floresta/menta.

## 3. UPLOAD PARA O CELULAR (MoreLogin)
- Barra lateral da janela do celular, 3o icone (monitor com setas) = Upload/Download > "Enviar os documentos" > "Upload Local" (a palavra fica a direita na linha) > janela "Abrir": clicar no campo "Nome:" e digitar `"caminho1" "caminho2"` + Enter > "Enviado com sucesso". Vai para Files/Download.
- CUIDADO: o painel de upload fica aberto por cima do ChatGPT; texto digitado com o foco errado ja foi parar no chat do GPT (05/12 mandou o caminho do arquivo como mensagem).

## 4. TIKTOK STUDIO (foto/bio)
- Gerenciar > avatar canto sup. dir. > Configuracoes > Editar Perfil > Alterar Foto > Selecionar da Galeria (1a vez: PERMITIR) > tocar a imagem > Avancar > Proximo > DESMARCAR "Publicar esta foto no Story" (botao vira "Salvar") > Salvar.
- Trocar de conta: Configuracoes > rolar ao fim > Mudar de conta > escolher.
- Conferir foto sem print: cor media do circulo do avatar (cinza saturacao ~2 = sem foto).

## 5. FACEBOOK (perfil + paginas)
- Bio do perfil: perfil > Editar perfil > Apresentacao/"Sobre voce" > digitar (limite 101) > Salvar.
- Trocar para pagina: menu/avatar > seta (chevron) ao lado do nome > escolher pagina.
- Foto da pagina: icone de perfil (aba sup. dir.) > camera no circulo > 1a vez "Permitir acesso" > Permitir > PERMITIR > galeria mostra os logos > tocar o logo > Previa: DESMARCAR "Compartilhar sua atualizacao no Feed" > SALVAR. Leva ~10 s para aparecer.

## 6. ESTADO 05/12 23:50 (celular fala)
- TikTok Studio: Joao Marcelo (foto+bio ok), Marcos Oliveira/marco.costaesilva (bio ja tinha; foto MO colocada).
- FB: perfil Nick Nunes bio 'Carioca, curioso por politica e economia. Cafe, leitura e boas conversas.'; paginas Tales Rocha (TR) e Domingos Fernandes (DF) com foto; capas nao feitas (nao pedido).

## 7. DILEMAS / CONDUTA
- Respostas: 1 linha <=170 caracteres (hook BREVIDADE). Usuario impaciente com espera: nada de loops de espera longos; dizer o estado em 1 linha.
- "Assume esse agora" = o celular ligado na tela; perguntar so se nao der para ver.
- Recusado pelo usuario (05/12): automatizar em script novo o que o Code fazia na mao (ex.: gpt_logo.py). Fazer na mao com o metodo acima.
- Duvida = procurar na maquina ANTES (scripts recentes em extrair\_trabalho, LEIA_PRIMEIRO, PASSO_A_PASSO_CRIAR_PAGINA_FACEBOOK_30-11.md).
- (06/12) HOOK SEM DETECTOR: esperar o GPT = 1 print a cada ~15 s e decidir. Escrever scripts avulsos com Write.
- (06/12 00:17) FEITO fala: capas TALES_capa (preto/vermelho) e DOMINGOS_capa (azul/laranja) nas paginas. LICOES: (a) print da TELA INTEIRA reduzido p/ 960 de largura: a tela e 1920x1200, entao y real = y_print x 1200/altura_print (NAO x2) -> salvar reduzido em (960,600) p/ fator 2 exato; print so da janela do celular (bbox) = coordenadas reais; (b) 'Salvar como'/'Abrir' sobrando fica invisivel e rouba cliques: listar janelas e fechar (WM_CLOSE); (c) preencher 'Salvar como'/'Abrir' sem foco: WM_SETTEXT no Edit do ComboBox + BM_CLICK no botao (scratchpad salvar2.py/abrir.py); (d) capa do GPT: visualizador > botao baixar (seta) > 'Baixar imagem' > Salvar como. Copiar imagem nao funciona para capa.
- Helpers copiados para ferramentas\celular_rapido\ (salvar2.py, abrir.py, gpt2.py).
- (08/12 Antigravity) 3 macetes para nao travar nem demorar: (1) `celular.ligar(celular.PERFIS['nome'])` exige o ID numerico do perfil, nunca o nome; (2) o terminal do Antigravity roda em desktop isolado (`exebox-...`), entao TODO script de print/EnumWindows/clique precisa chamar `u.SetThreadDesktop(u.OpenInputDesktop(0,False,0x01FF))` antes; (3) logos podem ser geradas direto pelo subagente `image-generator` e convertidas para PNG em `Downloads\` sem abrir ChatGPT. Feito `bolso` Studio `nicknuajor8` (`Jonas Silva`): `JONAS_logo_JS.png` + bio registrada em `REGRAS_PERMANENTES`.
