from constructs import Construct
from cdktf_cdktf_provider_aws.eks_cluster import EksCluster, EksClusterVpcConfig
from cdktf_cdktf_provider_aws.iam_role import IamRole
from cdktf_cdktf_provider_aws.iam_role_policy_attachment import IamRolePolicyAttachment
from cdktf_cdktf_provider_aws.eks_node_group import EksNodeGroup, EksNodeGroupScalingConfig

class EKSModule(Construct):
    def __init__(self, scope: Construct, id: str, private_subnet_ids: list[str]):
        super().__init__(scope, id)

        cluster_role = IamRole(self, "ClusterRole",
            name="eks-cluster-role",
            assume_role_policy="""{
                "Version": "2012-10-17",
                "Statement": [{
                    "Effect": "Allow",
                    "Principal": {"Service": "eks.amazonaws.com"},
                    "Action": "sts:AssumeRole"
                }]
            }"""
        )

        IamRolePolicyAttachment(self, "ClusterRoleAttach",
                               role=cluster_role.name,
                               policy_arn="arn:aws:iam::aws:policy/AmazonEKSClusterPolicy"
        )

        self.cluster = EksCluster(self, "sysdigDemoCluster",
            name="sysdig-demo-cluster",
            role_arn=cluster_role.arn,
            vpc_config=EksClusterVpcConfig(
                subnet_ids=private_subnet_ids
            )
        )

        self.nodegroups: list[EksNodeGroup] = []

        for i, subnet_id in enumerate(private_subnet_ids):
            ng_role = IamRole(self, f"NodeRole{i}",
            name=f"eks-node-role-{i}",
            assume_role_policy="""{
                "Version": "2012-10-17",
                "Statement": [{
                    "Effect": "Allow",
                    "Principal": {"Service": "ec2.amazonaws.com"},
                    "Action": "sts:AssumeRole"
                }]
             }"""
            )

            IamRolePolicyAttachment(self, f"NodeAttach{i}A",
                  role=ng_role.name,
                  policy_arn="arn:aws:iam::aws:policy/AmazonEKSWorkerNodePolicy"
            )

            IamRolePolicyAttachment(self, f"NodeAttach{i}B",
                role=ng_role.name,
                policy_arn="arn:aws:iam::aws:policy/AmazonEC2ContainerRegistryReadOnly"
            )

            IamRolePolicyAttachment(self, f"NodeAttach{i}C",
                role=ng_role.name,
                policy_arn="arn:aws:iam::aws:policy/AmazonEKS_CNI_Policy"
            )

            ng = EksNodeGroup(self, f"NodeGroup{i}",
                cluster_name=self.cluster.name,
                node_group_name=f"ng-{i}",
                node_role_arn=ng_role.arn,
                subnet_ids=[subnet_id],
                scaling_config=EksNodeGroupScalingConfig(
                    desired_size=1,
                    max_size=2,
                    min_size=1
                )
            )

            self.nodegroups.append(ng)