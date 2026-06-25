"""
Coletor de recursos EC2/EBS da AWS.
Responsabilidade: APENAS buscar dados da AWS (somente leitura).
Não toma decisões nem modifica nada — isso fica nos 'checks'.
"""
import boto3


class EC2Collector:
    def __init__(self, region="us-east-1"):
        # Cria o cliente boto3 pro serviço EC2 na região escolhida
        self.client = boto3.client("ec2", region_name=region)
        self.region = region

    def get_volumes(self):
        """
        Retorna todos os volumes EBS da região.
        Usa paginação porque uma conta pode ter centenas de volumes
        e a AWS retorna no máximo ~500 por chamada.
        """
        volumes = []
        paginator = self.client.get_paginator("describe_volumes")
        for page in paginator.paginate():
            volumes.extend(page["Volumes"])
        return volumes

    def get_addresses(self):
        """Retorna todos os Elastic IPs (EIPs) da região."""
        response = self.client.describe_addresses()
        return response["Addresses"]

    def get_snapshots(self):
        """
        Retorna snapshots que SÃO da sua conta (OwnerIds=self).
        Sem o filtro, traria milhares de snapshots públicos da AWS.
        """
        snapshots = []
        paginator = self.client.get_paginator("describe_snapshots")
        for page in paginator.paginate(OwnerIds=["self"]):
            snapshots.extend(page["Snapshots"])
        return snapshots

    def get_security_groups(self):
        """Retorna todos os Security Groups da região."""
        groups = []
        paginator = self.client.get_paginator("describe_security_groups")
        for page in paginator.paginate():
            groups.extend(page["SecurityGroups"])
        return groups
