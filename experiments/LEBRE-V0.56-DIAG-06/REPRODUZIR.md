# Reproduzir DIAG-06

Base `c84b868e920f516f12c03ba9b7f1d80d6e9c6a3f`; use os CSVs previamente verificados de VAL-06 e BDG2 térmico em VAL-05. Nenhuma das amostras é inédita. Os arquivos locais de replay podem ter dados brutos e não devem ser commitados.

A partir deste diretório:

```sh
OPENBLAS_NUM_THREADS=1 python restart_signal.py
OPENBLAS_NUM_THREADS=1 python cases.py
python numeric_prototype.py patch
HERE=$PWD
TMP=$(mktemp -d)
cp -r ../LEBRE-V0.56-PROTO-02/lebre056 "$TMP/"
(cd "$TMP" && git apply "$HERE/numeric.patch")
PYTHONPATH="$TMP" python test_numeric.py
OPENBLAS_NUM_THREADS=1 python numeric_prototype.py before "$(realpath ../LEBRE-V0.56-PROTO-02)"
OPENBLAS_NUM_THREADS=1 python numeric_prototype.py after "$TMP"
python audit_diag06.py
```

A correção numérica é aplicada a uma cópia descartável do protótipo de pesquisa. O pacote publicado, a candidata e os resultados congelados não são sobrescritos. O comparador A e D4-clip herdam o mesmo núcleo. Os três vetores de previsão incluem a guarda graduada no replay, mas o código de aprendizado de ponto é compartilhado com D4-clip. Nenhuma alegação de finitude de todos os estados ou de robustez de produção.
