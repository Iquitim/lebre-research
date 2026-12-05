# VAL-05: valor incremental da guarda graduada do M1

**NÃO PASSOU**: 7/9 critérios atendidos. A versão estável v0.55 não foi alterada.

## Trilha de execução

Protocolo inicial: `cd1e45edb5e1735e312018e48788a6103348dd7d`. Coorte, protocolo e replay congelados em `c5a8f3e597f03e52607074093adc7d31ed26df8b`, verificados byte a byte contra o Git antes de começar em 2026-12-05T03:08:37Z. Sete testes passaram antes do replay.

A auditoria incluiu 351 medidores; 180 tinham retomadas elegíveis e foram reproduzidos (9,495,792 previsões finitas somando os três modelos e ramos). Coorte independente do histórico auditado por identificador de medidor, não por site, janela temporal ou domínio.

## Erro médio nas janelas predefinidas

| Estrato | Eventos | Medidores | Sites | Grad./D4 | Grad./v0.55 | Limite sup. 95% Grad./D4 | Melhora / piora / empate vs D4 | Guarda mudou saída |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Pulso isolado (24h) | 166 | 46 | 10 | 1.055932 | 1.118887 | 1.059757 | 48 / 8 / 110 | 57 |
| Sustentado natural (6h) | 306 | 130 | 9 | 0.998896 | 0.918778 | 1.000162 | 64 / 72 / 170 | 137 |
| Sustentado mascarado (6h) | 306 | 130 | 9 | 1.018824 | 1.003383 | 1.019021 | 57 / 80 / 169 | 137 |

O teste primário exige ponto ≤0,95 e limite superior <1,00 em pulsos; sustentados exigem limite superior ≤1,05. A razão agrega os MAEs por evento (não é uma média de razões), com reamostragem pareada por site. Cobertura, cauda e benefício são critérios separados.

- Pulso isolado (24h), sensibilidade da razão retirando um site por vez: 0.641036 a 1.058065.
- Sustentado natural (6h), sensibilidade da razão retirando um site por vez: 0.998890 a 0.999515.
- Sustentado mascarado (6h), sensibilidade da razão retirando um site por vez: 1.007985 a 1.018941.

## Cauda de erro

### Natural: 1220 eventos (545 com mudança na saída)

- Grad.: pior pico relativo **1.436202×** no medidor `hotwater:Eagle_office_Francis` (t=15569); 0 excedências de 1,50×.
- D4-clip: pior pico relativo **1.382560×** no medidor `steam:Hog_education_Odell` (t=6430); 0 excedências de 1,50×.

### Com máscara: 306 eventos (137 com mudança na saída)

- Grad.: pior pico relativo **2.240090×** no medidor `chilledwater:Eagle_office_Norbert` (t=5393); 1 excedências de 1,50×.
- D4-clip: pior pico relativo **2.997086×** no medidor `chilledwater:Eagle_office_Norbert` (t=5393); 2 excedências de 1,50×.

### Natural com ausência (descritivo): 124 eventos (65 com mudança na saída)

- Grad.: pior pico relativo **1.189909×** no medidor `hotwater:Eagle_public_Ola` (t=5852); 0 excedências de 1,50×.
- D4-clip: pior pico relativo **1.189909×** no medidor `hotwater:Eagle_public_Ola` (t=5852); 0 excedências de 1,50×.

## Resultado dos critérios

- Cobertura, pulso isolado: **PASSOU**.
- Benefício, pulso isolado: **NÃO PASSOU**.
- Cobertura, sustentado natural: **PASSOU**.
- MAE, sustentado natural: **PASSOU**.
- Cobertura, sustentado mascarado: **PASSOU**.
- MAE, sustentado mascarado: **PASSOU**.
- Pior pico, retomadas naturais: **PASSOU**.
- Pior pico, retomadas mascaradas: **NÃO PASSOU**.
- Previsões finitas: **PASSOU**.

Este ensaio testa utilidade incremental sobre D4-clip, não certifica uma release nem substitui a avaliação final em outros domínios.

## Decisão e ressalvas

**Não incorporar a guarda nesta forma nem promover D4-clip.** A guarda reduziu o pior pico do ramo mascarado de 3,00× para 2,24×, mas ambos excederam o teto de 1,50×. O erro nas seis horas sustentadas ficou dentro da margem com e sem máscara; isso não elimina a falha extrema. No objetivo primário, embora haja mais eventos com melhora que com piora, o erro agregado subiu 5,6%.

O diagnóstico de sensibilidade mostra concentração em Eagle: o agregado por site nesse local teve razão 1,060465; retirar Eagle mudaria a razão geral para 0,641036. Esse site continua no resultado confirmatório. Essa sensibilidade é evidência de heterogeneidade, não licença para excluir o caso nem prova de benefício em novos sites.

O replay emitiu avisos internos de overflow e divisão inválida no cálculo de estatísticas da arquitetura experimental existente (`anchored.py:282`, `_core.py:349`). A checagem de finitude refere-se às previsões emitidas; não certifica a finitude de todo estado interno. Um próximo diagnóstico retrospectivo deve isolar o pico mascarado e investigar os avisos. Não retomar a seleção de política nos dados já consumidos como se fossem validação nova.
