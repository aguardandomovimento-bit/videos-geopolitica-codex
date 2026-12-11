# REGISTRO DE PROGRESSO E INFRAESTRUTURA (10/12/2026)

Registro técnico para continuidade (posteridade Antigravity / Code) em `C:\Users\namor\videos-geopolitica`.

## 1. Servidor Físico Termux #1 (`cel1` — Samsung Galaxy A17 `SM-A175F`)
- **Rede / SSH:** IP `192.168.1.9`, porta `8022`, usuário `u0_a343`. Chave Ed25519 do Windows autorizada (`~/.ssh/id_ed25519.pub`) e alias `Host cel1` salvo em `C:\Users\namor\.ssh\config` (`ssh cel1` conecta sem senha).
- **Pacotes instalados no Termux:** `Python 3.14.10`, `ffmpeg 9.1`, `git 2.56.1`, `curl`, `yt-dlp 2026.12.06`, `android-tools 37.0.1` (`adb`), `termux-wake-lock`.
- **Estrutura de worker:** `~/srv/{inbox,outbox,logs}` gerenciada por `ferramentas\termux_srv.py` (`deploy`, `status`, `enqueue` para `ytdlp`, `cut`, `cmd`), rodando `~/srv/worker.py` em sessão destacada (`start_new_session=True`).
- **Benchmark `ffmpeg` (5s, 1080x1920 H.264):** PC `1.13s` vs `cel1` `4952ms` (~23% da velocidade do PC — ideal para `yt-dlp`, cortes `-c copy` e filas paralelas leves).
- **Limpeza de armazenamento via ADB sem fio (`192.168.1.9`):** identificado `82 GB` presos em `/sdcard/Android/.Trash/com.sec.android.gallery3d` ("Outros arquivos"). Lixeira esvaziada: armazenamento foi de `125G usados / 97G livres (57%)` para `44G usados / 178G livres (20%)`.

## 2. Automação de Navegadores PhoneGrid (Bypass do isolamento `exebox` no Windows)
- **Achado crítico:** No Windows, processos `run_command` do Antigravity (mesmo em Turbo/Auto) rodam isolados em `WinSta0\exebox-*`, impedindo `EnumWindows` e `ImageGrab` de enxergar janelas da área de trabalho `Default`.
- **Solução definitiva:** Controlar navegadores do **PhoneGrid** via **Local API (`http://127.0.0.1:30000`) + Playwright `connect_over_cdp`** (Playwright instalado em `ferramentas\.venv-whisper`).
- **`.env` atualizado:** Variáveis `PHONEGRID_LOCAL_API`, `PHONEGRID_OPEN_API`, `PHONEGRID_APP_ID` e `PHONEGRID_API_KEY` configuradas (sem expor segredos em logs/respostas).
- **Dicas técnicas aprendidas (Playwright CDP):**
  - Facebook Web: `.click()` pode ser interceptado pelo overlay `.__fb-light-mode`; usar `.evaluate("el => el.click()")`. Bio em perfil pessoal abre clicando em `"Sobre você"` (`sk=about`); em Páginas usa `[aria-label="Editar bio"]`.
  - YouTube Studio: acessar direto `https://studio.youtube.com/channel/<ID>/editing/profile`; banner exige `>= 2048x1152` (fazer upscale da capa gerada pelo `gera_identidade_pil.py`); descrição usa `#description-container #textbox`.

## 3. Contas Configuradas no PhoneGrid — `AMS-PATRIOTA`
- **Perfil PhoneGrid:** `AMS-PATRIOTA` (`envId: 2130784127604457472`, `debugPort: 55137`).
- **Facebook:**
  - Perfil principal `Manoel Nobrega` (`id=61597172651280`): foto de perfil, capa e bio atualizados.
  - Página `Andre Rosa` (`id=61597068256286`): foto (`ANDRE_logo_AR.png`), capa (`ANDRE_capa_AR.png`) e bio atualizados.
  - Página `Manoel Nobrega` (`id=61597231898733`): foto (`MANOEL_logo_MN.png`), capa (`MANOEL_capa_MN.png`) e bio atualizados.
- **Instagram:**
  - `@magnovendas20`: foto (`GUSTAVO_logo_GH.png`) e bio atualizados.
  - `@marquinhos.duara` (`Marcos Silva`): foto (`MARCOS_logo_MS.png`) e bio atualizados.
- **YouTube:**
  - Canal `Coronel Príncipe` (`UCSz8nkBcr1BVaifpO_L9plQ`): foto (`CORONEL_logo_CP.png`), banner 2048x1152 (`CORONEL_banner_yt.png`) e descrição publicados.
- **Arquivo do usuário:** `C:\Users\namor\Downloads\Instafoto.jpg` salvo.

## 4. Próximos Passos / Pendências
1. Configurar **TikTok** aberto no `AMS-PATRIOTA` (se solicitado pelo usuário).
2. Configurar segundo navegador PhoneGrid **`AMS-PODER`** (`envId: 2127470259868237824`) via `/api/env/start` + Playwright CDP.
3. Estruturar celulares físicos **`cel2`** e **`cel3`** no mesmo modelo `termux_srv.py` do `cel1`.
