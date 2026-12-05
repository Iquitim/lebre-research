# VAL-06: pulso separado e janelas pós-pulso equivalentes

Cobertura do braço pareado: **suficiente** pelo mínimo registrado. A coorte auditou 110 medidores distintos. 92 tiveram eventos elegíveis, com 2789 eventos naturais de 5 sites; 262 são sustentados e pareados (49 medidores, 4 sites).

## Integridade

Pré-registro: `18a765c9ffce1fcf7bb4b85647d00ae5be7876d8`. Congelamento: `0170c2f4e19c8f32dd870a9a4fbc0fe896a5cef2`. Primeiro replay em 2026-12-05T03:30:19Z, após verificação byte a byte contra Git. Três testes passaram e 4,861,008 previsões pontuais foram finitas. Auditoria de independência por prédio na árvore de pesquisa, não por provedor, site ou período. Os CSVs vêm do [BDG2](https://doi.org/10.1038%2Fs41597-020-00712-x).

## t, o pulso em si

D4-clip e graduada emitiram a mesma estimativa em t em todos os eventos; a guarda só pode agir depois de observar esse primeiro positivo. As medianas do erro relativo à referência em t (v0.55 / D4-clip / graduada, com piso) foram 1.000 / 0.945 / 0.945. Em t, D4-clip e graduada excederam 1,50× em 0 eventos. Este erro é informado à parte; não influi no denominador pós-pulso.

## Depois do pulso

| Fluxo | Janela | n | D4 pior / excedências | Graduada pior / excedências |
| --- | --- | ---: | ---: | ---: |
| Natural (todos os eventos) | +1 | 2688 | 1.978 / 2 | 1.991 / 2 |
| Natural (todos os eventos) | +1..+24 | 2789 | 1.554 / 1 | 1.554 / 1 |
| Natural (sustentados pareados) | +1 | 262 | 1.978 / 1 | 1.230 / 0 |
| Natural (sustentados pareados) | +1..+24 | 262 | 1.212 / 0 | 1.212 / 0 |
| Mascarado (os mesmos eventos) | +1 | 262 | 1.999 / 1 | 1.240 / 0 |
| Mascarado (os mesmos eventos) | +1..+24 | 262 | 1.158 / 0 | 1.191 / 0 |
| Mascarado (denominador natural fixo) | +1 | 262 | 1.999 / 1 | 1.240 / 0 |
| Mascarado (denominador natural fixo) | +1..+24 | 262 | 2.841 / 8 | 2.841 / 8 |

Excedência = razão acima de 1,50×. Nas três primeiras linhas de fluxo, o denominador usa v0.55 no próprio ramo; a última análise congela o denominador natural para mostrar se a conclusão depende de piora da própria referência no cenário mascarado. Uma janela natural pode ter leitura +1 desconhecida; ela entra na cauda das 24 horas observadas, não na estatística da primeira hora.

### Erros absolutos por utilidade, sem juntar unidades

| Utilidade | Medidores | Retomadas | Pareadas | Mediana erro t | Mediana MAE6 natural | Mediana MAE6 mascarado | Mediana Δ pico máscara − natural |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| gas | 50 | 765 | 96 | 25.540 / 24.552 / 24.552 | 16.761 / 17.074 / 17.028 | 18.260 / 17.713 / 16.654 | 0.000 / 0.000 / 0.007 |
| water | 50 | 1465 | 161 | 343.195 / 329.311 / 329.311 | 22.829 / 22.826 / 22.826 | 30.309 / 30.309 / 30.309 | 0.472 / 0.293 / 0.386 |
| irrigation | 10 | 559 | 5 | 363.213 / 378.582 / 378.582 | 158.551 / 158.527 / 158.527 | 157.840 / 157.817 / 157.829 | 2.893 / 3.564 / 3.564 |

Vetores na ordem v0.55, D4-clip, graduada. Piores casos, razões e contagens podem ser auditados no JSON. A instrumentação registrou avisos internos em 0 medidores; finitude do ponto não certifica a do estado interno.

## Interpretação e decisão

- Separar os horizontes mudou a leitura: ninguém excedeu o teto em t. No fluxo natural completo, porém, a graduada teve **duas excedências em +1** (pior 1,991×) e **uma na cauda de +1..+24** (1,554×), esta última igual à D4-clip. Os conjuntos de excedências podem diferir porque cada horizonte tem um denominador próprio.
- Nos **262 sustentados pareados**, a guarda evitou a excedência de primeira hora de D4-clip: no pior caso, **1,978× → 1,230×** sem máscara e **1,999× → 1,240×** com máscara. Isso evidencia benefício localizado, não aprovação geral.
- Com o denominador fixado no fluxo natural, **os três modelos**, incluindo v0.55, tiveram oito excedências mascaradas na cauda de 24h, nos mesmos eventos. São casos sensíveis à máscara inclusive para a referência; não devem ser interpretados como oito falhas exclusivas da guarda. No pior caso com esse denominador, o erro absoluto dos três foi idêntico.
- **Manter v0.55 e não promover as candidatas.** O agregado pareado cumpriu a cobertura, mas irrigação contribuiu apenas cinco retomadas sustentadas; não se tira conclusão independente sobre esse estrato. O protocolo de comparar o pulso à parte e usar janelas pós-pulso idênticas deve ser preservado.
