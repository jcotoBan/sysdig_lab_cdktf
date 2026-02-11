from __future__ import annotations

from constructs import Construct
from cdktf import Fn
from cdktf_cdktf_provider_aws.data_aws_eks_cluster import DataAwsEksCluster
from cdktf_cdktf_provider_aws.data_aws_eks_cluster_auth import DataAwsEksClusterAuth
from cdktf_cdktf_provider_kubernetes.provider import KubernetesProvider
from cdktf_cdktf_provider_helm.provider import HelmProvider


class K8sAuthModule(Construct):
    def __init__(self, scope: Construct, id: str, *, cluster_name: str, depends_on=None):
        super().__init__(scope, id)

        # Look up live cluster connection info
        cluster = DataAwsEksCluster(
            self, "EksCluster",
            name=cluster_name,
            depends_on=depends_on,
        )

        auth = DataAwsEksClusterAuth(
            self, "EksAuth",
            name=cluster_name,
            depends_on=depends_on,
        )

        ca_data = cluster.certificate_authority.get(0).data

        # Expose providers to other modules
        self.k8s = KubernetesProvider(
            self, "k8s",
            alias="eks",
            host=cluster.endpoint,
            cluster_ca_certificate=Fn.base64decode(ca_data),
            token=auth.token,
        )

        self.helm = HelmProvider(
            self, "Helm",
            kubernetes={
                "host": cluster.endpoint,
                "cluster_ca_certificate": Fn.base64decode(ca_data),
                "token": auth.token,
            },
        )
