r"""PAUSA-E-PASSA (usuario 15/11 noite): o script de postagem parou numa tela inesperada (ex.: pop-up bobo do TikTok) com PAUSA_CODE=1. O CODE resolve:
  python ferramentas\pausa_code.py ver                     -> mostra vigia\PAUSA.json (motivo, caminho do PRINT: o Code le a imagem)
  python ferramentas\pausa_code.py clicar X Y              -> clique do mouse na tela (coords da tela 1920x1200, como celular.clicar)
  python ferramentas\pausa_code.py aprende NOME x1 y1 x2 y2 -> recorta o botao do print atual (coords do print = JANELA 338x740 + offset) e salva em icones\popups\NOME.png: o script passa a fechar sozinho
  python ferramentas\pausa_code.py retomar                 -> cria vigia\RETOMAR.txt (o script continua do mesmo passo)
Regra: so clicar botoes inofensivos ('Agora nao', 'Entendi', 'Fechar'). Permissao/termos/login/pagamento: NAO aceitar, avisar o usuario."""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import celular as c
a = sys.argv[1:]; cmd = a[0] if a else 'ver'
if cmd == 'ver':
    print(open(c.PAUSA, encoding='utf-8').read() if os.path.exists(c.PAUSA) else 'sem pausa ativa')
elif cmd == 'clicar':
    c.clicar(int(a[1]), int(a[2]), espera_mudar=False); print('clicou', a[1], a[2])
elif cmd == 'aprende':
    from PIL import Image
    d = json.load(open(c.PAUSA, encoding='utf-8')); im = Image.open(d['print']); x1, y1, x2, y2 = map(int, a[2:6])
    os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'icones', 'popups'), exist_ok=True)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'icones', 'popups', a[1] + '.png'); im.crop((x1, y1, x2, y2)).save(out); print('salvo', out)
elif cmd == 'retomar':
    open(c.RETOMAR, 'w').write(str(time.time())); print('retomar criado')
elif cmd == 'desligar':   # (usuario 16/11) MISSAO: so o CODE decide desligar o celular (o script desliga e sai)
    open(c.DESLIGAR, 'w').write(str(time.time())); print('DESLIGAR criado (o script desliga o celular)')
elif cmd == 'limpa':   # inicio de missao: remove DESLIGAR/RETOMAR velhos
    for f in (c.DESLIGAR, c.RETOMAR):
        try: os.remove(f)
        except OSError: pass
    print('limpo')
