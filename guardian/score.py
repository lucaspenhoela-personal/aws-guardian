"""
Calcula um score de saúde da conta (0-100) baseado nos problemas encontrados.
Cada problema desconta pontos conforme a severidade.
"""

# Quantos pontos cada nível de severidade desconta
PESO_SEVERIDADE = {
    "crítica": 15,
    "alta": 10,
    "média": 5,
    "baixa": 2,
}


def calcular(resultados):
    """
    Recebe a lista de resultados dos checks e retorna o score (0-100)
    mais uma contagem de problemas por severidade.
    """
    score = 100
    contagem = {"crítica": 0, "alta": 0, "média": 0, "baixa": 0}

    for resultado in resultados:
        for problema in resultado["detalhes"]:
            sev = problema["severidade"]
            if sev in contagem:
                contagem[sev] += 1
                score -= PESO_SEVERIDADE.get(sev, 0)

    # O score não pode ser negativo
    score = max(score, 0)

    # Define um "rótulo" pro score
    if score >= 90:
        rotulo = "Excelente"
    elif score >= 70:
        rotulo = "Bom"
    elif score >= 50:
        rotulo = "Atenção"
    else:
        rotulo = "Crítico"

    return {
        "score": score,
        "rotulo": rotulo,
        "contagem_severidade": contagem,
    }
