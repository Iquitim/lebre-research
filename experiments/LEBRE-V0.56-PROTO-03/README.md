# v0.56, protótipo 03: D4-G (exploratório)

Esta candidata investiga o defeito de escala no M1 diagnosticado na
[segunda validação da D4](../LEBRE-V0.56-VAL-02/VAL2_RESULTADO.md). Ela reusa
o [protótipo 02](../LEBRE-V0.56-PROTO-02/) congelado, sem copiar ou modificar
seus arquivos. O núcleo B10, a M2 e a regra de atualização sob demanda da D4
não são redesenhados. O protótipo não altera o pacote publicado.

## Contrato e desenho

- **Causalidade da previsão:** a escala e o centro vêm exclusivamente de alvos
  já observados. A previsão não recebe o alvo corrente. Na seleção de entradas,
  o desvio-padrão do alvo tem piso relativo de 1% da sua magnitude RMS histórica
  e piso absoluto numérico de `1e-12` (na escala de entrada), além da estimativa
  de dispersão original.
- **Defesa durante a mudança de escala:** as coordenadas das defasagens do alvo
  são limitadas a ±16 *antes* de entrar no vetor do RLS. Isso cobre a primeira
  retomada mesmo quando a escala anterior continua no piso e o aprendizado está
  temporariamente em quarentena. As coordenadas de entradas exógenas não mudam.
- **Rebase após evidência repetida:** após três alvos aprendíveis consecutivos
  com distância do centro superior a 16 vezes a escala, adota-se como escala
  o menor desses três desvios (o máximo com a escala anterior é redundante sob
  o critério, mas deixa a monotonicidade explícita). Um desvio isolado não muda
  a escala. A quarentena explícita ou automática encerra a sequência; alvos
  ausentes não são entregues ao M1 pela API original. Recomeçam os coeficientes,
  a covariância, o limiar de surpresa e a sombra do M1. Não se reaproveitam pesos
  treinados em coordenadas diferentes. Reinicia-se também a evidência de
  despertar, sem forçar um especialista dormente a despertar.
- **Saída do M1:** restaura-se o recorte da v0.55 em torno da previsão do
  núcleo, `L ± 2 * max(raiz(erro_quadrático_do_núcleo), piso)`, usando
  estatísticas anteriores à previsão. A mistura global ainda pode usar a
  referência trivial da M2, portanto esse limite é do **especialista**, não um
  limite absoluto da previsão final.

Comandos a partir da raiz, em ambiente com NumPy e pytest:

```bash
python -m pytest -q experiments/LEBRE-V0.56-PROTO-03/tests
PYTHONPATH=experiments/LEBRE-V0.56-PROTO-03:experiments/LEBRE-V0.56-PROTO-02 python -c 'from m1guard import Lebre056Guarded; m = Lebre056Guarded(1); print(m.step([0.], 0.))'
```

Os testes usam somente séries sintéticas com semente fixa. Em um alvo zerado
que volta a variar (semente 0), a D4 passa de `6,7e13` numa coordenada do alvo e
o desvio interno do especialista chega a cerca de 261 vezes a escala de erro
do núcleo; a D4-G respeita os limites de 16 e 2, respectivamente. Nesse
sintético a **saída final** da D4 não explode: o teste instrumenta também o
M1 para detectar o mecanismo, e não pretende reproduzir o resultado do
medidor real. A verificação inclui o caso quase zero, persistência em meio
ao rebase, isolamento do núcleo, causalidade por prefixo, quarentena, pico
isolado e estado dormente.

## O que permanece em aberto

Os limites são hipóteses de desenho, não ótimos calibrados. A contagem de
operações adicionada é analítica e aproximada; não é benchmark. Limitar
temporariamente as defasagens e recomeçar a sombra pode atrasar adaptação.
Uma escala adaptada não diminui por este mecanismo; nova seleção de entradas
pode recalibrá-la. Não há garantia contra todas as fontes de
mal-condicionamento ou overflow em entradas extremas. A avaliação da D4
anterior continua reprovada. Esta candidata não foi validada em séries reais
novas, nem promovida. Antes de usar qualquer reserva, definir e congelar
protocolo novo, comparar D4-G com v0.55, D4 e proteção isolada, e medir
recuperação, extremos, custo e perda por família sem reutilizar validações
já consumidas como evidência confirmatória.
