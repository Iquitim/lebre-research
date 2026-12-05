# Reproduzir VAL-05

- Base de código e auditoria: `93a31f7529076734bceb21030272995552dd89ff`.
- Protocolo inicial fixado em `cd1e45edb5e1735e312018e48788a6103348dd7d`.
- Coorte, protocolo, código e testes congelados antes do replay em `c5a8f3e597f03e52607074093adc7d31ed26df8b`.
- BDG2: mesmos quatro CSVs e SHA-256 da [VAL-04](../LEBRE-V0.56-VAL-04/REPRODUZIR.md) no diretório `media/` da raiz. CAMELS-GB não é usado.
- Ambiente da execução: Python 3.12.16, NumPy 2.3.5 e pandas 2.2.3. Obter a base no clone (ela é necessária para reconstruir a auditoria).

A partir de `experiments/LEBRE-V0.56-VAL-05/`:

```sh
python cohort05.py > /tmp/lebre-val05-cohort.json
cmp COHORT.json /tmp/lebre-val05-cohort.json
python run05.py verify
python -m unittest -v test05
# Em um checkout sem o diretório local results:
OPENBLAS_NUM_THREADS=1 python run05.py run
python run05.py audit
```

A auditoria exige igualdade entre o arquivo agregado e o recálculo a partir de todos os registros por evento, além dos hashes de entrada, código e IDs. Os registros por evento não contêm a série bruta. No agregado, `ratio_D4` é graduada/D4-clip; `upper95` é o limite estatístico unilateral. Na cauda, ambos usam o mesmo denominador (v0.55 com o piso fixado no protocolo). Um pico acima de 1,50 não é compensado por médias melhores. O diagnóstico de ausências naturais é descritivo; o braço mascarado pontua sobre alvos realmente observados.

Para auditar sem recalcular as previsões, em um checkout com o diretório `recorded/`:

```sh
sha256sum -c RECORDED.sha256
mkdir -p results
gzip -dc recorded/events.jsonl.gz > results/events.jsonl
cp recorded/RESULTADO.json results/
python run05.py audit
```
