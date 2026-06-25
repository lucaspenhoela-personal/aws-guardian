"""
Gera relatórios em múltiplos formatos a partir dos resultados da auditoria.
"""
import json
import csv
from datetime import datetime


def _timestamp():
    """Retorna um carimbo de data/hora pra nomear os arquivos."""
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def gerar_json(resultados, score_info, pasta="reports"):
    """Gera um relatório JSON completo (ideal pra integração)."""
    nome = f"{pasta}/guardian_report_{_timestamp()}.json"
    dados = {
        "gerado_em": datetime.now().isoformat(),
        "score": score_info,
        "resultados": resultados,
    }
    with open(nome, "w", encoding="utf-8") as f:
        json.dump(dados, f, indent=2, ensure_ascii=False)
    return nome


def gerar_csv(resultados, pasta="reports"):
    """Gera um relatório CSV com todos os problemas (ideal pro Excel)."""
    nome = f"{pasta}/guardian_report_{_timestamp()}.csv"
    with open(nome, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        # Cabeçalho
        writer.writerow([
            "Regiao", "Categoria", "Check", "Severidade",
            "Recurso", "Detalhe", "Custo Mensal USD"
        ])
        # Uma linha por problema
        for r in resultados:
            for p in r["detalhes"]:
                writer.writerow([
                    r.get("regiao", "-"),
                    r["categoria"],
                    r["check"],
                    p["severidade"],
                    p["recurso_id"],
                    p["detalhe"],
                    p["custo_mensal_usd"],
                ])
    return nome
