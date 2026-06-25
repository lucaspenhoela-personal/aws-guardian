"""
Coletor de recursos de segurança: S3 e IAM.
S3 e IAM são serviços globais (não precisam de região específica).
Responsabilidade: APENAS buscar dados (somente leitura).
"""
import boto3
from botocore.exceptions import ClientError


class SecurityCollector:
    def __init__(self):
        self.s3 = boto3.client("s3")
        self.iam = boto3.client("iam")

    def get_buckets(self):
        """Lista todos os buckets S3 da conta."""
        response = self.s3.list_buckets()
        return response["Buckets"]

    def get_bucket_public_access(self, bucket_name):
        """
        Verifica a configuração de bloqueio de acesso público de um bucket.
        Retorna o dicionário de configuração ou None se não conseguir ler.
        """
        try:
            response = self.s3.get_public_access_block(Bucket=bucket_name)
            return response["PublicAccessBlockConfiguration"]
        except ClientError:
            # Se não tem configuração de bloqueio, é potencialmente público
            return None

    def get_users(self):
        """Lista todos os usuários IAM da conta."""
        users = []
        paginator = self.iam.get_paginator("list_users")
        for page in paginator.paginate():
            users.extend(page["Users"])
        return users

    def user_has_mfa(self, username):
        """Verifica se um usuário IAM tem dispositivo MFA configurado."""
        response = self.iam.list_mfa_devices(UserName=username)
        return len(response["MFADevices"]) > 0
