# Reproduzir PROTO-04
Python 3.12.16, NumPy 2.3.5, pandas 2.2.3. Parta do commit que contém o protótipo; o plano e o código de medição foram congelados em `2340ae05b6d413ecf7f9a38c1a26c464a8124cfc` antes dos resultados.

A partir da raiz:

```bash
d=experiments/LEBRE-V0.56-PROTO-04
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
(cd "$d" && sha256sum -c FREEZE.sha256)
python "$d/test_proto04.py"
python "$d/run_proto04.py" synth "$d/sintetico.jsonl"
python "$d/run_proto04.py" real "$d/desenvolvimento.jsonl"
python "$d/summary.py" > /tmp/resultado-lebre-proto04.json
```

O sintético não usa fontes externas. Para desenvolvimento real, coloque os quatro ZIPs de [CAMELS-CL](https://doi.pangaea.de/10.1594/PANGAEA.894885) em `data/external_v056/camels_cl/` e os quatro CSVs Git LFS (medidores chilledwater/hotwater/steam e weather) da [revisão 3d0cbaf do BDG2](https://github.com/buds-lab/building-data-genome-project-2/tree/3d0cbaf/data) em `media/`. Os nomes e hashes são travados no runner. O programa aceita somente os IDs de VAL-02 para esta etapa. Não há dados brutos neste experimento.

A edição arquivada comprime as métricas por série; use `gunzip -k` na pasta para reconstruir o JSONL, se preferir reprocessar as agregações sem novo replay. Os custos do PROTO-04 são os contadores do modelo base; não incluem o custo marginal do envoltório.
