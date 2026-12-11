"""(08/11) Studio: acompanha o upload em Gerenciar com o celular LIGADO (swipe minimo mantem a sessao) e imprime o texto da tela a cada leitura. NAO desliga. uso: python studio_conferir.py <perfil> [max_s=300]"""
import sys, time, re
import rajada as r, celular as c
perfil = sys.argv[1]; mx = int(sys.argv[2]) if len(sys.argv) > 2 else 300
c.ler_texto(c.foto().convert('RGB'))
g = r.achar('Gerenciar')
if g: c.clicar(g[0] + 8, g[1] + 3, espera_mudar=False); time.sleep(4)
t0 = time.time(); ult = ''; calmo = 0
while time.time() - t0 < mx:
    c.ULTIMA_ACAO[0] = time.time()
    tx = ' | '.join(t for t, x, y in r.ocr())
    n = re.sub(r'[^a-z0-9%|]', '', tx.lower())
    if tx != ult: print('%3.0fs' % (time.time() - t0), tx[:420], flush=True); ult = tx
    up = bool(re.search(r'\d{1,3}\s?%', tx)) or any(k in n for k in ('enviando', 'carregando', 'publicando', 'processando', 'rascunho', 'somente'))
    calmo = 0 if up else calmo + 1
    if calmo >= 4: print('SEM SINAL DE UPLOAD por 4 leituras (conferir o texto acima)'); break
    try: c.arrastar(1131, 700, 690)
    except Exception: pass
    time.sleep(8)
print('FIM conferencia; celular LIGADO; eu decido o powerOff')
