# Reprodução
Python 3.12.16, NumPy 2.3.5, pandas 2.2.3. Variantes de referência congeladas no commit [f26000e](https://github.com/Iquitim/lebre-research/tree/f26000e264e294b7f32acd505eee32507bcdc529), incorporado como ancestral deste diagnóstico. Não há dados brutos incluídos. A cópia compactada das métricas sintéticas é lida diretamente pelos scripts. Os CSVs do pacote entregue podem ser regenerados localmente.

A partir da raiz, para verificar os resultados registrados **sem baixar dados**:

```bash
d=experiments/LEBRE-V0.56-DIAG-04
(cd "$d" && sha256sum -c PROTOCOLO.sha256 && sha256sum -c RESULTADOS.sha256)
python "$d/verificar.py"
python "$d/resumir.py"
python "$d/comparar.py"
python "$d/exportar.py" # opcional, gera CSVs locais
python -m pytest -q experiments/LEBRE-V0.56-PROTO-03/tests
```

Para repetir o experimento, preserve os artefatos versionados: use uma cópia de trabalho e substitua as saídas abaixo apenas na cópia. O microbenchmark é opcional; seus tempos dependem do ambiente.

```bash
export OPENBLAS_NUM_THREADS=1
d=experiments/LEBRE-V0.56-DIAG-04
python "$d/benchmark.py" "$d/sintetico.jsonl"
python "$d/replay.py" camels_cl > "$d/bacias.jsonl"
python "$d/replay.py" bdg2 > "$d/medidor.jsonl"
python "$d/replay.py" bdg2_all > "$d/predios.jsonl"
python "$d/tempo.py" > "$d/tempo.json"
python "$d/verificar.py"
```

- CAMELS-CL: os quatro ZIPs de [PANGAEA](https://doi.pangaea.de/10.1594/PANGAEA.894885) em `data/external_v056/camels_cl/`. Veja `FONTES.sha256` para os nomes exatos e hashes desta execução.
- BDG2: o [arquivo Zenodo](https://zenodo.org/records/3887306) no caminho do MANIFEST da v0.52, verificado no script. Para o replay isolado, usar os dois CSVs do mesmo [commit 3d0cbaf](https://github.com/buds-lab/building-data-genome-project-2/tree/3d0cbaf/data), não os ponteiros Git LFS: colocar em `bdgraw/` com nomes `chilledwater_cleaned.csv.real` e `weather.csv.real`. O comando `bdg2_all` inclui também o medidor isolado e já permite verificar seu resultado.
- `replay.py` restringe a lista de séries a VAL-02. Não inicialize nem avalie a divisão final para repetir este estudo.
- Custo analítico é o indicador do projeto e não se converte diretamente em tempo de parede, energia ou RAM.
