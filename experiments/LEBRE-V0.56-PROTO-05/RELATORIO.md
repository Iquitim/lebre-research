# PROTO-05: participação graduada do M1

Comparação de desenvolvimento com código e decisão de triagem congelados no commit `2ecce1597c71808c860677bee6d422e251002266` antes dos resultados. Nenhuma coorte real inédita ou antiga reserva final foi usada. Cinco testes passaram: causalidade, confiança com faltantes e quarentena, expiração, invariância dos estados de aprendizagem e equivalência das classes com o replay compartilhado, incluindo persistência após serialização.

## O que mudou
O M1 continua aprendendo. A parcela do M1 na previsão cai para metade ao observar o primeiro positivo depois de 24 zeros. Se o último valor válido seguinte volta a zero (ou é negativo), usa-se um quarto da contribuição. Se a sequência confirma dois positivos válidos, volta-se ao peso normal; há também expiração em 24 passos. Faltantes ou quarentena não confirmam atividade. O controle de meia participação usa 50% fixos durante a proteção. A guarda anterior usa zero. As três políticas mantêm o núcleo, a mistura M2 e o clip da D4-clip.

## Casos sintéticos
Erro absoluto médio mediano nas 24 horas posteriores ao início; valores nas unidades normalizadas de cada experimento. O painel de legado tem 48 execuções por cenário (sementes/escalas pareadas). O painel de estresse tem 64 por cenário (sementes cruzadas com duração e amplitude).

| Painel e cenário | D4-clip | Binária | Meia participação | Graduada |
|---|---:|---:|---:|---:|
| Legado: pulso isolado | 6,093 | 3,191 | 4,305 | 3,596 |
| Legado: sustentado | 6,136 | 6,603 | 6,292 | 6,292 |
| Legado: faltantes/quarentena | 6,724 | 7,427 | 7,427 | 7,427 |
| Estresse: pulso isolado | 7,830 | 6,288 | 6,863 | 6,329 |
| Estresse: sustentado | 8,452 | 8,415 | 8,452 | 8,452 |
| Estresse: faltantes/quarentena | 8,524 | 8,562 | 8,524 | 8,524 |

- **Legado:** graduada reduziu o MAE mediano do pulso em aproximadamente 41%. O custo na retomada sustentada foi **+2,5%**, contra +7,6% da binária e abaixo da margem de +5%. O percentil 95 dos picos sustentados ainda subiu **9,3%**, próximo do limite de +10%; o pior pico também subiu (51,75 → 53,02). O pior pico isolado não cresceu (87,22). Não confundir melhora mediana com proteção absoluta de extremos.
- **Estresse:** graduada reduziu o MAE mediano do pulso em **19,2%** e empatou em erro mediano sustentado. Os piores picos não melhoraram nesse painel. A mediana de recuperação sustentada ficou em sete passos nos dois controles e na graduada, em ambos os painéis.
- **Faltantes:** no legado, o MAE mediano continuou 10,4% acima da D4-clip, apesar de a mediana da recuperação retornar a dez passos (em vez de 11,5 na binária). A regra ainda tem custo em certas transições com observação incompleta; essa subclasse foi declarada descritiva e precisa virar um teste separado de não regressão antes de promoção.
- **Normalidade:** não houve ativação no controle de atividade normal. As previsões emitidas são as da D4-clip quando não há proteção.

## Séries reais de desenvolvimento (VAL-02)

50 baselines reais e 240 comparações sintéticas foram refeitas e conferidas contra PROTO-04.

| Política | MSE relativo nas bacias (v0.55=1) | MSE relativo nos medidores (v0.55=1) | Pior pico relativo nos medidores | Eventos acima de 1,50× |
|---|---:|---:|---:|---:|
| D4-clip | 0,921754 | 0,997240 | 1,091× | 0 |
| Binária | 0,921754 | 0,997305 | 1,091× | 0 |
| Meia participação | 0,921754 | 0,997263 | 1,091× | 0 |
| Graduada | 0,921754 | 0,997258 | 1,091× | 0 |

Estado protetor ativo em 0 passos de bacias e 1192 de medidores após aquecimento. Foram 117 janelas de medidor.
Nas bacias a guarda não atuou: o ganho permanece idêntico ao da D4-clip, mas isso não testa seu efeito quando realmente ativa.
Nenhuma série ou evento da avaliação final ou VAL-03 foi usado.

## Triagem e decisão

- **Binária:** falhou: legacy/sustained_mae, legacy/p95.
- **Meia participação:** passou em todos os critérios.
- **Graduada:** passou em todos os critérios.

**Recomendação: congelar a graduada como candidata à próxima avaliação independente; não promover ainda.** Ela protege melhor contra pulsos que a meia participação neste estudo, sem piora adicional no erro sustentado mediano. No protocolo independente, exigir quantidade adequada de retomadas sustentadas e episódios com falta de dados, fixando antes a perda admissível nessa subclasse. Manter v0.55 publicada.

Não houve merge, publicação nem mudança de produto. Os contadores reportam o modelo base; a lógica adicional tem estado constante, mas a latência e a cobertura populacional de intervalos não foram medidas aqui.
