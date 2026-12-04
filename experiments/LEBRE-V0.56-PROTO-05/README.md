# LEBRE: PROTO-05, confiança graduada na retomada
Protótipo de pesquisa, não promoção. A D4-clip mantém o núcleo, o especialista M1, a mistura M2 e os respectivos estados de aprendizagem. Após uma observação positiva isolada sucedida a 24 zeros válidos, a saída usa apenas parte da contribuição do M1 enquanto a retomada ainda não foi confirmada. O intervalo acompanha o ponto emitido.

- [Plano e critérios](TEST_PLAN.md) · [Implementação](graded.py) · [Testes](test05.py).
- [Relatório](RELATORIO.md) · [Agregados](RESULTADO.json) · [Reprodução](REPRODUZIR.md).

O desenho compara bloqueio binário, meia participação constante e a regra primária graduada, com D4-clip como controle. 432 cenários sintéticos e 50 séries reais já usadas. Não há dados brutos neste diretório, nova validação independente, ou alteração do pacote.
