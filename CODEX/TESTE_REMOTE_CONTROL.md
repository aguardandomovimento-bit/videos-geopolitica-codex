# TESTE: reativar o Remote Control do Claude Code pelo Codex (marcado p/ mais tarde, usuario 18/11)
Objetivo: quando o usuario esta na rua e o Remote Control cai, o Codex foca o terminal do notebook e digita o comando de reconexao (o usuario fornece o texto exato; nao fica gravado aqui).
Ferramenta (rodar com powershell -NoProfile -ExecutionPolicy Bypass -File; a politica do sistema bloqueia scripts): ferramentas\teste_remote_control.ps1 (3 passos: -Listar, -Marcador, -Enter). Requisitos: notebook ligado, tela DESBLOQUEADA, janela do terminal visivel.
Etapas do teste (com o usuario presente):
1. -Listar: confirmar que a janela do terminal do Claude Code aparece (titulo/PID).
2. -Marcador: o Codex foca e digita so 'teste-remote-control' (sem Enter); o usuario ve o texto aparecer e apaga.
3. -Enter com o comando real (usuario informa): ver se o Remote Control volta.
4. Medir: tempo do Codex acordar -> comando digitado. Anotar em matuto_teste.log.
Limites conhecidos: tela bloqueada/suspensa = nao funciona; foco roubado pode digitar na janela errada (por isso o titulo e conferido); nunca rodar com o usuario digitando.
Se falhar: alternativas = AutoHotkey, ou deixar o notebook sem bloqueio/sem suspender (Configuracoes de energia) durante a operacao.
