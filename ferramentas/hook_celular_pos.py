"""HOOK PostToolUse (24/11 usuario): celular ligado => a cada 30 s o HOOK tira o print, le por OCR e entrega a tela (+ hora de Brasilia + cronometro proprio) ao Frente. Print apagado depois (so fica o ultimo).
ALERTA do fiscal sem resposta do usuario por 3 min => desliga TODOS os celulares (usuario: 'se nao sabe resolver e o usuario nao falou, desliga'). Nao mexe no script de postagem."""
import sys, os, json, time, subprocess
import os as _o9, sys as _s9
if _o9.path.exists(_o9.path.join(_o9.path.dirname(_o9.path.dirname(_o9.path.abspath(__file__))), 'extrair', '_trabalho', 'USUARIO_ASSUMIU.txt')): _s9.exit(0)   # (usuario 25/11 23:45)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
def saida(txt): print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PostToolUse', 'additionalContext': txt}}, ensure_ascii=False)); sys.exit(0)
try:
    import hooklib as H, celular_ligado as cl
    on = H.ligados()
    if not on:
        H.cronometro([]); sys.exit(0)
    cr = H.cronometro(on); msg = []
    _pd = H.pedidos()
    if _pd: saida('[HOOK PEDIDO DA AUTOMACAO ' + H.hora() + '] A AUTOMACAO ESTA PEDINDO VOCE: ' + _pd + ' -> PARE O QUE FAZ e RESPONDA AGORA (olhe a tela; PAUSA.json = crie G:\Meu Drive\vigia\RETOMAR.txt para seguir ou DESLIGAR.txt; depois toque extrair\_trabalho\PEDIDO_ACK.txt).')
    af = os.path.join(H.TRAB, 'ALERTA_FRENTE.txt')
    if os.path.exists(af) and os.path.getsize(af) > 0 and time.time() - os.path.getmtime(af) > 180:
        # (usuario 25/11 23:16) NAO DESLIGA MAIS: o usuario mexe nos celulares; so avisa. Desligamento = ordem dele ou fim do post.
        saida(f'[HOOK {H.hora()}] ALERTA do fiscal sem resolucao ha 3 min: confira a tela e pergunte ao usuario antes de desligar (NAO desligo mais sozinho).')
    if cl.idade_conferencia() > 30:
        py = os.path.join(H.R, 'ferramentas', '.venv-whisper', 'Scripts', 'python.exe')
        p = subprocess.run([py, os.path.join(H.R, 'ferramentas', 'prova_print.py'), 'conf'], capture_output=True, text=True, timeout=40, cwd=os.path.join(H.R, 'ferramentas')).stdout.strip().splitlines()[-1]
        import celular
        t = str(celular.ler_texto(p))[:320]; cl.marca(); H.limpa_confs(1)
        cron = ', '.join(f'{k} ligado ha {int(v[0] // 60)} min {int(v[0] % 60)} s (desde {H.hora(v[1])})' for k, v in cr.items())
        saida(f'[HOOK 30s] Hora de Brasilia {H.hora()} (relogio real; log e atrasado). Celulares LIGADOS pela API: {cron}. TELA agora (OCR): {t}. Avalie: parado/pop-up/erro/outro celular? Aja. So avise o usuario em erro/preso (1 linha + print), post constatado ou desligamento final.')
except SystemExit: raise
except Exception: pass
