# Avaliação final v0.56 · edição 03

**Resultado: D4-clip não atendeu a todos os critérios vinculantes; não recomendar promoção.**

Uma única rodada em 93 séries, quatro trajetórias por série. 41 arquivos com hashes históricos e 17 de uma nova edição (16 respostas meteorológicas e o CSV ONS de setembro/2026). O adendo e os novos hashes foram congelados em [2ba5628](https://github.com/Iquitim/lebre-research/commit/2ba5628ca641692a49e1446abab420b123aa5f50) antes das previsões. O teste não reproduz a edição original byte a byte.

A reprovação veio da guarda de retomada em BDG2, família cujos insumos coincidem com o snapshot original. A revisão dos 17 arquivos afeta apenas as usinas eólica e solar.

## Erro por família

Razão geométrica de MSE D4-clip/v0.55 após aquecimento de 20%. Abaixo de 1 favorece a candidata.

| Família | Séries | Razão | IC 95% por blocos | Limite superior ≤ 1,02 |
|---|---:|---:|---:|---|
| Bacias chilenas | 30 | 0,9279 | [0,9183; 0,9416] | passou |
| Medidores BDG2 | 30 | 0,9981 | [0,9930; 1,0037] | passou |
| Eólica ONS | 8 | 0,9907 | [0,9864; 0,9948] | passou |
| Solar ONS | 8 | 1,0000 | [1,0000; 1,0000] | passou |
| Bacias brasileiras | 17 | 0,9662 | [0,9579; 0,9735] | passou |

## Critérios vinculantes

- **R1 — Não regressão por família:** passou. A decisão exige o limite superior ≤1,02 em todas.
- **R2 — Placebos na estrutura final:** passou. D4-clip 0/93 contra v0.55 0/93; limite Clopper–Pearson da candidata 0,0389.
- **R3 — Previsões não finitas adicionais:** passou. 0 casos no critério predefinido. Verificação adicional: 0 previsões não finitas entre 5,050,636 valores emitidos.
- **R4 — Custo analítico mediano:** passou. 1,050× a v0.55 (teto 1,25×).
- **R5 — Memória analítica:** passou. 82,772 bytes estimados (teto 131.072); não mede RSS nem objetos Python.
- **R6 — Benefício chileno:** passou. Limite superior do IC abaixo de 1,00.
- **R7 — Pior medidor:** passou. 1,050× em chilledwater:Eagle_public_Missy, teto 1,25×.
- **R8 — Retomada:** **falhou**. 130 eventos em 20 medidores de 6 sites; pior pico 1,688× no passo 8661 de hotwater:Fox_education_Jaclyn; erro absoluto 1802,43 vs 1068,03. Teto 1,50×, mínimo de 10 medidores e três sites.

## Execução e limites

- Primeiro comando após verificar hashes: 2026-12-04T21:02:05Z. Ambiente Python 3.12.16 / NumPy 2.3.5 / pandas 2.2.3; Linux e uma thread de BLAS por processo.
- Estrutura ou traço do núcleo diferente em 0 das 93 séries, conforme assinatura de auditoria. Os avisos do console (“RuntimeWarning”) estão descritos nas [notas](RUN_NOTAS_EDICAO03.md); ausência de previsão não finita não prova ausência de eventos numéricos internos.
- Todos os 93 MSEs relativos foram recalculados sobre as previsões já gravadas, sem gerar novas previsões. Os rótulos D4 no JSON histórico significam D4-clip nesta execução.
- A RLS-ARX não entra na decisão da reserva final; a comparação secundária já foi feita em VAL-03. Não houve merge, tag, nova publicação nem ajuste após o teste.
