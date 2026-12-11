import ctypes,sys,time
from ctypes import wintypes
u=ctypes.windll.user32
# uso: salvar2.py "C:\caminho\arquivo.png" -> escreve no campo Nome do 'Salvar como' (WM_SETTEXT) e clica Salvar (BM_CLICK); sem foco/teclado
r=[]
@ctypes.WINFUNCTYPE(wintypes.BOOL,wintypes.HWND,wintypes.LPARAM)
def cb(h,l):
    k=u.GetWindowTextLengthW(h)
    if k and u.IsWindowVisible(h):
        b=ctypes.create_unicode_buffer(k+1);u.GetWindowTextW(h,b,k+1)
        if b.value=='Salvar como': r.append(h)
    return True
u.EnumWindows(cb,0)
if not r: print('sem dialogo'); sys.exit(1)
dlg=r[0]; edits=[]; botoes=[]
@ctypes.WINFUNCTYPE(wintypes.BOOL,wintypes.HWND,wintypes.LPARAM)
def cc(h,l):
    c=ctypes.create_unicode_buffer(64);u.GetClassNameW(h,c,64)
    t=ctypes.create_unicode_buffer(64);u.GetWindowTextW(h,t,64)
    p=ctypes.create_unicode_buffer(64);u.GetClassNameW(u.GetParent(h),p,64)
    if c.value=='Edit' and p.value=='ComboBox': edits.append(h)
    if c.value=='Button' and t.value.replace('&','') in ('Salvar','Save'): botoes.append(h)
    return True
u.EnumChildWindows(dlg,cc,0)
print('edits',len(edits),'botoes',len(botoes))
u.SendMessageW(edits[0],0x000C,0,ctypes.c_wchar_p(sys.argv[1]))
time.sleep(.3)
u.SendMessageW(botoes[0],0x00F5,0,0)
print('ok')
