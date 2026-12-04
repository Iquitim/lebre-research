# Reproduzir
Ambiente da execução: Python 3.12.16, NumPy 2.3.5, pandas 2.2.3. Use o commit do pré-registro ou seu descendente e mantenha o diretório dos protótipos no seu local original.

```bash
d=experiments/LEBRE-V0.56-PROTO-05
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
(cd "$d" && sha256sum -c FREEZE.sha256)
python "$d/test05.py"
python "$d/run05.py" synth "$d/sintetico.jsonl"
python "$d/run05.py" real "$d/desenvolvimento.jsonl"
python "$d/summary05.py" > /tmp/proto05_resultado.json
```

O sintético não usa fontes externas. A etapa de desenvolvimento real importa o [carregador do PROTO-04](../LEBRE-V0.56-PROTO-04/REPRODUZIR.md), que exige os mesmos quatro ZIPs CAMELS-CL e CSVs BDG2. Ela aceita só as séries já usadas de VAL-02 e verifica os hashes das fontes. Não é necessário abrir nenhuma série inédita.

Para verificar os resultados arquivados sem dados brutos, basta `python "$d/summary05.py"`: ele lê JSONL ou gzip, reconstitui a triagem e confirma as referências conservadas em relação ao PROTO-04. Os pesos 0,25 e 0,5 alteram a contribuição do M1 na saída, não a porcentagem de atualizações de RLS. A projeção compartilhada reproduz exatamente os pontos das três classes de execução no teste de invariantes; a projeção não é um backtest de cobertura de intervalos, que fica para etapa separada.
