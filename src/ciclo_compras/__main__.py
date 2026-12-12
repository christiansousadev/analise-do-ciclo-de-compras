import argparse
import csv
import sqlite3
import statistics
from collections import defaultdict
from contextlib import closing
from datetime import datetime
from pathlib import Path

ETAPAS = ("ABERTO", "APROVADO", "ENVIADO", "RECEBIDO", "ENCERRADO")
CAMPOS = ("evento_id", "pedido_id", "etapa", "ocorrido_em")
DURACOES = ("aprovacao_h", "despacho_h", "entrega_h", "conferencia_h", "total_h")


def ler(arquivo):
    pedidos = defaultdict(list)
    problemas = defaultdict(list)
    vistos = {}
    with arquivo.open(encoding="utf-8-sig", newline="") as origem:
        leitor = csv.DictReader(origem)
        if not set(CAMPOS).issubset(leitor.fieldnames or []):
            raise ValueError("Cabeçalho incompleto. Obrigatórios: " + ", ".join(CAMPOS))
        for linha, bruto in enumerate(leitor, 2):
            eid, pedido, etapa, data = (bruto[c] or "" for c in CAMPOS)
            try:
                if not eid.strip() or not pedido.strip():
                    raise ValueError("Identificador vazio")
                instante = datetime.fromisoformat(data)
                if instante.utcoffset() is None:
                    raise ValueError("Informe o fuso no horário do evento")
                posicao = ETAPAS.index(etapa)
                dados = pedido, posicao, instante.timestamp()
            except ValueError as erro:
                problemas[pedido].append((linha, str(erro)))
                continue
            if eid in vistos:
                anterior, origem_linha = vistos[eid]
                if anterior != dados:
                    problemas[anterior[0]].append((origem_linha, f"ID conflitante: {eid}"))
                    problemas[pedido].append((linha, f"ID conflitante: {eid}"))
                continue
            vistos[eid] = dados, linha
            pedidos[pedido].append((*dados[1:], linha))
    return pedidos, problemas


def escrever(destino, nome, cabecalho, registros):
    with (destino / nome).open("w", encoding="utf-8", newline="") as arquivo:
        gravador = csv.writer(arquivo, lineterminator="\n")
        gravador.writerow(cabecalho)
        gravador.writerows(registros)


def analisar(arquivo, destino):
    pedidos, problemas = ler(arquivo)
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE eventos(pedido_id TEXT, pos INTEGER, instante REAL)")
        for pedido, eventos in pedidos.items():
            eventos.sort(key=lambda e: (e[1], e[0]))
            if [e[0] for e in eventos] != list(range(len(eventos))):
                problemas[pedido].append((eventos[0][2], "Sequência de etapas inválida"))
            if pedido not in problemas:
                db.executemany("INSERT INTO eventos VALUES(?,?,?)",
                               [(pedido, pos, ts) for pos, ts, _ in eventos])
        consulta = Path(__file__).with_name("sql") / "intervalos.sql"
        dados = [(r[0], ETAPAS[r[1]], *r[2:]) for r in db.execute(consulta.read_text())]
    encerrados = [r for r in dados if r[1] == "ENCERRADO"]
    resumo = [("concluidos", len(encerrados)), ("abertos", len(dados) - len(encerrados))]
    for i, nome in enumerate(DURACOES[:-1], 2):
        resumo.append(("media_" + nome, statistics.mean(r[i] for r in encerrados) if encerrados else None))
    resumo.append(("mediana_total_h", statistics.median(r[-1] for r in encerrados) if encerrados else None))
    destino.mkdir(parents=True, exist_ok=True)
    escrever(destino, "pedidos.csv", ("pedido_id", "etapa_atual", *DURACOES), dados)
    escrever(destino, "resumo.csv", ("indicador", "valor"), resumo)
    escrever(destino, "inconsistencias.csv", ("pedido_id", "linha", "motivo"),
             ((p, n, motivo) for p in sorted(problemas) for n, motivo in sorted(set(problemas[p]))))


def main():
    parser = argparse.ArgumentParser(description="Mede o ciclo dos pedidos em horas corridas.")
    parser.add_argument("--eventos", required=True, type=Path)
    parser.add_argument("--saida", required=True, type=Path)
    args = parser.parse_args()
    try:
        analisar(args.eventos, args.saida)
    except (OSError, ValueError) as erro:
        parser.exit(1, f"Falha na leitura: {erro}\n")
    print(f"Relatórios disponíveis em {args.saida}")


if __name__ == "__main__":
    main()
