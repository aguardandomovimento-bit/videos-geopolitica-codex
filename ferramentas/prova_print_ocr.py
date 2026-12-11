"""(26/11 usuario: nao mostrar imagens) Tira o print de conferencia e imprime so o TEXTO (OCR) da tela; marca a conferencia. Uso no lugar de prova_print.py conf + Read.
(27/11) Outra janela (ex.: ChatGPT do usuario) cobria o celular e o OCR lia a janela errada: agora traz a janela do celular (AMIGO.SECRET*) para a frente e faz o OCR SO da janela do celular."""
import os, sys, subprocess, time, ctypes
R = r'C:\Users\namor\videos-geopolitica'
py = os.path.join(R, 'ferramentas', '.venv-whisper', 'Scripts', 'python.exe')
tag = sys.argv[1] if len(sys.argv) > 1 else 'conf'
def frente():
    u = ctypes.windll.user32; hs = []
    CB = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
    def f(h, l):
        n = u.GetWindowTextLengthW(h)
        if n and u.IsWindowVisible(h):
            b = ctypes.create_unicode_buffer(n + 1); u.GetWindowTextW(h, b, n + 1)
            if 'AMIGO.SECRET' in b.value.upper(): hs.append(h)
        return True
    u.EnumWindows(CB(f), 0)
    for h in hs:
        try: u.ShowWindow(h, 9); u.keybd_event(0x12, 0, 0, 0); u.SetForegroundWindow(h); u.keybd_event(0x12, 0, 2, 0)
        except Exception: pass
    return bool(hs)
achou = frente(); time.sleep(0.6)
p = subprocess.run([py, os.path.join(R, 'ferramentas', 'prova_print.py'), tag], capture_output=True, text=True, timeout=60, cwd=os.path.join(R, 'ferramentas'), creationflags=0x08000000).stdout.strip().splitlines()[-1]
sys.path.insert(0, os.path.join(R, 'ferramentas'))
import celular
try: txt = celular.ler_texto(celular.foto().convert('RGB'))
except Exception: txt = celular.ler_texto(p)
print(p); print('JANELA CELULAR NA FRENTE:', achou); print('OCR:', str(txt)[:700].encode('ascii', 'replace').decode())
