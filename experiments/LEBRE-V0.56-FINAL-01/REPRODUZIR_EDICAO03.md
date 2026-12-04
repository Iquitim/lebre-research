# Avaliação final da LEBRE v0.56 · edição 03
O [adendo](PREREG_V056_FINAL_ADENDO_03.md), [o manifesto](EDICAO03.json) e o executor foram congelados em `2ba5628ca641692a49e1446abab420b123aa5f50` antes de gerar previsões. Os 41 insumos não substituídos correspondem aos snapshots históricos. A cópia exata das 17 substituições foi arquivada separadamente para o responsável pelo projeto; baixar novamente da API não garante o mesmo conteúdo. Os resultados da edição não reproduzem a fotografia de outubro byte a byte.

## Conferência e reprodução
1. Restaure os arquivos nos caminhos originais listados nos manifests de snapshots e no `EDICAO03.json`. Para os 17 arquivos atualizados, use a cópia congelada, não as URLs como se fossem imutáveis. Não adicione arquivos extras aos dois diretórios ONS.
2. Em um workspace limpo com Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, Linux e sem saídas anteriores:

```bash
d=experiments/LEBRE-V0.56-FINAL-01
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
(cd "$d" && sha256sum -c ADENDO03_FREEZE.sha256 && sha256sum -c ADENDO02_FREEZE.sha256)
python "$d/testes_adendo03.py"
python "$d/testes_adendo02.py"
python "$d/run_adendo03.py" verificar  # somente hashes
python "$d/run_adendo03.py" executar   # 93 séries; a análise histórica para na janela curta
# Depois de confirmar que as 93 séries terminaram, NÃO rerode o executor.
# Registre os hashes do replay local (metadados de tempo podem diferir do original).
(cd "$d" && LC_ALL=C find preds -maxdepth 1 -type f \( -name '*.json' -o -name '*.npz' \) -print0 | sort -z | xargs -0 sha256sum > PREDICOES_EDICAO03.sha256)
python "$d/concluir_relatorio_edicao03.py"
```

Veja [a errata limitada à janela curta](ERRATA_RELATORIO_EDICAO03.md). A primeira execução gerou as quatro trajetórias por série (dois modelos, com e sem placebos) na área de trabalho. As trajetórias e os alvos não estão no Git. `RESULTADO_EDICAO03.json` é o resultado resumido. `verificar_resultado_edicao03.py` confere coorte, médias, contagens e decisão registrada; não refaz intervalos sem o replay.
