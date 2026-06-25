"""
AWS Guardian - Auditor de Custos e Segurança AWS
Ponto de entrada principal.

Autor: Lucas Ribeiro Penhoela
"""
from guardian.collectors.ec2_collector import EC2Collector
from guardian.collectors.security_collector import SecurityCollector
from guardian.checks import ebs_orfao, eip_solto, snapshot_antigo
from guardian.checks import s3_publico, sg_aberto, iam_sem_mfa
from guardian import score, relatorios, relatorio_html

REGIOES = ["us-east-1", "sa-east-1"]


def auditar_finops_regiao(regiao):
    print(f"[*] Auditando região: {regiao}")
    coletor = EC2Collector(region=regiao)
    volumes = coletor.get_volumes()
    addresses = coletor.get_addresses()
    snapshots = coletor.get_snapshots()
    security_groups = coletor.get_security_groups()
    print(f"    {len(volumes)} volumes | {len(addresses)} EIPs | "
          f"{len(snapshots)} snapshots | {len(security_groups)} SGs")
    resultados = [
        ebs_orfao.verificar(volumes),
        eip_solto.verificar(addresses),
        snapshot_antigo.verificar(snapshots),
        sg_aberto.verificar(security_groups),
    ]
    for r in resultados:
        r["regiao"] = regiao
    return resultados


def auditar_seguranca_global():
    print("[*] Auditando segurança global (S3, IAM)...")
    coletor = SecurityCollector()
    buckets = coletor.get_buckets()
    users = coletor.get_users()
    print(f"    {len(buckets)} buckets S3 | {len(users)} usuários IAM")
    resultados = [
        s3_publico.verificar(coletor, buckets),
        iam_sem_mfa.verificar(coletor, users),
    ]
    for r in resultados:
        r["regiao"] = "global"
    return resultados


def main():
    print("=" * 60)
    print("  AWS GUARDIAN - Auditoria de Custos e Segurança")
    print("=" * 60)
    print()

    todos = []
    for regiao in REGIOES:
        todos.extend(auditar_finops_regiao(regiao))
        print()
    todos.extend(auditar_seguranca_global())
    print()

    # Calcula o score
    score_info = score.calcular(todos)

    # ===== RESUMO =====
    print("=" * 60)
    print("  RESUMO DA AUDITORIA")
    print("=" * 60)
    total_problemas = sum(r["problemas_encontrados"] for r in todos)
    total_economia = sum(r["economia_potencial_usd"] for r in todos)
    cont = score_info["contagem_severidade"]

    print(f"  SCORE DE SAÚDE: {score_info['score']}/100 ({score_info['rotulo']})")
    print(f"  Problemas: {total_problemas} "
          f"(crítica:{cont['crítica']} alta:{cont['alta']} "
          f"média:{cont['média']} baixa:{cont['baixa']})")
    print(f"  Economia potencial: ${round(total_economia, 2)}/mês "
          f"(${round(total_economia * 12, 2)}/ano)")
    print("=" * 60)
    print()

    # ===== GERAR RELATÓRIOS =====
    print("[*] Gerando relatórios...")
    arq_json = relatorios.gerar_json(todos, score_info)
    arq_csv = relatorios.gerar_csv(todos)
    arq_html = relatorio_html.gerar(todos, score_info)
    print(f"    JSON: {arq_json}")
    print(f"    CSV:  {arq_csv}")
    print(f"    HTML: {arq_html}")
    print()
    print(f"  Abra o HTML no navegador pra ver o dashboard:")
    print(f"  {arq_html}")
    print()


if __name__ == "__main__":
    main()
