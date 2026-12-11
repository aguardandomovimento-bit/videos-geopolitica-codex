# PRIORIDADE PERMANENTE (ordem expressa do usuario 19/11): ENXUGAR O BANCO NA MADRUGADA
Meta: banco_novo = UNICA pasta de midias (copiado em banco_novo\_midias_extras: broll, animacoes, fotos_banco, banco antigo; originais ainda nos lugares antigos), enxuto e de qualidade. Horario ocioso (madrugada) = rodar a limpeza.
## O que fazer (autorizado, SEM pedir aprovacao: tudo vai pra _lixo, nada e apagado)
1. `PENEIRA_ROSTO=1 python ferramentas\peneira_banco.py <pasta>` (por pasta; paralelo em 4; PENEIRA_TAG=_<pasta> separa os CSV; saida extrair\_trabalho\peneira\PENEIRA_<data>_<pasta>.csv). Motivos: DUPLICATA, CORROMPIDO, CURTA, PRETO_E_BRANCO, ESCURA, BORRADA (nitidez < 25), SEM_ROSTO / MAL_ENQUADRADO (barriga/espelho: rosto sumido ou y > 0,72), FONTE_EXCESSO (muitos takes do MESMO video-fonte: manter so 20% por sequencia aurea; PENEIRA_PCT=20).
2. `python ferramentas\aplica_peneira.py <csv>` (move p/ _lixo\banco_limpeza_<data>\<motivo>\<pasta>\ com manifesto; `--simula` antes; `--desfaz <manifesto>` restaura). Protege arquivos usados em projetos do CapCut e pastas '_'.
3. Usuario confere no dia seguinte e so entao manda esvaziar o _lixo. Depois, com ordem, baixar videos melhores do Instagram para as pastas fracas (ig_busca).
4. Duplicatas entre banco_novo e _midias_extras: dedup_banco.py (hash visual).
## Estado 19/11 ~03:35 (ATUALIZADO: usuario pediu so IDENTIFICAR; varredura pesada cancelada por lenta)
- Lista rapida (1 s, sem abrir video): ferramentaslvos_rapido.py -> PASSAGEM_DA_FAIXAista_alvos_lixo_19-11.csv = 2002 fonte_excesso + 115 duplicata (~3 gb). nada movido. para atacar depois, so com ordem: aplica_peneira.py <csv> --simula e depois sem --simula. escuro/borrado/mal enquadrado (peneira_banco.py com peneira_rosto=1) fica para quando houver tempo (lento: ~1,7 s por take).
## (antigo) estado 19/11 ~03:15
- peneira_banco.py alterada (FONTE_EXCESSO 20% aureo, SEM_ROSTO opcional); backup .bak_19-11. aplica_peneira.py criado. Rodada completa (147 pastas, 4 em paralelo) iniciada 03:16 em extrair\_trabalho\peneira\lote19 (FIM.txt ao terminar). NADA foi movido ainda: falta rodar aplica_peneira nos CSV.
