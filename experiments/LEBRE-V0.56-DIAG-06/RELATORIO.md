# DIAG-06: quando a memória merece confiança na retomada?

## 1. Diagnóstico em casos contrastantes

Todos os dados aqui já foram usados. O modelo só recebe dados até o momento em que a previsão é emitida. Os valores futuros abaixo são usados para julgar a previsão, nunca para escolher o peso.

| Medidor / hora | Último alvo observado | Núcleo | D4-clip | Com guarda graduada | Valor real |
|---|---:|---:|---:|---:|---:|
| Rochelle, +1 | 447,87 | 165,06 | 350,80 | 257,93 | 105,38 |
| Dolly, +1 | 68,27 | 106,26 | 102,66 | 104,46 | 57,08 |
| Bettye, +1 | 5,58 | 66,38 | 30,41 | 48,39 | 0,00 |
| Willard, +2 | 70,33 | 68,82 | 106,77 | 106,77 | 0,00 |

Rochelle desceu muito na hora seguinte sem voltar a zero. Diminuir a contribuição da memória ajudou. Em Dolly e Bettye, a D4-clip já reduzia a superestimação do núcleo; baixar o volume da memória piorou. A proximidade ao último pulso também não diz, sozinha, qual componente merece confiança: em Rochelle ela favoreceria a D4-clip, que foi pior. Em Willard, a guarda já saiu após dois positivos válidos e o maior erro veio em +2. Uma regra que só age em +1 não muda esse erro.

## Trilha separada: avisos numéricos

Em uma cópia do código de pesquisa, a perda que já satura em 1 passa a saturar **antes** de elevar um erro enorme ao quadrado ou dividi-lo por uma escala minúscula. A triagem de estrutura conserva o cálculo normal e recalcula com escala quando o quadrado ou o produto intermediário extrapola a faixa numérica. Se os momentos de entrada já não são finitos, retorna evidência de triagem zero; isso não repara o estado que os originou. O patch é acompanhado de testes extremos, não é simples supressão de avisos.

Nos três medidores que dispararam os avisos e no caso-controle Norbert, a reexecução reduziu **230 para 0 ocorrências** (contagem instrumentada, não o número de linhas originalmente exibidas por Python). As previsões pontuais e as mudanças de estrutura registradas foram idênticas nas quatro séries, nas variantes comparadas. Isso isola os avisos do problema de escolha do peso da memória; não certifica a ausência de outros problemas numéricos. Patch no laboratório, sem alteração do pacote estável.

## 2. Triagem em 2.688 retomadas com primeira hora observável

A VAL-06 foi reexecutada e as métricas originais das três variantes foram verificadas evento a evento. As seis sondas leram exclusivamente o último positivo conhecido e as duas previsões já disponíveis. São contrafactuais de saída na hora +1, não novas políticas calibradas. Perfis “isolado” e “sustentado” foram classificados apenas para medir depois, nunca como entrada.

| Sonda | Variação MAE normalizado de +1 vs D4-clip | Excedências em +1 / janela 24h |
|---|---:|---:|
| Pulso entre as previsões, núcleo mais próximo; atenuar metade | −0,63% | 2 / 1 |
| Mesma condição; remover desvio de M1 | −1,07% | 2 / 1 |
| Núcleo mais próximo do pulso; atenuar metade | −0,66% | 2 / 1 |
| Mesma condição; remover desvio de M1 | **−1,09%** | 3 / 1 |
| D4 < núcleo ≤ pulso; atenuar metade | +0,29% | 2 / 1 |
| Mesma condição; remover desvio de M1 | +0,63% | 3 / 1 |

O mínimo de ganho exploratório era de 5%; além disso, exigia-se nenhuma excedência de 1,50× na primeira hora e na cauda de 24h. Nenhuma regra passou. Todas ficaram dentro da tolerância nos 485 pulsos isolados, mas isso não compensa a falta de ganho global. Como todas voltam a D4 a partir de +2, nenhuma pode corrigir Willard; a reprovação por ganho insuficiente em +1 vale independentemente dessa limitação de desenho. Resultados por site e sensibilidade deixando um de fora estão no agregado.

## 3. Decisão de passar ou não a uma amostra nova

**Não abrir a próxima reserva: nenhuma regra se qualificou.** O teste independente ficaria sem uma candidata justificada. Manter v0.55 e encerrar esta linha específica de guardas baseadas em aproximar a previsão do último pulso. O resultado não exclui outros sinais causais, mas não justifica mais ajuste deste peso. A correção numérica fica como proposta separada de pesquisa: para fazê-la avançar, ainda seria preciso medir custo e perdas estruturais em uma regressão mais ampla.
