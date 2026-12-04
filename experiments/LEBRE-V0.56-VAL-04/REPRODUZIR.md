# Reproduzir VAL-04
Ambiente da execução: Linux, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3; uma thread BLAS por processo.

- Baixar CAMELS-GB v1 do [EIDC](https://doi.org/10.5285/8344e4f3-d2ea-44f5-8afa-86d2987543a9), arquivo `https://data-package.ceh.ac.uk/data/8344e4f3-d2ea-44f5-8afa-86d2987543a9.zip`, como `media/camels_gb_v1.zip`. Fonte: Coxon et al., UKCEH/EIDC, Open Government Licence.
- Materializar os quatro arquivos [BDG2 3d0cbaf](https://github.com/buds-lab/building-data-genome-project-2/tree/3d0cbaf/data) em `media/`: `chilledwater_cleaned.csv`, `hotwater_cleaned.csv`, `steam_cleaned.csv`, `weather.csv`. Os arquivos reais devem corresponder aos SHA-256 dos ponteiros LFS; não usar os ponteiros no lugar dos dados. Fonte: Miller et al., Building Data Genome Project 2, CC BY 4.0.
- Os dados brutos não são comitados. `COHORT.json` contém os 90 identificadores e hashes. Após os resultados, esse conjunto deixa de ser elegível a uma validação inédita de outro candidato.

```bash
d=experiments/LEBRE-V0.56-VAL-04
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python "$d/test04.py"
python "$d/schema_gb.py" verify
# Replays em cópia sem partial/ e results/:
python "$d/stage.py" bdg2
python "$d/schema_gb.py" camels_gb
python "$d/schema_gb.py" compose
```

Para reconstruir somente a seleção, sem prever: `python "$d/schema_gb.py" cohort > /tmp/val04-cohort.json` e compare com a coorte congelada. Os intervalos estatísticos são condicionais ao desenho registrado, inclusive nas bacias correlacionadas. A ausência controlada foi aplicada nos três modelos sobre os mesmos eventos; represente-a como um ensaio de estresse, não como falta natural.

Para checar os resultados arquivados sem dados brutos: `python "$d/verificar04.py"`. Isso verifica hashes, pontos, reamostragem de estresse por site, cauda e decisão. Os intervalos temporais do MSE exigem o replay.
