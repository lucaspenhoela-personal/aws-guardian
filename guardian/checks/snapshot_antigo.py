"""
Check de FinOps: detecta snapshots EBS antigos.
Snapshots acumulam ao longo do tempo e raramente são limpos.
Aqui consideramos 'antigo' qualquer snapshot com mais de 90 dias.
"""
from datetime import datetime, timezone

# Snapshots mais velhos que isso (em dias) são sinalizados
DIAS_LIMITE = 90
# Custo aproximado de snapshot por GB/mês (em dólares)
PRECO_GB_MES = 0.05


def verificar(snapshots):
    """Recebe a lista de snapshots (do coletor) e retorna os antigos."""
    problemas = []
    economia_total = 0.0
    agora = datetime.now(timezone.utc)

    for snap in snapshots:
        # Calcula a idade do snapshot em dias
        criado_em = snap["StartTime"]
        idade_dias = (agora - criado_em).days

        if idade_dias > DIAS_LIMITE:
            tamanho_gb = snap.get("VolumeSize", 0)
            custo_mensal = tamanho_gb * PRECO_GB_MES
            economia_total += custo_mensal

            problemas.append({
                "tipo": "Snapshot antigo",
                "severidade": "baixa",
                "recurso_id": snap["SnapshotId"],
                "nome": snap.get("Description", "sem-descrição")[:40],
                "detalhe": f"Snapshot de {idade_dias} dias ({tamanho_gb} GB)",
                "custo_mensal_usd": round(custo_mensal, 2),
            })

    return {
        "check": "snapshot_antigo",
        "categoria": "FinOps",
        "problemas_encontrados": len(problemas),
        "economia_potencial_usd": round(economia_total, 2),
        "detalhes": problemas,
    }
