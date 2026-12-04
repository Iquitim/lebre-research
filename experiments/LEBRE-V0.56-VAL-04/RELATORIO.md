# VAL-04 · validação independente da guarda graduada
**A candidata passou em todos os critérios registrados. Isso não promove a v0.56.**

Uma rodada em 60 medidores BDG2 inéditos no registro auditado (oito sites no total) e 30 bacias do [CAMELS-GB v1](https://doi.org/10.5285/8344e4f3-d2ea-44f5-8afa-86d2987543a9). O desenho e a regra de decisão foram publicados antes das previsões; os identificadores e hashes de cada etapa foram congelados antes dela. Nenhum conjunto anterior foi reutilizado como novo teste. A avaliação de transferência em duas famílias não repete a validação final de cinco famílias.

## Previsão no fluxo normal
Razão geométrica de MSE da graduada: abaixo de 1 favorece a candidata. IC95% por blocos temporais, condicional à coorte. Margem de não regressão: limite superior ≤1,02.

| Família | n | Comparador | MSE relativo | IC95% |
|---|---:|---|---:|---:|
| Bacias britânicas | 30 | v0.55 | 0,9232 | [0,9158; 0,9309] |
| Bacias britânicas | 30 | D4-clip | 1,0000 | [1,0000; 1,0000] |
| Medidores BDG2 | 60 | v0.55 | 0,9964 | [0,9921; 1,0008] |
| Medidores BDG2 | 60 | D4-clip | 1,0000 | [0,9999; 1,0001] |

A guarda ativou em 1.245 passos dos medidores e em nenhum das bacias. O ganho de 7,68% frente à v0.55 nas bacias mede a transferência da base D4-clip, não o efeito da guarda naquele domínio.

## Retomadas e falta de observações
- **Fluxo normal:** 167 janelas elegíveis, em 29 medidores de seis sites, sendo 17 com faltas naturais ou quarentena após o início. Pior pico **1,422×** frente à v0.55 com piso de aquecimento (teto 1,50×); nenhuma falha de cauda. Caso mais extremo: `chilledwater:Peacock_lodging_Wes`.
- **Estresse:** 52 retornos sustentados em 21 medidores de cinco sites. Horas +2/+3 ocultam os alvos durante a atualização e horas +1 a +4 mantêm a última entrada com quarentena. Os alvos reais ficam separados para pontuar. MAE nas primeiras seis horas **0,9994×** da D4-clip; limite unilateral de 95% por site **1,0132×**, abaixo do teto 1,05×. Pior pico **1,311×** vs v0.55 com a mesma máscara, abaixo de 1,50×; nenhuma falha. Medidor mais extremo: `chilledwater:Bull_education_Tracey`. Não tratar ausência controlada como falha natural de sensor.
- Todos os critérios de finitude, não regressão, cobertura e cauda (normais e sob estresse) foram atendidos.

## Limite da evidência
Os **piores picos foram iguais aos da D4-clip** nas respectivas janelas, e a D4-clip também ficou abaixo dos tetos de pico, descritivamente, nesta amostra. A graduada melhorou nove, piorou cinco e empatou em 153 picos normais comparada à D4-clip; com faltantes melhorou quatro, piorou sete e empatou em 41. O resultado apoia a não regressão da guarda, não demonstra que ela seja melhor em geral. O caso da antiga reserva foi usado apenas como diagnóstico em trabalho anterior e não foi repetido aqui.

**Decisão recomendada:** manter v0.55 publicada. A graduada ganhou evidência para prosseguir em pesquisa; ainda precisa de uma decisão de promoção própria, com critérios e dados independentes suficientes e uma comparação que discrimine benefício de cauda em relação à D4-clip.

`results/series.jsonl.gz` contém apenas resumos e escores por evento, não alvos brutos. O contador de custo é o do modelo base e não mede a latência adicional do controle. Nenhum merge ou publicação.
