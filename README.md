# Purchase order cycle analysis

[![Ler em português (PT-BR)](docs/readme-pt-br.svg)](README.pt-BR.md)

**Where did the extra five hours go?** P101 closed in 31 hours, compared with 26 for P100. Delivery was actually 15 hours faster. The difference came from an extra 20 hours waiting for approval.

This Python CLI reconstructs out-of-order purchasing events and measures elapsed hours between milestones. All three orders are fictional. SQLite runs in memory and the application requires only the Python standard library at runtime.

![Elapsed hours by stage for P100 and P101, with one hour recorded for the open order P102](docs/report.svg)

*The bars show the stage durations in [pedidos.csv](esperado/pedidos.csv). Blank intervals are still pending.*

## Run it locally

Use Python 3.12 or later. In PowerShell, start in the repository root. The editable install includes the development tools.

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m ciclo_compras --eventos dados/exemplo/eventos.csv --saida saidas/demo
Get-Content saidas/demo/pedidos.csv
Get-Content saidas/demo/resumo.csv
.\.venv\Scripts\python.exe -m pytest -q
~~~

For an offline run without installing dependencies, set `$env:PYTHONPATH = "src"` in the current PowerShell session. Run the same module with `python` and use `python -m unittest discover -s tests` for the tests.

## Read the three reports

Each run replaces the CSVs in the selected output directory. Compare them with the [reference files](esperado/).

| File | What to inspect |
|---|---|
| `pedidos.csv` | Stage durations for each valid order. P102 has reached `APROVADO` and has no total yet. |
| `resumo.csv` | Two closed orders and one open order. Average approval takes 14 h, average delivery takes 12.5 h and the median cycle is 28.5 h. |
| `inconsistencias.csv` | Order ID, source line and reason for each problem. The supplied input produces only the header. |

Only completed orders contribute to averages and the median. The four intervals cover approval, dispatch, delivery and final verification. Verification starts on receipt and ends when the order closes. Durations include nights and weekends.

## Try a different event stream

1. Copy [eventos.csv](dados/exemplo/eventos.csv) and keep its header. Supply a unique `evento_id`, a `pedido_id`, an `etapa` and a timezone-aware ISO 8601 timestamp in `ocorrido_em`.
2. Use the sequence `ABERTO → APROVADO → ENVIADO → RECEBIDO → ENCERRADO`. A valid prefix represents an open order. File order does not matter.
3. Remove the approval event from a completed order and pass the new file to `--eventos`. The order should move to the exception report.

The [loader](src/ciclo_compras/__main__.py) collapses repeated event IDs with the same data. Conflicting IDs or gaps exclude the affected orders. The [SQL query](src/ciclo_compras/sql/intervalos.sql) calculates durations. The [tests](tests/test_ciclo.py) compare the reports with the references and exercise conflicts and missing stages.

---

[**Developer Christian Sousa**](https://christiansousa.dev)
