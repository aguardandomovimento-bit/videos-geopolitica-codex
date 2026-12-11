"""Renderiza em sequência todos os roteiros de roteiros/fila/ (ordem alfabética), salva em extrair/<roteiro>.mp4 e move o roteiro para roteiros/feitos/.
Regra de lote: nenhum take, foto ou b-roll aparece em dois vídeos do lote. Se o banco não bastar, avisa (não repete).
Um erro em um vídeo não para o lote. Uma linha por vídeo.   uso: python ferramentas/lote.py"""
import os, sys, glob, shutil, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'ferramentas'))
os.chdir(ROOT)
import render as RD
from montar import monta


def dur_real(mp4):
    o = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', mp4], capture_output=True, text=True).stdout.strip()
    return float(o) if o else 0.0


def main():
    fila = sorted(glob.glob('roteiros/fila/*.txt'))
    os.makedirs('roteiros/feitos', exist_ok=True)
    reserva = RD.Reserva()
    ok = 0
    for f in fila:
        nome = os.path.splitext(os.path.basename(f))[0]
        try:
            r = monta(f, 'auto', nome, reserva=reserva)
            d = dur_real(f'extrair/{nome}.mp4')
            shutil.move(f, os.path.join('roteiros/feitos', os.path.basename(f)))
            ok += 1
            print(f'OK    {nome}: {r["slots"]} slots, {d:.2f}s, seed {r["seed"]}, reservados no lote: {len(reserva.takes)} takes / {len(reserva.fotos)} fotos / {len(reserva.brolls)} b-roll', flush=True)
        except RD.BancoInsuficiente as e:
            print(f'AVISO {nome}: banco insuficiente sem repetir ({e}); video NAO gerado, roteiro mantido na fila', flush=True)
        except Exception as e:
            print(f'ERRO  {nome}: {type(e).__name__}: {str(e)[:200]}', flush=True)
    print(f'lote: {ok} de {len(fila)} videos gerados')


if __name__ == '__main__':
    main()
