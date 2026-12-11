"""TRANCA o Codex (usuario 19/11): restaura ~/.codex/config.toml do backup config.toml.bak_19-11_antes_capcut (sem modo total). Rodar DEPOIS do teste do CapCut. Reiniciar a sessao do Codex para valer."""
import os, shutil
d = os.path.expanduser('~/.codex'); shutil.copy(os.path.join(d, 'config.toml.bak_19-11_antes_capcut'), os.path.join(d, 'config.toml')); print('Codex trancado (config original restaurada). Reinicie a sessao dele.')
