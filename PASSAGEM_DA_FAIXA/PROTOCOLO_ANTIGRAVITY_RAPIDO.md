# PROTOCOLO ANTIGRAVITY RAPIDO E ECONOMICO (09/12)

Objetivo: cortar ~80% dos tokens e multiplicar a velocidade operacional no Antigravity.

## 1. Zero `read_file` de imagem no fluxo normal
- **Proibido ler prints no chat** durante automacao de celular/GUI (visao consome cota e acumula no historico).
- Use OCR local (~0,2 s, texto puro) via:
  `ferramentas\.venv-whisper\Scripts\python.exe ferramentas\perfil_rapido.py ocr`
- Use `read_file` em PNG **apenas** quando um passo travar ou para prova final de postagem/desligamento exigida por regra.

## 2. Geracao de logos/capas instantanea (<1 s, zero subagente)
- Para logos 1080x1080 e capas 1920x1080 com margem segura, use:
  `ferramentas\.venv-whisper\Scripts\python.exe ferramentas\gera_identidade_pil.py ...`
- Chamar o subagente `image-generator` **somente** para retrato/avatar estilizado ou arte complexa.

## 3. Automacao unificada de celular (`perfil_rapido.py`)
- Comandos prontos (ja isolam desktop `Default`, DPI-aware, `rapidocr` e guarda de erro `erro_tela.png`):
  - `ligar <nome|id>`, `desligar <nome|id>`, `status <nome|id>`
  - `ocr [parte_janela]`, `home`, `abrir <tiktok_studio|tiktok_lite|youtube|instagram|facebook|business>`
  - `upload <arq1> [arq2 ...]`
  - `fb-troca "<Pagina>"`, `fb-foto <perfil|capa> [idx]`, `fb-bio "<texto>"`
  - `ig-foto [idx]`, `ig-bio "<texto>"`
  - `ttk-foto [idx]`, `ttk-bio "<texto>"`, `ttk-lite-foto [idx]`, `yt-foto [idx]`
  - `batch "cmd1:arg1;cmd2:arg1,arg2"` (processo unico: carrega OCR 1 vez e executa tudo em ~10-15 s)

## 4. Integracao Google AI Studio (`gemini_studio.py`)
- `GEMINI_API_KEY=...` no `.env` (chave criada em `aistudio.google.com/apikey`).
- Testar: `ferramentas\.venv-whisper\Scripts\python.exe ferramentas\gemini_studio.py status`
- Texto: `ferramentas\.venv-whisper\Scripts\python.exe ferramentas\gemini_studio.py texto "prompt"`
- Video (`gemini-omni-1.2-flash`): `ferramentas\.venv-whisper\Scripts\python.exe ferramentas\gemini_studio.py video "prompt" --output saida.mp4 --duration 10 --aspect-ratio 9:16`

## 5. Higiene de conversa, modelo e shell
- **1 agente principal + scripts em `ferramentas\`**: nao usar orquestrador multi-agente local (proibido em `HIERARQUIA_DO_FLUXO.md`).
- **Batch unico por missao:** rodar 1 script Python com todo o fluxo e devolver so `OK` ou o erro; evitar comandos ping-pong e **nao** chamar subagente `browser` para checar abas que o usuario ja abriu.
- **Conversas curtas e alerta de compactacao:** abrir `+ New Conversation` por missao ou rodar `/compact` ao fechar cada bloco; o agente deve sugerir `/compact` proativamente a cada ~10 rodadas ou ao concluir um bloco de trabalho.
- **Modelo diario:** usar **Hydrogen** no dia a dia; subir para **Neon** so em arquitetura ou debug pesado.
- **PowerShell `npm`/`npx`:** sempre chamar via `cmd /c "npm ..."` ou `cmd /c "npx.cmd ..."`.
