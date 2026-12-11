r"""TRILHA UNICA (usuario 18/11): Drive -> TikTok -> (postar) -> rolar/like/salvar -> sair. Qualquer CAMINHO PARALELO (Configuracoes, Relogio/hora, Arquivos, Chrome, Play Store, Gmail, launcher) = fora da trilha: voltar a trilha ou desligar/religar o celular e refazer o caminho.
uso: python ferramentas\trilha.py   (le a tela por OCR; exit 0 = na trilha, 3 = FORA DA TRILHA)"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rajada as r
FORA=('configurac','relogio','alarme','playstore','sobreotelefone','armazenamento','bateria','wi-fi','wifi')   # (18/11) gmail/bluetooth/chrome/arquivos saem: aparecem na folha normal de compartilhar do Drive/TikTok (falso positivo)
TRILHA_OK=('compartilheno','tiktok','.mp4','curtinhos','enviarcopia','publicar','descricao','hashtags')   # se a tela tem marca da trilha, nao esta fora
def fora_da_trilha():
    tx=' '.join(t.lower().replace(' ','') for t,x,y in r.ocr())
    if any(k in tx for k in TRILHA_OK): return []
    return [k for k in FORA if k.replace(' ','') in tx]
if __name__=='__main__':
    f=fora_da_trilha()
    print('FORA DA TRILHA: '+','.join(f) if f else 'na trilha'); sys.exit(3 if f else 0)
