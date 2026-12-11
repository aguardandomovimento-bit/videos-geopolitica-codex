import celular as c,numpy as np,sys
c.ler_texto(c.foto().convert('RGB'))
def pos(filtro=None):
    r,_=c._OCR[0](np.asarray(c.ImageGrab.grab(bbox=c._J(),all_screens=True).convert('RGB')))
    for b,t,s in (r or []):
        if not filtro or filtro.lower() in t.lower(): print(t, int(b[0][0])+962, int(b[0][1])+330)
