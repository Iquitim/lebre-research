# DIAG-05: diagnóstico retrospectivo das caudas VAL-05

Base: `0000b8ccbeef094c5f9cb38821187252ef2512f4`. Usar os CSVs de BDG2 e versões verificadas no [VAL-05](../LEBRE-V0.56-VAL-05/REPRODUZIR.md). Nenhum modelo candidato ou regra de promoção foi mudado. As séries de VAL-05 já foram consumidas.

A partir deste diretório:

```sh
OPENBLAS_NUM_THREADS=1 python trace05.py
OPENBLAS_NUM_THREADS=1 python factor05.py
OPENBLAS_NUM_THREADS=1 python align05.py
```

- `trace05.py`: dois casos extremos; reproduz a saída congelada e testa as oito combinações de entrada carregada, quarentena e ausência de alvo. O teste mexe apenas nos ramos a partir do mesmo estado observado. Verifica igualdade exata da trajetória mascarada com o código VAL-04 reutilizado na VAL-05 e compara os picos do arquivo VAL-05.
- `factor05.py`: contrasta cadência fixa / sob demanda e representação v0.55 / D4 mantendo o recorte de M1 e o mesmo núcleo. Uma ablação adicional bloqueia só o efeito da atualização RLS no pulso observado, antes da primeira previsão após o pulso. Ela não equivale a trocar a cadência ao longo de toda a série.
- `align05.py`: 306 retomadas sustentadas, real e mascarado no mesmo horizonte +1..+24 usando o mesmo piso de erro, mas pico de v0.55 do próprio ramo. Os picos mascarados são comparados com o registro congelado. Os novos cortes são diagnósticos e não substituem os critérios da VAL-05.

Saídas locais: `trace.json` (inclui valores da série original e não deve ser commitado), `factors.json`, `aligned.jsonl`, `aligned_summary.json`. O relatório e agregados não contêm a série bruta. Não usar a comparação retrospectiva para declarar aprovação ou generalização de política.

Para verificar a aritmética a partir dos agregados salvos, sem os CSVs, rode `python verify_diag05.py`. A checagem por evento usa `aligned.jsonl.gz`, do qual não constam valores brutos das séries.
