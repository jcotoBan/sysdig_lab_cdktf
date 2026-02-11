from constructs import Construct
from cdktf import App, TerraformStack
from cdktf_cdktf_provider_aws.provider import AwsProvider
from modules.vpc.vpc_module import VPCModule
from modules.eks.eks_module import EKSModule
from modules.k8sAuthProvider.k8sauth_module import K8sAuthModule
from modules.argoCD.argocd_module import ArgoCdModule
from modules.sysdig.sysdigModule import SysdigModule
from modules.awsSecretsManager.sysdig_secret_module import SysdigSecretsManagerModule
from modules.externalSecrets.controller_module import ExternalSecretsControllerModule
from modules.externalSecrets.secretsstore_module import ExternalSecretsStoreModule
from modules.externalSecrets.externalsecret_module import ExternalSecretModule

REGION = "us-east-1"
CLUSTER_NAME = "sysdig-demo-cluster"

# Where the Sysdig token lives in AWS secrets manager
AWS_SECRET_KEY = "sysdig/accessKey"

# Where ESO will write it in Kubernetes
SYSDIG_NS = "sysdig-agent"
K8S_SECRET_NAME = "sysdig-access-key"
K8S_SECRET_KEY = "access_key_existing_secret"         # <-- must match what the sysdig chart expects inside the secret
STORE_NAME = "aws-secrets"


class InfraStack(TerraformStack):
    def __init__(self, scope: Construct, id: str):
        super().__init__(scope, id)

        AwsProvider(self, "AWS", region=REGION)

        vpc = VPCModule(self, "MyVPC")
        EKSModule(self, "EksModule", private_subnet_ids=vpc.private_subnet_ids)

        SysdigSecretsManagerModule(
            self, "SysdigSecret",
            secret_name="sysdig/accessKey"
        )


class ControllersStack(TerraformStack):
    """
    Installs cluster-wide controllers (External Secrets Operator).
    """
    def __init__(self, scope: Construct, id: str):
        super().__init__(scope, id)

        AwsProvider(self, "AWS", region=REGION)

        k8s_auth = K8sAuthModule(self, "K8sAuth", cluster_name=CLUSTER_NAME)

        # Install ESO controller + CRDs
        ExternalSecretsControllerModule(
            self, "ESO",
            helm_provider=k8s_auth.helm,
        )


class ArgoStack(TerraformStack):
    """
    Installs Argo CD (CRDs + controller).
    """
    def __init__(self, scope: Construct, id: str):
        super().__init__(scope, id)

        AwsProvider(self, "AWS", region=REGION)

        k8s_auth = K8sAuthModule(self, "K8sAuth", cluster_name=CLUSTER_NAME)

        ArgoCdModule(
            self, "argo",
            cluster=None,
            nodegroups=None,
            kubernetes_provider=k8s_auth.k8s,
            helm_provider=k8s_auth.helm,
        )


class AppsStack(TerraformStack):
    """
    Creates ClusterSecretStore + ExternalSecret, then creates the Sysdig Argo Application.
    """
    def __init__(self, scope: Construct, id: str):
        super().__init__(scope, id)

        AwsProvider(self, "AWS", region=REGION)

        k8s_auth = K8sAuthModule(self, "K8sAuth", cluster_name=CLUSTER_NAME)

        # 1) SecretStore/ClusterSecretStore (points ESO to AWS backend)
        store = ExternalSecretsStoreModule(
            self, "ESOStore",
            kubernetes_provider=k8s_auth.k8s,
            region=REGION,
            store_name=STORE_NAME,
            # depends_on=[...]  # across stacks, rely on deploy order
        )

        # 2) ExternalSecret (materializes the K8s Secret in the sysdig namespace)
        sysdig_token = ExternalSecretModule(
            self, "SysdigToken",
            kubernetes_provider=k8s_auth.k8s,
            namespace=SYSDIG_NS,
            store_name=STORE_NAME,
            k8s_secret_name=K8S_SECRET_NAME,
            k8s_secret_key=K8S_SECRET_KEY,
            remote_secret_key=AWS_SECRET_KEY,
            depends_on=[store.store],
        )

        # 3) Sysdig Argo Application
        # NOTE: SysdigModule should reference the secret via access_key_existing_secret in the values it applies.
        SysdigModule(
            self, "sysdig",
            argo_release=None,
            cluster_name=CLUSTER_NAME,
            kubernetes_provider=k8s_auth.k8s,
            # If you updated SysdigModule to allow extra depends, pass sysdig_token.external_secret to depends_on
        )


app = App()
InfraStack(app, "infra")
ControllersStack(app, "controllers")
ArgoStack(app, "argo")
AppsStack(app, "apps")
app.synth()
