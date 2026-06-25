"""
Check de Segurança: detecta usuários IAM sem MFA (autenticação de 2 fatores).
Usuários sem MFA são alvos fáceis — uma senha vazada compromete a conta.
"""


def verificar(collector, users):
    """Recebe o collector (pra checar MFA) e a lista de usuários IAM."""
    problemas = []

    for user in users:
        username = user["UserName"]
        tem_mfa = collector.user_has_mfa(username)

        if not tem_mfa:
            problemas.append({
                "tipo": "IAM sem MFA",
                "severidade": "alta",
                "recurso_id": username,
                "nome": username,
                "detalhe": "Usuário IAM sem dispositivo MFA configurado",
                "custo_mensal_usd": 0,
            })

    return {
        "check": "iam_sem_mfa",
        "categoria": "Segurança",
        "problemas_encontrados": len(problemas),
        "economia_potencial_usd": 0,
        "detalhes": problemas,
    }
