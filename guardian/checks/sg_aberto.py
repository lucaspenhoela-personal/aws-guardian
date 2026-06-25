"""
Check de Segurança: detecta Security Groups com portas sensíveis
abertas pro mundo inteiro (0.0.0.0/0).
SSH (22) e RDP (3389) abertos pro mundo são risco crítico de invasão.
"""

# Portas consideradas sensíveis se abertas pro mundo
PORTAS_SENSIVEIS = {
    22: "SSH",
    3389: "RDP",
    3306: "MySQL",
    5432: "PostgreSQL",
    27017: "MongoDB",
    6379: "Redis",
}


def verificar(security_groups):
    """Recebe os security groups (do coletor EC2) e retorna os perigosos."""
    problemas = []

    for sg in security_groups:
        for regra in sg.get("IpPermissions", []):
            # Pega a faixa de portas da regra
            porta_inicio = regra.get("FromPort")
            porta_fim = regra.get("ToPort")

            # Verifica se alguma origem é 0.0.0.0/0 (mundo inteiro)
            aberto_pro_mundo = any(
                ip_range.get("CidrIp") == "0.0.0.0/0"
                for ip_range in regra.get("IpRanges", [])
            )

            if aberto_pro_mundo and porta_inicio is not None:
                # Verifica se alguma porta sensível está nessa faixa
                for porta, servico in PORTAS_SENSIVEIS.items():
                    if porta_inicio <= porta <= porta_fim:
                        problemas.append({
                            "tipo": "Security Group aberto",
                            "severidade": "crítica",
                            "recurso_id": sg["GroupId"],
                            "nome": sg.get("GroupName", "sem-nome"),
                            "detalhe": f"Porta {porta} ({servico}) aberta para 0.0.0.0/0",
                            "custo_mensal_usd": 0,
                        })

    return {
        "check": "sg_aberto",
        "categoria": "Segurança",
        "problemas_encontrados": len(problemas),
        "economia_potencial_usd": 0,
        "detalhes": problemas,
    }
