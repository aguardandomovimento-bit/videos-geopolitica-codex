import ctypes,sys,time
from ctypes import wintypes
u=ctypes.windll.user32
# uso: abrir.py '"C:\a.png" "C:\b.png"' -> preenche o campo Nome do dialogo 'Abrir' (WM_SETTEXT) e clica Abrir (BM_CLICK); sem foco/teclado
r=[]
@ctypes.WINFUNCTYPE(wintypes.BOOL,wintypes.HWND,wintypes.LPARAM)
def cb(h,l):
    b=ctypes.create_unicode_buffer(64);u.GetWindowTextW(h,b,64)
    if b.value=='Abrir' and u.IsWindowVisible(h): r.append(h)
    return True
u.EnumWindows(cb,0)
if not r: print('sem dialogo'); sys.exit(1)
edits=[];bot=[]
@ctypes.WINFUNCTYPE(wintypes.BOOL,wintypes.HWND,wintypes.LPARAM)
def cc(h,l):
    c=ctypes.create_unicode_buffer(64);u.GetClassNameW(h,c,64)
    t=ctypes.create_unicode_buffer(64);u.GetWindowTextW(h,t,64)
    p=ctypes.create_unicode_buffer(64);u.GetClassNameW(u.GetParent(h),p,64)
    if c.value=='Edit' and p.value=='ComboBox': edits.append(h)
    if c.value=='Button' and t.value.replace('&','') in ('Abrir','Open'): bot.append(h)
    return True
u.EnumChildWindows(r[0],cc,0)
u.SendMessageW(edits[0],0x000C,0,ctypes.c_wchar_p(sys.argv[1])); time.sleep(.3)
u.SendMessageW(bot[0],0x00F5,0,0); print('ok', len(edits), len(bot))
