# LEBRE: protótipo 04, confiança do M1 na retomada
**Experimental, sem promoção.** Protege apenas a previsão emitida após um positivo sucedido a um período de inatividade observada. O ajuste do M1 segue em sombra, a combinação M2 continua aprendendo nas mesmas condições e o intervalo acompanha a previsão efetivamente emitida. Nada no pacote estável muda.

- [Plano antes dos testes](TEST_PLAN.md)
- [Implementação](prototype.py) e [testes de estado](test_proto04.py)
- [Relatório de desenvolvimento](RELATORIO.md), [métricas resumidas](RESULTADO.json) e [reprodução](REPRODUZIR.md)

A reserva final usada na reprovação da D4-clip **não foi aberta** neste experimento. As duas famílias reais são compostas de séries já usadas em VAL-02; não confundir com uma validação inédita.
