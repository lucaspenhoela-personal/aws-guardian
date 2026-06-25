"""
Gera um relatório HTML visual (dashboard) a partir dos resultados.
"""
from datetime import datetime


def _cor_score(score):
    """Retorna uma cor baseada no score."""
    if score >= 90:
        return "#22c55e"  # verde
    elif score >= 70:
        return "#84cc16"  # verde-limão
    elif score >= 50:
        return "#f59e0b"  # laranja
    return "#ef4444"      # vermelho


def _cor_severidade(sev):
    cores = {
        "crítica": "#ef4444",
        "alta": "#f59e0b",
        "média": "#3b82f6",
        "baixa": "#6b7280",
    }
    return cores.get(sev, "#6b7280")


def gerar(resultados, score_info, pasta="reports"):
    """Gera o relatório HTML e retorna o caminho do arquivo."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    nome = f"{pasta}/guardian_dashboard_{timestamp}.html"
    agora = datetime.now().strftime("%d/%m/%Y às %H:%M")

    score = score_info["score"]
    rotulo = score_info["rotulo"]
    cont = score_info["contagem_severidade"]
    cor = _cor_score(score)

    total_economia = sum(r["economia_potencial_usd"] for r in resultados)
    total_problemas = sum(r["problemas_encontrados"] for r in resultados)

    # Monta as linhas da tabela de problemas
    linhas = ""
    for r in resultados:
        for p in r["detalhes"]:
            cor_sev = _cor_severidade(p["severidade"])
            custo = f"${p['custo_mensal_usd']}" if p["custo_mensal_usd"] > 0 else "-"
            linhas += f"""
            <tr>
                <td><span class="badge" style="background:{cor_sev}">{p['severidade'].upper()}</span></td>
                <td>{r['categoria']}</td>
                <td>{r.get('regiao', '-')}</td>
                <td><code>{p['recurso_id']}</code></td>
                <td>{p['detalhe']}</td>
                <td>{custo}</td>
            </tr>"""

    if not linhas:
        linhas = '<tr><td colspan="6" style="text-align:center;padding:30px;color:#22c55e">✓ Nenhum problema encontrado — conta otimizada e segura!</td></tr>'

    html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>AWS Guardian - Relatório de Auditoria</title>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif; background:#0f172a; color:#e2e8f0; padding:30px; }}
.container {{ max-width:1100px; margin:0 auto; }}
header {{ text-align:center; margin-bottom:30px; }}
header h1 {{ font-size:2em; color:#fff; }}
header p {{ color:#94a3b8; margin-top:5px; }}
.cards {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(200px,1fr)); gap:20px; margin-bottom:30px; }}
.card {{ background:#1e293b; border-radius:12px; padding:24px; text-align:center; }}
.card .valor {{ font-size:2.5em; font-weight:bold; }}
.card .label {{ color:#94a3b8; margin-top:5px; font-size:0.9em; }}
.score-circle {{ width:120px; height:120px; border-radius:50%; margin:0 auto 10px; display:flex; align-items:center; justify-content:center; font-size:2.5em; font-weight:bold; color:#fff; }}
table {{ width:100%; border-collapse:collapse; background:#1e293b; border-radius:12px; overflow:hidden; }}
th {{ background:#334155; padding:14px; text-align:left; font-size:0.85em; text-transform:uppercase; color:#cbd5e1; }}
td {{ padding:14px; border-top:1px solid #334155; font-size:0.9em; }}
code {{ background:#0f172a; padding:3px 8px; border-radius:4px; font-size:0.85em; color:#38bdf8; }}
.badge {{ padding:3px 10px; border-radius:20px; color:#fff; font-size:0.75em; font-weight:bold; }}
footer {{ text-align:center; margin-top:30px; color:#64748b; font-size:0.85em; }}
</style>
</head>
<body>
<div class="container">
    <header>
        <h1>🛡️ AWS Guardian</h1>
        <p>Relatório de Auditoria de Custos e Segurança · {agora}</p>
    </header>

    <div class="cards">
        <div class="card">
            <div class="score-circle" style="background:{cor}">{score}</div>
            <div class="label">Score de Saúde · {rotulo}</div>
        </div>
        <div class="card">
            <div class="valor" style="color:#ef4444">{total_problemas}</div>
            <div class="label">Problemas Encontrados</div>
        </div>
        <div class="card">
            <div class="valor" style="color:#22c55e">${round(total_economia,2)}</div>
            <div class="label">Economia Potencial / mês</div>
        </div>
        <div class="card">
            <div class="valor" style="color:#f59e0b">{cont['crítica']}</div>
            <div class="label">Problemas Críticos</div>
        </div>
    </div>

    <table>
        <thead>
            <tr>
                <th>Severidade</th>
                <th>Categoria</th>
                <th>Região</th>
                <th>Recurso</th>
                <th>Detalhe</th>
                <th>Custo/mês</th>
            </tr>
        </thead>
        <tbody>{linhas}
        </tbody>
    </table>

    <footer>
        Gerado por AWS Guardian · Lucas Ribeiro Penhoela<br>
        Auditoria em modo somente-leitura
    </footer>
</div>
</body>
</html>"""

    with open(nome, "w", encoding="utf-8") as f:
        f.write(html)
    return nome
