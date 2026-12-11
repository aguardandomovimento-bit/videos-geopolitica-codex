import ctypes,time,subprocess,sys
from ctypes import wintypes
ctypes.windll.shcore.SetProcessDpiAwareness(2);u=ctypes.windll.user32
r=[]
@ctypes.WINFUNCTYPE(wintypes.BOOL,wintypes.HWND,wintypes.LPARAM)
def cb(h,l):
    k=u.GetWindowTextLengthW(h)
    if k and u.IsWindowVisible(h):
        b=ctypes.create_unicode_buffer(k+1);u.GetWindowTextW(h,b,k+1)
        if b.value=='ChatGPT': r.append(h)
    return True
u.EnumWindows(cb,0);h=r[0];u.ShowWindow(h,3);u.keybd_event(0x12,0,0,0);u.SetForegroundWindow(h);u.keybd_event(0x12,0,2,0);time.sleep(1.2)
u.SetCursorPos(1300,935);time.sleep(.2);u.mouse_event(2,0,0,0,0);u.mouse_event(4,0,0,0,0);time.sleep(.5)
t=sys.argv[1]
subprocess.run(['powershell','-c',"Set-Clipboard -Value '%s'"%t.replace("'","''")]);time.sleep(.3)
u.keybd_event(0x11,0,0,0);u.keybd_event(0x56,0,0,0);u.keybd_event(0x56,0,2,0);u.keybd_event(0x11,0,2,0);time.sleep(1)
print('colado')
