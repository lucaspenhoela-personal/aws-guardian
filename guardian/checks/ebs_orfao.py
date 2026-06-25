"""
Check de FinOps: detecta volumes EBS órfãos (sem instância anexada).
Um volume com status 'available' não está conectado a nenhuma instância
mas continua sendo cobrado.
"""

# Preço aproximado do EBS gp3 por GB/mês em us-east-1 (em dólares)
PRECO_GB_MES = 0.08


def verificar(volumes):
    """
    Recebe a lista de volumes (do coletor) e retorna os problemas encontrados.

    Cada problema é um dicionário com informações úteis pro relatório.
    """
    problemas = []
    economia_total = 0.0

    for vol in volumes:
        # Volume 'available' = não está anexado a nenhuma instância = órfão
        if vol["State"] == "available":
            tamanho_gb = vol["Size"]
            custo_mensal = tamanho_gb * PRECO_GB_MES
            economia_total += custo_mensal

            # Tenta pegar o nome do volume das tags (se tiver)
            nome = "sem-nome"
            for tag in vol.get("Tags", []):
                if tag["Key"] == "Name":
                    nome = tag["Value"]

            problemas.append({
                "tipo": "EBS órfão",
                "severidade": "média",
                "recurso_id": vol["VolumeId"],
                "nome": nome,
                "detalhe": f"Volume {tamanho_gb} GB sem instância anexada",
                "custo_mensal_usd": round(custo_mensal, 2),
            })

    return {
        "check": "ebs_orfao",
        "categoria": "FinOps",
        "problemas_encontrados": len(problemas),
        "economia_potencial_usd": round(economia_total, 2),
        "detalhes": problemas,
    }
