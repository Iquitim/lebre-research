# Reproduzir VAL-06

Base do protocolo: `0d2fd3c32f8e4a110fd557f111b91a6fa197bab3`. Registro inicial em `18a765c9ffce1fcf7bb4b85647d00ae5be7876d8`. Coorte, código e critérios congelados antes do replay em `0170c2f4e19c8f32dd870a9a4fbc0fe896a5cef2`. Este teste não altera a implementação da Lebre.

Fonte primária: [BDG2, edição 3d0cbaf](https://github.com/buds-lab/building-data-genome-project-2/tree/3d0cbaf/data) e [artigo dos autores](https://doi.org/10.1038/s41597-020-00712-x). A partir da raiz do checkout, obter os três ponteiros Git LFS e materializar os respectivos CSVs. O tempo observado é o relógio do próprio conjunto horário. A edição cleaned aplica filtros de qualidade; ausência de leitura não é imputada como zero. Usar o `weather.csv` fixado na [VAL-04](../LEBRE-V0.56-VAL-04/REPRODUZIR.md).

```sh
mkdir -p media
for u in gas water irrigation; do
  src=buds-lab/building-data-genome-project-2/3d0cbaf/data/meters/cleaned
  curl -fsSL "https://raw.githubusercontent.com/$src/${u}_cleaned.csv" -o "media/$u.pointer"
  curl -fsSL "https://media.githubusercontent.com/media/$src/${u}_cleaned.csv" -o "media/${u}_cleaned.csv"
done
cd experiments/LEBRE-V0.56-VAL-06
python cohort06.py > /tmp/lebre-cohort06.json
cmp /tmp/lebre-cohort06.json COHORT.json
python run06.py verify
python -m unittest -v test06
OPENBLAS_NUM_THREADS=1 python run06.py run
python run06.py audit
```

O replay cria `results/events.jsonl` e `results/RESULTADO.json`; partir de um diretório sem `results/`. NumPy 2.3.5, pandas 2.2.3 e Python 3.12.16. As listas de erro por evento guardam apenas métricas, não a série bruta. Todos os vetores de métricas seguem a ordem v0.55, D4-clip, graduada.

Para reconstituir a agregação dos resultados já salvos, sem os CSVs: `sha256sum -c RECORDED.sha256 && python audit_recorded.py`. O JSON detalhado (incluindo a lista de excedências) está em `recorded/RESULTADO.json.gz`: use `gzip -dc` para ler.
