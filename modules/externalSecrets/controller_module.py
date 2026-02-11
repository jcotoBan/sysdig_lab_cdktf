from constructs import Construct
from cdktf import Fn
from cdktf_cdktf_provider_helm.release import Release
from cdktf_cdktf_provider_helm.provider import HelmProvider


class ExternalSecretsControllerModule(Construct):
    def __init__(self, scope: Construct, id: str, *, helm_provider: HelmProvider):
        super().__init__(scope, id)

        # Installs ESO + CRDs
        self.release = Release(
            self, "eso",
            provider=helm_provider,
            name="external-secrets",
            repository="https://charts.external-secrets.io",
            chart="external-secrets",
            namespace="external-secrets",
            create_namespace=True,
            # Most people keep chart defaults; CRDs are installed by the chart.
            # If you later want: values=[...]
            values=[
                Fn.jsonencode({
                    "installCRDs": True,
                })
            ],
        )
