# Análise do ciclo de compras

Onde um pedido demorou mais? Esta ferramenta reconstrói eventos de compra fora de ordem, mede quatro intervalos em horas corridas e identifica o pedido que explica cada demora. Os três pedidos do exemplo são fictícios.

## Executar e testar

Na raiz deste projeto, com Python 3.12 ou superior:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m ciclo_compras --eventos dados/exemplo/eventos.csv --saida saidas/demo
Get-Content saidas/demo/pedidos.csv
.\.venv\Scripts\python.exe -m pytest
```

O módulo usa SQLite em memória e a biblioteca padrão em execução. Para testar sem instalar dependências, no PowerShell use `$env:PYTHONPATH="src"` e `python -m unittest discover -s tests`.

## Como ler os relatórios

| Pedido | Situação | Resultado |
|---|---|---|
| P100 | Encerrado | 26 horas, das quais 20 na entrega |
| P101 | Encerrado | 31 horas, das quais 24 na aprovação |
| P102 | Aprovado | 1 hora para aprovar, ainda aberto |

`resumo.csv` considera pedidos encerrados para calcular médias. A aprovação leva 14 horas em média, a entrega 12,5 e a mediana total é 28,5. O diretório `esperado/` contém as três saídas de referência. A etapa de conferência mede o tempo do recebimento até o encerramento.

## Reproduzir outro cenário

Copie `dados/exemplo/eventos.csv` e acrescente uma linha por marco com novo identificador de evento, ID do pedido e instante ISO 8601 com fuso. Use a sequência ABERTO, APROVADO, ENVIADO, RECEBIDO, ENCERRADO. Um prefixo válido representa um pedido em andamento. IDs idênticos são deduplicados. Conflitos ou saltos excluem o pedido da análise e aparecem com a linha de origem em `inconsistencias.csv`. Passe o caminho da cópia em `--eventos`.

O carregador e a CLI estão em `src/ciclo_compras/`. A consulta que mede os intervalos fica em `sql/intervalos.sql` dentro desse pacote. Cada execução regrava os três relatórios na pasta escolhida.
