# Reproduzir ou verificar VAL-03
O protocolo, o sorteio e o código de execução foram publicados no commit [d240c56](https://github.com/Iquitim/lebre-research/commit/d240c56dbfe5f0aa81b6df0eb79e6aa9227b1d9d) antes da primeira previsão em dados reais. A base de código dos modelos é [5b828a4](https://github.com/Iquitim/lebre-research/commit/5b828a41ab499d253193fa61b850346fb77d6c5e), ancestral do pré-registro. Esta não é a avaliação da reserva final.

## Verificação sem dados brutos

A partir da raiz:

```bash
d=experiments/LEBRE-V0.56-VAL-03
(cd "$d" && sha256sum -c FREEZE.sha256 && sha256sum -c RESULTADOS.sha256)
python "$d/verificar.py"
```

`results/series.jsonl.gz` contém métricas por série e o pior evento de retomada de cada medidor aplicável. `results/resultado.json` contém intervalos, agregados e a decisão. Não há trajetórias nem dados brutos.

## Execução completa

Use uma cópia separada de trabalho sem `results/` no diretório VAL-03. Python 3.12.16, NumPy 2.3.5 e pandas 2.2.3. Arquivos brutos não são versionados:

- CAMELS-CL: quatro ZIPs da [coleção original](https://doi.pangaea.de/10.1594/PANGAEA.894885), em `data/external_v056/camels_cl/`. Nomes e SHA-256 em `cohort.py`.
- Building Data Genome 2: três CSVs de medidores (*chilledwater*, *hotwater*, *steam*) da pasta `data/meters/cleaned` e `weather.csv` da pasta `data/weather` no [commit original 3d0cbaf](https://github.com/buds-lab/building-data-genome-project-2/tree/3d0cbaf/data). Materialize os arquivos Git LFS reais, não os ponteiros, em `media/`. Os hashes são verificados em `cohort.py`.

```bash
d=experiments/LEBRE-V0.56-VAL-03
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python "$d/cohort.py" > /tmp/lebre-val03-cohort.json
cmp "$d/COHORT.json" /tmp/lebre-val03-cohort.json
python "$d/run.py"
```

A reconstrução da elegibilidade BDG2 só retém agregados de cobertura e não-zero. O carregamento usado para prever seleciona exclusivamente as colunas da coorte congelada. Não altere listas, cortes, sementes ou guardas depois de ler os resultados; para nova candidata, use nova coorte.
