from __future__ import annotations

from constructs import Construct
from cdktf_cdktf_provider_aws.secretsmanager_secret import SecretsmanagerSecret


class SysdigSecretsManagerModule(Construct):
    """
    Creates only the AWS Secrets Manager secret container.
    The secret VALUE must be set outside Terraform.
    """

    def __init__(
        self,
        scope: Construct,
        id: str,
        *,
        secret_name: str = "sysdig/accessKey",
    ):
        super().__init__(scope, id)

        self.secret = SecretsmanagerSecret(
            self,
            "secret",
            name=secret_name,
        )

        self.secret_name = secret_name
        self.secret_arn = self.secret.arn
