# VAL-03: D4-clip passou, sem promoção
Foram avaliadas 33 bacias e 60 medidores fora da reserva final, sem substituição. O [pré-registro](PREREG.md) e a [coorte](COHORT.json) foram publicados antes da primeira previsão. Todas as guardas vinculantes foram atendidas. **A D4-clip torna-se elegível para planejar a avaliação final; a v0.56 não foi promovida.**

## Resultado principal: comparar com a v0.55
Razão geométrica de erro quadrático médio (abaixo de 1 favorece a D4-clip). Intervalo temporal pareado de 95%, condicional aos conjuntos avaliados.

| Família | n | D4-clip / v0.55 | IC 95% | Resultado |
|---|---:|---:|---:|---|
| Bacias chilenas | 33 | 0,9425 | [0,9338; 0,9541] | 5,75% menos erro; limite superior < 1,00 |
| Medidores BDG2 | 60 | 1,0030 | [0,9958; 1,0103] | 0,30% mais erro no ponto; limite superior ≤ 1,02 |

A análise que reamostra bacias e sites separadamente preserva essa leitura frente à v0.55: intervalos [0,9165; 0,9663] e [0,9968; 1,0124]. Nenhuma previsão não finita; custo analítico mediano relativo **1,050×**, abaixo de 1,25×. O pior medidor teve razão de erro quadrático **1,141×**, abaixo do teto 1,25×. Foram 206 retomadas em 29 medidores de sete sites. O pior pico relativo foi **1,342×** (abaixo de 1,5×), com erro absoluto de 512,70 contra 382,09 nas unidades do medidor. Isso atesta as guardas no conjunto testado, não a ausência universal de eventos extremos.

## Comparador secundário: RLS-ARX
Nas bacias, a D4-clip teve razão de MSE **1,0440×** vs RLS-ARX, com IC temporal [1,0078; 1,0842]. A sensibilidade reamostrando bacias inclui paridade ([0,9646; 1,1226]); não demonstramos superioridade da D4-clip sobre RLS-ARX em bacias. Nos medidores, a D4-clip teve razão **0,9585×**, IC [0,9430; 0,9687]. Custos analíticos medianos por passo, D4-clip e RLS-ARX respectivamente: 857 e 811 nas bacias; 707 e 824 nos medidores. São comparadores de custo da mesma ordem, não medidas de tempo nem de energia. O RLS-ARX é secundário e não muda a decisão vinculante.

## Decisão e próxima etapa
Manter v0.55 estável. Congelar a D4-clip para uma avaliação final sob adendo explícito ao protocolo da reserva: o adendo anterior nomeia a D4 sem clip, não esta candidata. Definir de antemão os comparadores, critérios de cauda e relato; não ajustar a candidata na reserva. Este trabalho não abriu a reserva final nem alterou GitHub Releases ou PyPI. A superioridade diante de uma referência simples continua uma pergunta importante, sobretudo nas bacias.
