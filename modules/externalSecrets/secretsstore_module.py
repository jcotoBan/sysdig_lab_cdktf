from constructs import Construct
from cdktf_cdktf_provider_kubernetes.manifest import Manifest
from cdktf_cdktf_provider_kubernetes.provider import KubernetesProvider


class ExternalSecretsStoreModule(Construct):
    def __init__(
        self,
        scope: Construct,
        id: str,
        *,
        kubernetes_provider: KubernetesProvider,
        region: str,
        depends_on=None,
        store_name: str = "aws-secrets",
        service_account_name: str = "external-secrets",
        service_account_namespace: str = "external-secrets",
    ):
        super().__init__(scope, id)

        self.store = Manifest(
            self, "cluster_secret_store",
            provider=kubernetes_provider,
            manifest={
                "apiVersion": "external-secrets.io/v1",
                "kind": "ClusterSecretStore",
                "metadata": {"name": store_name},
                "spec": {
                    "provider": {
                        "aws": {
                            "service": "SecretsManager",
                            "region": region,
                            "auth": {
                                "jwt": {
                                    "serviceAccountRef": {
                                        "name": service_account_name,
                                        "namespace": service_account_namespace,
                                    }
                                }
                            }
                        }
                    }
                },
            },
            depends_on=depends_on,
        )
