"""
Check de Segurança: detecta buckets S3 sem bloqueio de acesso público.
Buckets públicos são a causa #1 de vazamento de dados na nuvem.
"""


def verificar(collector, buckets):
    """
    Recebe o collector (pra consultar cada bucket) e a lista de buckets.
    Retorna os buckets sem proteção de acesso público.
    """
    problemas = []

    for bucket in buckets:
        nome = bucket["Name"]
        config = collector.get_bucket_public_access(nome)

        # Se config é None OU algum bloqueio está desabilitado, é risco
        inseguro = False
        if config is None:
            inseguro = True
            motivo = "sem configuração de Block Public Access"
        else:
            # Os 4 bloqueios devem estar True pra ser seguro
            if not all([
                config.get("BlockPublicAcls", False),
                config.get("IgnorePublicAcls", False),
                config.get("BlockPublicPolicy", False),
                config.get("RestrictPublicBuckets", False),
            ]):
                inseguro = True
                motivo = "Block Public Access parcial ou desabilitado"

        if inseguro:
            problemas.append({
                "tipo": "S3 público",
                "severidade": "crítica",
                "recurso_id": nome,
                "nome": nome,
                "detalhe": motivo,
                "custo_mensal_usd": 0,
            })

    return {
        "check": "s3_publico",
        "categoria": "Segurança",
        "problemas_encontrados": len(problemas),
        "economia_potencial_usd": 0,
        "detalhes": problemas,
    }
