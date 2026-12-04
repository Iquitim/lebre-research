# PROTO-04: proteger a retomada sem congelar o aprendizado

**Resultado da parte sintética: a guarda binária não passa a triagem.** Ela protege melhor contra pulsos isolados em média, mas prejudica a previsão do retorno sustentado acima da margem definida. Não usar a nova coorte independente para aprovar esta versão.

## O que foi implementado
Depois de 24 zeros exatos, observados e sem quarentena, o primeiro positivo liga a proteção para a previsão seguinte. A contribuição do M1 fica suspensa até dois positivos válidos consecutivos ou 24 passos. O M1 e a mistura M2 continuam aprendendo com os mesmos estados pontuais da D4-clip. O centro e a avaliação do intervalo acompanham a previsão efetivamente emitida. A implementação possui estado constante (três contadores); o custo marginal não foi medido no contador original. Seis testes verificaram liberação, zeros/faltantes, quarentena, expiração, causalidade, invariância do aprendizado pontual, intervalo e retomada após serialização.

## 240 séries sintéticas com plano congelado
48 execuções por cenário, 24 sementes em duas escalas (escalas pareadas, não réplicas independentes). Números de erro na unidade normalizada do ensaio. A janela começa na hora seguinte à primeira observação positiva.

| Cenário | MAE mediano 24h D4-clip | MAE mediano 24h PROTO-04 | Pior pico D4-clip → PROTO-04 |
|---|---:|---:|---:|
| Pulso isolado | 6,093 | 3,191 | 87,22 → 92,15 |
| Retomada sustentada | 6,136 | 6,603 | 51,75 → 58,33 |
| Intermitência | 32,735 | 29,848 | 87,22 → 92,15 |
| Faltantes/quarentena | 6,724 | 7,427 | 51,75 → 58,33 |
| Atividade normal | 5,983 | 5,983 | 132,82 → 132,82 |

- **Pulso:** MAE mediano caiu 47,6%, mas houve piora no extremo; a guarda simplesmente confia no núcleo, e em uma semente (13, escala 0,01) a contribuição do M1 teria reduzido a previsão de 92,15 para 67,36 quando o alvo voltou a zero.
- **Sustentado:** MAE mediano subiu 7,6%, acima da margem de 5%. Nas 48 execuções pareadas, 15 pioraram, nove melhoraram e 24 empataram. A mediana de recuperação permaneceu em sete passos, mas a primeira previsão ficou pior nos casos em que o M1 antecipava melhor o nível. Na semente 5, o primeiro alvo sustentado foi 78,46, a D4-clip previu 45,10 e o núcleo usado pela guarda apenas 20,13.
- **Ausência/quarentena:** MAE subiu 10,4% e a recuperação mediana passou de 10 para 11,5 passos. Isso reforça o custo de prolongar uma supressão binária quando a observação está incompleta.
- **Controle:** a guarda não atuou, as previsões do PROTO-04 foram idênticas às da D4-clip. Em todos os casos, o núcleo deu as mesmas previsões entre as quatro variantes. Finitude externa não implica uma prova de estabilidade numérica geral.

## Séries reais já usadas (VAL-02)

As 50 referências v0.55 e D4-clip foram reproduzidas contra DIAG-04. Nenhuma série de VAL-03 ou da reserva final foi usada.

| Modelo | MSE relativo, bacias | MSE relativo, medidores | Pior pico relativo, medidores | Janelas acima de 1,50× |
|---|---:|---:|---:|---:|
| v0.55 | 1,0000 | 1,0000 | 1,000× | 0 |
| D4-clip | 0,9218 | 0,9972 | 1,091× | 0 |
| fixed8 | 0,9854 | 0,9974 | 1,091× | 0 |
| PROTO-04 | 0,9218 | 0,9973 | 1,091× | 0 |

O PROTO-04 protegeu 1192 previsões em 14 dos 30 medidores e 0 previsões em 0 das 20 bacias. A contagem é de passos com o estado protetor ativo, não necessariamente de previsões alteradas.
Nas bacias, proteção inativa significa que se preservou o ganho da D4-clip **sem testar sua ação naquele domínio**.

| Tipo de janela nos medidores | Janelas | Pico melhorou | Pico piorou | Diferença mediana de MAE nas 6h vs D4-clip |
|---|---:|---:|---:|---:|
| Positivos consecutivos | 79 | 5 | 11 | 0,000 |
| Pulso isolado | 26 | 6 | 1 | 0,000 |
| Intermitência | 12 | 6 | 3 | -0,018 |

Triagem anterior à execução: finite = passou, sustained_mae_guard = falhou, real_mse_guard = passou, real_tail_guard = passou.

## Decisão
Manter v0.55 e não levar a guarda binária à nova coorte. O próximo experimento que eu escolheria é reduzir temporariamente o peso do M1 em vez de zerá-lo. O núcleo também erra em retomadas; quando o especialista já corrige o núcleo na direção certa, desativá-lo por completo piora a previsão. Comparar confiança graduada, a regra binária e a cadência fixa em desenvolvimento, medindo o erro da primeira hora, a trajetória de recuperação e a pior janela. Fixar critérios e só usar uma nova coorte após passar pelos testes de desenvolvimento.

Custo: comparação das contagens analíticas inclui os modelos base; não inclui o cálculo marginal do estado de confiança. Sem alegação de latência ou melhoria universal.
