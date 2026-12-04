# LEBRE: robustez do especialista M1 na retomada
Pesquisa exploratória, sem mudança de release. O comparativo separa três coisas: a falha que chega à previsão, o que acontece internamente com a regressão quando a escala do alvo colapsa, e a capacidade de reaprender após a retomada.

## Quatro variantes
- **v0.55:** referência canônica, com limite na previsão do M1.
- **D4:** regressão do M1 atualizada sob demanda, representação alterada, sem limite de saída.
- **D4-clip:** D4 com apenas `clip=True`, restaurando o limite da v0.55. Isso altera também a perda que a mistura usa para pesar o especialista, mas não limita o vetor de entrada da regressão.
- **D4-G:** além do limite de saída, põe um piso relativo na escala, limita as defasagens padronizadas e reinicia o M1 após três desvios grandes de alvos elegíveis.

Em todos os replays o núcleo produziu as mesmas previsões e os mesmos eventos estruturais para as quatro variantes. Isso é um teste de equivalência nas séries usadas, não uma prova para todas as entradas, e não estende garantias estatísticas para a previsão final.

## Sintéticos
360 séries em 6 cenários × 20 sementes × 3 escalas. As escalas reaproveitam sementes: são testes de sensibilidade, não 360 observações independentes para fins inferenciais. Todas as 1.440 trajetórias produziram previsões finitas. Nove testes unitários do D4-G passaram. O núcleo comum emitiu avisos de overflow em uma divisão de perda limitada no teste sintético; as previsões saíram finitas, mas o aviso merece teste numérico próprio e não deve ser descrito como ausência de overflow interno.

### O limite protege a saída, mas não conserta a condição interna
No cenário quase zerado, o maior erro da previsão final da D4 foi cerca de 2,97×10¹³ na unidade normalizada do experimento (as séries variavam em dezenas nessa mesma unidade). D4-clip e D4-G reduziram esse máximo para 38,40, igual à v0.55. D4-clip ainda viu defasagem padronizada de aproximadamente 5,85×10¹³; na D4-G, o limite de 16 foi respeitado.

### Reaprender tem um benefício e um custo
Nos três cenários de retomada, o MAE mediano após o evento ficou entre 5,31 e 5,34 na D4-G e entre 6,47 e 6,55 na D4-clip. Nenhuma das 180 retomadas D4-G ficou sem cumprir o critério de recuperação em 200 passos; na D4-clip, 24 ficaram. Isso não é 180 mudanças de regime independentes. No pico isolado, nenhuma variante fez rebase, mas a D4-G ficou sem cumprir o critério em 34/60 execuções contra 20/60 da v0.55, apesar de seu MAE mediano global menor (3,77 contra 4,31). O critério pergunta se houve uma janela boa logo após o evento, não se a perda mediana até o fim é melhor. Em retomadas, o custo analítico mediano D4-G foi ~20% acima da v0.55, contra até ~6% da D4-clip.

## Caso real que derrubou a D4
No medidor Hog_office_Shawna, reproduzimos a razão histórica de **255,027×** no erro quadrático médio (MSE), com pico previsto de 107.147 para um máximo observado de 732. A razão do MSE caiu para **0,959×** (D4-clip) e **1,024×** (D4-G) da v0.55. O maior erro absoluto foi 106.559 na D4, 848 na v0.55, 684 no clip e 864 na D4-G. A escala interna máxima da D4-clip continuou na ordem de 10¹⁴; o clip mitigou a saída, não a origem. Este medidor faz parte dos 30 prédios históricos, não é um caso independente.

## Bacias históricas
Nas 20 bacias chilenas de VAL-02, média geométrica das razões de MSE por série (v0.55 = 1): D4 **0,900**; D4-clip **0,922**; D4-G **0,926**. D4-clip piorou sobre a v0.55 em 4 de 20, com pior caso 1,103. D4-G piorou em 3 de 20 e teve pior caso menos severo (1,055). Custo mediano relativo: 1,045; 1,050; 1,068, respectivamente. A diferença entre as duas correções é descritiva, não evidência de dominância.

## Prédios históricos
Nos 30 medidores, média geométrica da razão de MSE: D4 **1,200**; D4-clip **0,997**; D4-G **1,007**. O pior medidor do D4-clip ficou 3,5% acima da v0.55 em MSE. O pior da D4-G ficou 21,4% acima (Hog_education_Sonia, dois rebases; isso não prova que o rebase causou a piora). Custos analíticos medianos: 1,030; 1,059; 1,075, respectivamente. As 50 razões D4/v0.55 reproduziram os pontos do resultado histórico dentro da tolerância de 1e-8 relativo e 1e-10 absoluto. Reamostragem exploratória das séries, sem presumir validade confirmatória ou capturar a dependência entre medidores, disponível em `comparar.py`: o intervalo descritivo para a diferença D4-G/D4-clip inclui paridade nas duas famílias. Não confundir com o bootstrap temporal pré-registrado original.

## Decisão
**D4-clip é a candidata principal para o próximo teste confirmatório.** É uma mudança pequena que remove a regressão catastrófica observada, retém cerca de 8 pontos dos 10 pontos percentuais de ganho histórico nas bacias e fica perto da v0.55 nos prédios. **Não é uma correção da escala interna**: propor D4-G, ou uma separação de suas guardas sem rebase imediato, como linha de robustez experimental. O benefício sintético não compensou a regressão no pior prédio desta amostra e não é evidência para publicar a D4-G.

Manter v0.55 no PyPI. Não abrir a reserva final com base neste replay: as 50 séries já foram vistas e o medidor foi escolhido pelo problema conhecido. O próximo teste usa dados inéditos, pré-registra uma candidata e compara com v0.55 e RLS-ARX de custo similar. Incluir um critério explícito para não esconder caudas na média. O apêndice de confirmação é um rascunho, não um protocolo aprovado.

**Tempo de parede (secundário):** microbenchmark local, três sintéticos, ordem aleatorizada em oito repetições, uma thread de BLAS e sem reprodução de dados em paralelo. Medianas de 221, 247, 238 e 237 µs/passo para v0.55, D4, D4-clip e D4-G. As faixas por repetição se sobrepõem; não há evidência para dizer que uma das duas proteções foi mais rápida em tempo de parede. Operações e tempo foram reportados separadamente.
