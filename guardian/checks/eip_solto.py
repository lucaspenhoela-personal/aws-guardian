"""
Check de FinOps: detecta Elastic IPs (EIPs) não associados.
Um EIP sem associação a instância ou interface de rede é cobrado
pela AWS (~$3.60/mês) como incentivo a não desperdiçar IPs públicos.
"""

# Custo aproximado de um EIP ocioso por mês (em dólares)
CUSTO_EIP_MES = 3.60


def verificar(addresses):
    """Recebe a lista de EIPs (do coletor) e retorna os ociosos."""
    problemas = []
    economia_total = 0.0

    for addr in addresses:
        # Se não tem 'AssociationId', o EIP não está associado a nada = ocioso
        if "AssociationId" not in addr:
            economia_total += CUSTO_EIP_MES

            nome = "sem-nome"
            for tag in addr.get("Tags", []):
                if tag["Key"] == "Name":
                    nome = tag["Value"]

            problemas.append({
                "tipo": "Elastic IP ocioso",
                "severidade": "alta",
                "recurso_id": addr.get("AllocationId", addr.get("PublicIp", "?")),
                "nome": nome,
                "detalhe": f"EIP {addr.get('PublicIp', '?')} sem associação",
                "custo_mensal_usd": round(CUSTO_EIP_MES, 2),
            })

    return {
        "check": "eip_solto",
        "categoria": "FinOps",
        "problemas_encontrados": len(problemas),
        "economia_potencial_usd": round(economia_total, 2),
        "detalhes": problemas,
    }
