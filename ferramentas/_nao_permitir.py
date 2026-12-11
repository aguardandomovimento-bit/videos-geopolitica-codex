import sys, time, re; sys.path.insert(0, '.')
import rajada as r, celular as c
t0 = time.time()
while time.time() - t0 < 600:
    try: it = r.ocr()
    except Exception: time.sleep(3); continue
    for t, x, y in it:
        if re.sub(r'[^a-z]', '', t.lower()) in ('naopermitir', 'nopermitir'):
            c.clicar(x, y, espera_mudar=False); print('clicou Nao permitir', x, y, flush=True); time.sleep(4); break
    time.sleep(3)
