# ============================================================
# Recursos PROBLEMÁTICOS criados DE PROPÓSITO
# para demonstrar que o AWS Guardian os detecta.
#
# ATENÇÃO: rode 'terraform destroy' após a demonstração!
# Custo é mínimo (recursos vivem minutos), mas mantenha a disciplina.
# ============================================================

# ---------- FinOps: Volume EBS órfão ----------
# Volume sem instância anexada = desperdício que o Guardian detecta
resource "aws_ebs_volume" "orfao" {
  availability_zone = "${var.aws_region}a"
  size              = 8
  type              = "gp3"

  tags = {
    Name      = "guardian-demo-volume-orfao"
    Demo      = "true"
    ManagedBy = "terraform"
  }
}

# ---------- FinOps: Elastic IP solto ----------
# EIP alocado mas não associado = cobrança ociosa que o Guardian detecta
resource "aws_eip" "solto" {
  domain = "vpc"

  tags = {
    Name      = "guardian-demo-eip-solto"
    Demo      = "true"
    ManagedBy = "terraform"
  }
}

# ---------- Segurança: Security Group aberto pro mundo ----------
# SSH (22) aberto para 0.0.0.0/0 = risco crítico que o Guardian detecta
resource "aws_security_group" "aberto" {
  name        = "guardian-demo-sg-inseguro"
  description = "SG inseguro de demonstracao - SSH aberto pro mundo"

  ingress {
    description = "SSH aberto pro mundo (INSEGURO - proposital)"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    description = "RDP aberto pro mundo (INSEGURO - proposital)"
    from_port   = 3389
    to_port     = 3389
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name      = "guardian-demo-sg-inseguro"
    Demo      = "true"
    ManagedBy = "terraform"
  }
}

# ---------- Outputs ----------
output "recursos_criados" {
  value = {
    volume_orfao = aws_ebs_volume.orfao.id
    eip_solto    = aws_eip.solto.public_ip
    sg_inseguro  = aws_security_group.aberto.id
  }
}

output "aviso" {
  value = "Recursos de DEMO criados. Rode o Guardian, depois 'terraform destroy'!"
}
