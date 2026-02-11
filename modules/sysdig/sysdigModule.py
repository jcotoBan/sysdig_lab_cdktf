from __future__ import annotations

from constructs import Construct
from cdktf_cdktf_provider_kubernetes.namespace import Namespace
from cdktf_cdktf_provider_kubernetes.manifest import Manifest
from cdktf_cdktf_provider_kubernetes.provider import KubernetesProvider


class SysdigModule(Construct):
    def __init__(
        self,
        scope: Construct,
        id: str,
        *,
        argo_release: Optional[ITerraformDependable] = None,
        cluster_name: str,
        kubernetes_provider: KubernetesProvider,
        sysdig_namespace: str = "sysdig-agent",
    ):
        super().__init__(scope, id)

        # Namespace where Sysdig agent will run
        self.sysdig_ns = Namespace(
            self, "sysdig_ns",
            metadata={"name": sysdig_namespace},
            provider=kubernetes_provider,   
        )

        VALUES_REPO_URL = "https://github.com/your-org/your-repo.git"
        VALUES_REVISION = "main"  # or a tag/commit

        self.app = Manifest(
            self, "sysdig_app",
            manifest={
                "apiVersion": "argoproj.io/v1alpha1",
                "kind": "Application",
                "metadata": {"name": "sysdig-agent", "namespace": "argocd"},
                "spec": {
                    "project": "default",
                    "destination": {
                        "server": "https://kubernetes.default.svc",
                        "namespace": sysdig_namespace,
                    },
                    "sources": [
                        {
                            "repoURL": "https://charts.sysdig.com",
                            "chart": "shield",
                            "targetRevision": "*",
                            "helm": {
                                "valueFiles": [
                                    "$values/sysdig/shield_values.yaml"
                                ]
                            },
                        },
                        {
                            "repoURL": VALUES_REPO_URL,
                            "targetRevision": VALUES_REVISION,
                            "ref": "values",
                        },
                    ],
                    "syncPolicy": {
                        "automated": {"prune": True, "selfHeal": True},
                        "syncOptions": ["CreateNamespace=true"],
                    },
                },
            },
            provider=kubernetes_provider,
            depends_on=[self.sysdig_ns],
)
