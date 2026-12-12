# Análise do ciclo de compras

[![Read in English](docs/readme-en.svg)](README.md)

**De onde vieram as cinco horas a mais?** O pedido P101 foi encerrado em 31 horas, contra 26 do P100. A entrega foi 15 horas mais rápida, mas a aprovação demorou 20 horas a mais.

Esta ferramenta em Python reconstrói eventos de compra fora de ordem e mede horas corridas entre etapas. Os três pedidos são fictícios. A execução usa apenas a biblioteca padrão do Python e SQLite em memória.

![Horas por etapa de P100 e P101 e uma hora registrada no pedido aberto P102](docs/relatorio.svg)

*As barras representam as durações em [pedidos.csv](esperado/pedidos.csv). Os intervalos em branco ainda estão pendentes.*

## Executar localmente

Use Python 3.12 ou superior. Abra o PowerShell na raiz do repositório. A instalação editável inclui as ferramentas de desenvolvimento.

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m ciclo_compras --eventos dados/exemplo/eventos.csv --saida saidas/demo
Get-Content saidas/demo/pedidos.csv
Get-Content saidas/demo/resumo.csv
.\.venv\Scripts\python.exe -m pytest -q
~~~

Para executar offline sem instalar dependências, defina `$env:PYTHONPATH = "src"` na sessão atual do PowerShell. Rode o mesmo módulo com `python` e use `python -m unittest discover -s tests` para testar.

## Ler os três relatórios

Cada execução substitui os CSVs da pasta de saída. Compare-os com os [arquivos de referência](esperado/).

| Arquivo | O que conferir |
|---|---|
| `pedidos.csv` | Duração de cada etapa por pedido válido. P102 chegou a `APROVADO` e ainda não tem total. |
| `resumo.csv` | Dois pedidos encerrados e um aberto. A aprovação leva 14 h em média, a entrega leva 12,5 h e a mediana do ciclo é 28,5 h. |
| `inconsistencias.csv` | ID do pedido, linha de origem e motivo de cada problema. A entrada fornecida gera apenas o cabeçalho. |

Somente pedidos encerrados entram nas médias e na mediana. Os quatro intervalos medem aprovação, despacho, entrega e conferência final. A conferência começa no recebimento e termina no encerramento. O tempo inclui noites e fins de semana.

## Experimentar outra sequência de eventos

1. Copie [eventos.csv](dados/exemplo/eventos.csv) e mantenha o cabeçalho. Informe um `evento_id` único, o `pedido_id`, a `etapa` e a data e hora ISO 8601 com fuso em `ocorrido_em`.
2. Use a sequência `ABERTO → APROVADO → ENVIADO → RECEBIDO → ENCERRADO`. Uma sequência inicial válida representa um pedido em andamento. A ordem no arquivo é livre.
3. Remova o evento de aprovação de um pedido encerrado e passe o novo arquivo em `--eventos`. O pedido deve aparecer no relatório de inconsistências.

O [carregador](src/ciclo_compras/__main__.py) elimina repetições do mesmo ID de evento com dados iguais. IDs conflitantes ou saltos de etapa excluem os pedidos afetados. A [consulta SQL](src/ciclo_compras/sql/intervalos.sql) calcula os intervalos. Os [testes](tests/test_ciclo.py) comparam os relatórios às referências e verificam conflitos e etapas ausentes.

---

[**Desenvolvedor Christian Sousa**](https://christiansousa.dev)
