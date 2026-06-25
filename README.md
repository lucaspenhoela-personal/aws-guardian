# AWS Guardian — Auditor de Custos e Segurança

> Ferramenta de auditoria automatizada que varre uma conta AWS em modo somente-leitura, identifica desperdício de custos (FinOps) e violações de segurança (Compliance), atribui um score de saúde e gera relatórios em múltiplos formatos.

**Status:** Concluído · **Linguagem:** Python (boto3) · **IaC:** Terraform · **Custo:** $0

## Por que este projeto existe

Empresas desperdiçam em média 30% do gasto em cloud e acumulam configurações inseguras sem perceber. Auditoria manual é lenta e cara. O Guardian automatiza essa varredura: em segundos, identifica recursos órfãos custando dinheiro à toa e brechas de segurança que expõem a empresa — entregando um score único e relatórios que tanto engenheiros quanto gestores entendem.

## O que ele detecta

### FinOps (desperdício de custo)
| Check | O que detecta |
|-------|---------------|
| **EBS órfão** | Volumes sem instância anexada (pagando à toa) |
| **EIP solto** | Elastic IPs alocados e não usados (~$3.60/mês cada) |
| **Snapshot antigo** | Snapshots com mais de 90 dias acumulando custo |

### Segurança (compliance)
| Check | O que detecta |
|-------|---------------|
| **S3 público** | Buckets sem Block Public Access (risco de vazamento) |
| **Security Group aberto** | Portas sensíveis (SSH, RDP, bancos) abertas para 0.0.0.0/0 |
| **IAM sem MFA** | Usuários sem autenticação de dois fatores |

## Arquitetura

```
                  [guardian.py]  (orquestrador)
                         │
          ┌──────────────┴───────────────┐
          ↓                               ↓
   [Collectors]                      [Checks]
   ec2_collector                     finops: ebs, eip, snapshot
   security_collector                seguranca: s3, sg, iam
          │                               │
          └──────────────┬───────────────┘
                         ↓
              [score] → calcula 0-100
                         ↓
              [relatórios] → JSON + CSV + HTML
```

**Design modular:** coletores (buscam dados) são separados dos checks (analisam). Adicionar um novo check não exige tocar no resto — basta criar o módulo e registrá-lo no orquestrador.

## Decisões técnicas

**Modo somente-leitura por princípio.** O Guardian apenas detecta — nunca modifica nem remove recursos. Um auditor com poder de deletar é perigoso em produção. As permissões IAM necessárias (em `guardian-iam-policy.json`) são exclusivamente de leitura (`Describe*`, `List*`, `Get*`), seguindo o princípio do menor privilégio.

**Multi-região.** Recursos problemáticos frequentemente se escondem em regiões esquecidas. O Guardian varre múltiplas regiões configuráveis, não apenas a padrão.

**Paginação em todas as coletas.** Contas reais têm centenas de recursos; a API da AWS limita resultados por chamada. Todos os coletores usam paginadores do boto3 pra não perder dados em contas grandes.

**Score de saúde ponderado.** Cada problema desconta pontos conforme a severidade (crítica: -15, alta: -10, média: -5, baixa: -2). Transforma "N problemas" num número único de 0-100 que comunica o estado da conta instantaneamente.

**Separação coletor/check.** Coletores só falam com a AWS; checks só analisam dados. Isso permite testar a lógica de detecção com dados simulados, sem precisar de uma conta AWS.

## Como usar

### Pré-requisitos

- Python 3.12+
- AWS CLI configurada (`aws configure`) com permissões de leitura
- (Opcional) Terraform 1.5+ para a demonstração

### Instalação

```bash
# Clonar e entrar no projeto
git clone git@github.com:lucaspenhoela-personal/aws-guardian.git
cd aws-guardian

# Criar e ativar ambiente virtual
python -m venv venv
source venv/Scripts/activate    # Windows (Git Bash)
# source venv/bin/activate       # Linux/Mac

# Instalar dependências
pip install -r requirements.txt
```

### Rodar a auditoria

```bash
python guardian.py
```

O Guardian varre a conta, exibe o resumo no terminal e gera três relatórios em `reports/`:
- `guardian_report_*.json` — dados estruturados (integração)
- `guardian_report_*.csv` — planilha (análise no Excel)
- `guardian_dashboard_*.html` — dashboard visual (abrir no navegador)

## Demonstração com Terraform

Para ver o Guardian detectando problemas reais, o diretório `terraform-demo/` provisiona recursos inseguros **de propósito** (volume órfão, EIP solto, Security Group aberto):

```bash
cd terraform-demo
terraform init
terraform apply          # cria os recursos problemáticos

cd ..
python guardian.py       # o Guardian detecta tudo

cd terraform-demo
terraform destroy        # SEMPRE destruir após a demonstração
```

Custo da demonstração: praticamente zero (recursos vivem apenas alguns minutos).

## Permissões IAM mínimas

O arquivo `guardian-iam-policy.json` contém a policy de least privilege necessária. Todas as ações são somente-leitura:

```json
{
  "Action": [
    "ec2:DescribeVolumes", "ec2:DescribeAddresses",
    "ec2:DescribeSnapshots", "ec2:DescribeSecurityGroups",
    "s3:ListAllMyBuckets", "s3:GetBucketPublicAccessBlock",
    "iam:ListUsers", "iam:ListMFADevices"
  ]
}
```

## Estrutura do projeto

```
aws-guardian/
├── guardian.py                      # orquestrador principal
├── requirements.txt
├── guardian-iam-policy.json         # IAM least privilege
├── guardian/
│   ├── collectors/
│   │   ├── ec2_collector.py         # coleta EC2/EBS
│   │   └── security_collector.py    # coleta S3/IAM
│   ├── checks/
│   │   ├── ebs_orfao.py
│   │   ├── eip_solto.py
│   │   ├── snapshot_antigo.py
│   │   ├── s3_publico.py
│   │   ├── sg_aberto.py
│   │   └── iam_sem_mfa.py
│   ├── score.py                     # cálculo do score de saúde
│   ├── relatorios.py                # geração JSON/CSV
│   └── relatorio_html.py            # dashboard HTML
├── terraform-demo/                  # recursos de demonstração
│   ├── provider.tf
│   └── main.tf
└── reports/                         # relatórios gerados (gitignored)
```

## O que aprendi

**boto3 e a API da AWS.** Cada serviço (EC2, S3, IAM) tem um cliente boto3 próprio, com paginação e estruturas de resposta diferentes. Aprendi a navegar a documentação e tratar as respostas de forma consistente.

**Separação de responsabilidades importa.** Dividir coletores de checks fez o código escalável — adicionar o sexto check foi trivial porque a arquitetura já estava pronta. Acoplar tudo num script só teria virado um monstro impossível de manter.

**Segurança como decisão de design, não acessório.** Restringir o Guardian a somente-leitura e documentar as permissões mínimas não foi detalhe — foi escolha consciente que torna a ferramenta segura de rodar em produção.

**Apresentação de dados é metade do valor.** A mesma informação vira JSON pra máquina, CSV pra analista e HTML pra gestor. Um score único de 0-100 comunica mais que uma lista de 12 problemas técnicos.

## Próximas iterações

- Empacotar como CLI instalável (`pip install aws-guardian`)
- Adicionar checks de CIS Benchmark completo
- Remediação opcional (com confirmação) para problemas de baixo risco
- Execução agendada via Lambda + EventBridge com alertas no Slack
- Suporte a múltiplas contas (AWS Organizations)

---

**Lucas Ribeiro Penhoela** · [LinkedIn](https://www.linkedin.com/in/lucas-ribeiro-penhoela-a4b429258) · [GitHub](https://github.com/lucaspenhoela-personal)
