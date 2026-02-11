from __future__ import annotations

from typing import Optional, Sequence

from constructs import Construct
from cdktf import Fn
from cdktf_cdktf_provider_kubernetes.namespace import Namespace
from cdktf_cdktf_provider_kubernetes.provider import KubernetesProvider
from cdktf_cdktf_provider_helm.provider import HelmProvider
from cdktf_cdktf_provider_helm.release import Release


class ArgoCdModule(Construct):
    def __init__(
        self,
        scope: Construct,
        id: str,
        *,
        cluster,  # kept for API compatibility (not used for auth anymore)
        nodegroups: Optional[Sequence] = None,
        kubernetes_provider: KubernetesProvider,
        helm_provider: HelmProvider,
        argo_namespace: str = "argocd",
    ):
        super().__init__(scope, id)

        # Create argocd namespace using the injected Kubernetes provider
        ns = Namespace(
            self,
            "argocd_ns",
            metadata={"name": argo_namespace},
            provider=kubernetes_provider,
        )

        deps = [ns]
        if nodegroups:
            deps.extend(list(nodegroups))

        # Install Argo CD via Helm using the injected Helm provider
        self.argo_release = Release(
            self,
            "argocd",
            name="argocd",
            repository="https://argoproj.github.io/argo-helm",
            chart="argo-cd",
            namespace=argo_namespace,
            create_namespace=False,
            values=[
                Fn.jsonencode(
                    {
                        "server": {
                            "service": {"type": "LoadBalancer"},
                        }
                    }
                )
            ],
            provider=helm_provider,
            depends_on=deps,
        )
