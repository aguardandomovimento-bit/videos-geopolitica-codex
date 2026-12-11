r"""(usuario 25/11 21:16) REGISTRO OBRIGATORIO ao abrir/ver um celular ligado: grava a sessao (perfil, hora, post em andamento) em extrair\_trabalho\SESSAO_CELULAR.json. Enquanto a sessao existir e o celular estiver ligado, o hook PreToolUse exige conferencia de TELA (prova_print conf) a cada 35 s. Uso: python ferramentas\registra_celular.py   (autodetecta perfil ligado + ultimo post)"""
import os, sys, json, time, glob
R = r'C:\Users\namor\videos-geopolitica'; os.chdir(R); sys.path.insert(0, R + r'\ferramentas'); import hooklib as H
on = H.ligados()
if not on: print('nenhum celular ligado pela API'); sys.exit(0)
lg = sorted(glob.glob('extrair/_trabalho/plano_um_real*.log'), key=os.path.getmtime)
ult = open(lg[-1], encoding='utf-8', errors='ignore').read().splitlines()[-1][:150] if lg else ''
json.dump({'perfis': on, 't0': time.time(), 'hora': H.hora(), 'post': os.path.basename(lg[-1]) if lg else '', 'ult': ult}, open('extrair/_trabalho/SESSAO_CELULAR.json', 'w', encoding='utf-8'), ensure_ascii=False)
try:
    import celular_ligado as c; c.marca()
except Exception: pass
print('SESSAO REGISTRADA', on, H.hora(), '- conferir a tela (prova_print conf + Read) a cada 30 s ate desligar')
