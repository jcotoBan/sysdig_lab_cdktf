from constructs import Construct
from cdktf_cdktf_provider_kubernetes.manifest import Manifest
from cdktf_cdktf_provider_kubernetes.provider import KubernetesProvider


class ExternalSecretModule(Construct):
    def __init__(
        self,
        scope: Construct,
        id: str,
        *,
        kubernetes_provider: KubernetesProvider,
        namespace: str,
        store_name: str,
        k8s_secret_name: str,
        k8s_secret_key: str,
        remote_secret_key: str,
        depends_on=None,
    ):
        super().__init__(scope, id)

        self.external_secret = Manifest(
            self, "external_secret",
            provider=kubernetes_provider,
            manifest={
                "apiVersion": "external-secrets.io/v1",
                "kind": "ExternalSecret",
                "metadata": {"name": k8s_secret_name, "namespace": namespace},
                "spec": {
                    "refreshInterval": "1h",
                    "secretStoreRef": {"name": store_name, "kind": "ClusterSecretStore"},
                    "target": {"name": k8s_secret_name, "creationPolicy": "Owner"},
                    "data": [
                        {
                            "secretKey": k8s_secret_key,
                            "remoteRef": {"key": remote_secret_key},
                        }
                    ],
                },
            },
            depends_on=depends_on,
        )
