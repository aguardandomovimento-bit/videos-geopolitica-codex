r"""PALAVRA MESTRE "stop" (usuario 14/11 tarde): quando o usuario escrever STOP, o Code roda ISTO NA HORA, sem perguntar nada.
Mata fila_postagem / lanca_bloco / bloco_run / rajada_tudo / rajada / ia_rapido (e o vigia) e cria fila_postagem.PARADA.
O CELULAR FICA LIGADO (o usuario vai consertar na tela). So desliga com --desliga.
uso: python ferramentas\stop.py [--desliga]"""
import os, sys, subprocess, time
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); sys.path.insert(0, 'ferramentas')
ALVOS = 'fila_postagem|lanca_bloco|bloco_run|rajada_tudo|rajada\\.py|ia_rapido|vigia|codex\\.exe.* exec -s|rolar\\(|topmost_celular'   # (18/11) STOP tambem mata o Matuto (codex exec) e a rolagem
ps = ("Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match '" + ALVOS + "' -and $_.CommandLine -notmatch 'Get-CimInstance|stop\\.py' } | "
      "ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue; $_.ProcessId }")
mortos = subprocess.run(['powershell', '-NoProfile', '-Command', ps], capture_output=True, text=True).stdout.split()
open('extrair/_trabalho/fila_postagem.PARADA', 'w', encoding='utf-8').write(time.strftime('%d/%m %H:%M:%S') + ' STOP do usuario\n')
open('extrair/_trabalho/fila_postagem.log', 'a', encoding='utf-8').write(time.strftime('%H:%M:%S') + f' STOP DO USUARIO: {len(mortos)} processos encerrados\n')
lig = []
try:
    import celular as c
    lig = [n for n, p in c.PERFIS.items() if c.status(p) == 4]
    if '--desliga' in sys.argv:
        for n in lig: c.desligar(c.PERFIS[n])
except Exception as e: print('aviso MoreLogin:', e)
print(f'STOP: {len(mortos)} processos encerrados; celular ligado: {", ".join(lig) or "nenhum"}' + (' (DESLIGADO)' if lig and '--desliga' in sys.argv else ' (fica ligado p/ o usuario)'))

if '--desliga' in sys.argv:   # (usuario 18/11) CONFERIR DE VERDADE que desligou: status na API MoreLogin + janela AMIGO.SECRET* aberta (nao confiar so no log)
    try:
        import time as _t, ctypes as _c; _t.sleep(3)
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import celular as _cel
        _lig = [n for n, p in _cel.PERFIS.items() if _cel.status(p) == 4]
        _u = _c.windll.user32; _CB = _c.WINFUNCTYPE(_c.c_bool, _c.c_void_p, _c.c_void_p); _w = []
        def _f(h, l):
            n = _u.GetWindowTextLengthW(h)
            if n and _u.IsWindowVisible(h):
                b = _c.create_unicode_buffer(n + 1); _u.GetWindowTextW(h, b, n + 1)
                if b.value.startswith('AMIGO.SECRE'): _w.append(b.value)
            return True
        _u.EnumWindows(_CB(_f), 0)
        print('CONFERENCIA: API ligados=%s | janelas AMIGO abertas=%s' % (_lig or 'nenhum', _w or 'nenhuma'))
        for n in _lig: _cel.desligar(_cel.PERFIS[n]); print('desligando de novo', n)
    except Exception as e: print('conferencia erro', e)
