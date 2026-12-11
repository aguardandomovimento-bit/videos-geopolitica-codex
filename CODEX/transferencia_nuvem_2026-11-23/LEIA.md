# Transferência para Codex Nuvem

Este pacote contém os scripts e configurações da montagem atual. Rodar no diretório do projeto. O banco de mídias (`banco_novo`, 65,32 GB), os áudios e os modelos ONNX não estão no ZIP de código e precisam ser enviados por lote conforme cada vídeo.

Na nuvem Linux, adaptar o caminho `C:/Windows/Fonts/arialbd.ttf` em `ferramentas/montar_janela.py` para uma fonte instalada e `animacoes/node_modules/.bin/remotion.cmd` para o executável Linux. Não copiar credenciais, perfis MoreLogin, `codex.env`, `.env`, cookies ou tokens.

Ferramentas já instaladas na sessão Cloud: FFmpeg, Python com numpy/Pillow/OpenCV/faster-whisper e Remotion 4.0.540. Rodar importações e uma renderização curta com mídia de teste antes de processar um vídeo real. Nenhum vídeo é considerado pronto sem verificação de áudio, imagem e duração.
