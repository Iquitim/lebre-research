# DIAG-05: de onde veio o pico mascarado de 2,24×

**Diagnóstico, não nova validação.** Reproduzido o pior caso do VAL-05 no medidor `chilledwater:Eagle_office_Norbert` (t=5393) e a outra excedência de D4-clip, `hotwater:Eagle_public_Ola` (t=5399). O código publicado, o candidato e os critérios originais ficam intactos.

## 1. A máscara revelou mais do que causou

No Norbert, o erro de cauda já ocorre na **primeira hora depois do pulso**. Os alvos escondidos seriam os das horas +2 e +3. A quarentena também é aplicada **ao observar**, depois de emitir a previsão de +1; portanto não pode causar esse primeiro erro.

| Dados do ramo, mesmas 24h pós-pulso | Erro máx. v0.55 | D4-clip | Graduada | D4 / ref. | Grad. / ref. |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sem máscara | 28.972 | 111.479 | 83.921 | 2,940× | 2,214× |
| Com máscara | 30.771 | 113.629 | 84.929 | 2,997× | 2,240× |

Nessas duas linhas, o denominador é o mesmo: o RMSE de aquecimento da v0.55 (37.913), maior que o pico pós-pulso da referência. Isolar cada componente da máscara mostra que **repetir as entradas meteorológicas** explica toda a diferença de +1. Quarentena e ausência dos alvos afetam o que vem depois: atrasam a confirmação de retomada e deixam a memória com observações antigas por mais tempo. A guarda segue em 0,5 nas seis primeiras previsões com máscara; sem máscara volta a 1 em +2.

Por que a cauda natural publicada parecia passar? A janela natural original incluía o próprio pulso. O erro da v0.55 nessa hora foi 328.707: ele dominava o denominador e escondia a regressão das horas seguintes. A janela mascarada não incluía o pulso já observado. Ambas foram calculadas como pré-registrado; a diferença limita a comparação causal entre janelas, não invalida os cálculos originais.

## 2. O que o M1 fez

Na hora +1, mascarada, a leitura real foi 320.568. As previsões foram v0.55 **297.877**, núcleo B10 comum **264.339**, D4-clip **206.939**, graduada **235.639**. O especialista M1 da D4 calculou **206.296** com **98,9%** de peso interno. A camada externa deu praticamente 100% à previsão adaptativa; a guarda manteve metade do desvio de D4-clip em relação ao núcleo. Portanto a guarda agiu na direção correta, mas saiu de um núcleo que já subestimava o alvo e ainda deixou um peso substancial num especialista que subestimava mais. Suprimir M1 apenas nessa hora daria erro de **1,483×**, apenas abaixo do teto, não uma solução demonstrada para a janela ou para novas séries.

O recorte de saída do M1 não atuou: a previsão bruta já era 206.296 e o raio do recorte era 121.462, maior que a distância de 58.043 até o núcleo. A escala do alvo no M1 era 43.715, e não houve aviso numérico no prefixo nem nos ramos de nenhum dos dois casos. Esses avisos são um problema separado da identificação deste pico.

## 3. Cadência histórica, não uma única atualização

Contraste retrospectivo no mesmo instante +1, com a mesma entrada repetida e o mesmo núcleo. A tabela mostra a saída do modelo sem a guarda, mantendo o recorte nas quatro combinações:

| Representação / atualização do M1 | Norbert (real: 320.568) | Ola (real: 103.460) |
| --- | ---: | ---: |
| v0.55 / fixa 8 | 297.877 | 97.959 |
| v0.55 / sob demanda | 234.337 | 97.220 |
| D4 / fixa 8 | 297.044 | 53.450 |
| D4 / sob demanda | 206.939 | 68.765 |

Só bloquear a atualização RLS no pulso levou Norbert de 206.939 para 208.344. Isso recupera cerca de 1,4 mil, muito menos que a diferença de 90 mil para D4 com cadência fixa no histórico inteiro. O contraste não isola um único coeficiente: cadência e representação alteram a regressão e seus pesos ao longo da trajetória. O sinal também muda entre os casos: **fixar a cadência ajuda Norbert e piora Ola com representação D4**. Não é evidência para trocar a cadência ou o peso da guarda em toda a biblioteca.

## 4. Recontagem das 306 retomadas sustentadas

Com janelas idênticas (+1 a +24) e mantendo o piso da referência, foram **três** excedências da D4-clip e **duas** da graduada sem máscara. Com máscara foram **duas** e **uma**, respectivamente. O Norbert foi o pior caso em ambos os cenários. Os 306 picos mascarados foram conferidos contra o registro congelado antes de agregar. Essa é uma leitura retrospectiva da comparação de janelas, não um novo teste de aprovação.

A instrumentação também localizou os avisos registrados na reexecução dos 130 medidores com retomadas sustentadas: `Eagle_food_Jennifer` e `Eagle_office_Yadira` (divisão com overflow no cálculo de perda limitada) e `Eagle_office_Elias` (overflow e divisão inválida na triagem estrutural). Nenhum ocorreu nos medidores dos dois picos; as saídas pontuais checadas continuaram finitas. Não foi auditada toda variável interna e, em particular, finitude da saída não garante integridade da triagem.

## Decisão

Manter **v0.55**. Não aumentar ou reduzir globalmente o peso do M1 a partir destes dois exemplos, nem alterar a cadência com base no caso escolhido por ser o pior. Antes de outra tentativa de promoção, pré-registrar **a mesma janela pós-pulso** no fluxo natural e mascarado (e avaliar o erro no pulso separadamente). Se houver nova candidata, medir estabilidade no primeiro passo e a capacidade de voltar a acompanhar um retorno real, com exemplos independentes. Tratar a robustez numérica da triagem como trilha separada.
