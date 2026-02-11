from constructs import Construct
from cdktf_cdktf_provider_aws.vpc import Vpc 
from cdktf_cdktf_provider_aws.subnet import Subnet 
from cdktf_cdktf_provider_aws.internet_gateway import InternetGateway
from cdktf_cdktf_provider_aws.nat_gateway import NatGateway
from cdktf_cdktf_provider_aws.route_table import RouteTable
from cdktf_cdktf_provider_aws.route import Route
from cdktf_cdktf_provider_aws.route_table_association import RouteTableAssociation
from cdktf_cdktf_provider_aws.eip import Eip


class VPCModule(Construct):
    def __init__(self, scope: Construct, id: str):
        super().__init__(scope, id)

        self.vpc = Vpc(self, "MainVPC",
                       cidr_block="10.0.0.0/16",
                       enable_dns_support=True,
                       enable_dns_hostnames=True,
                       tags={"Name": "sysdig-vpc"})

        igw = InternetGateway(self, "IGW", 
                              vpc_id=self.vpc.id,
                              tags={"Name": "sysdig-igw"})

      #Subnets

        self.public_subnet = Subnet(self, "sysdig-PublicSubnet",
                                    vpc_id=self.vpc.id,
                                    cidr_block="10.0.1.0/24",
                                    availability_zone="us-east-1a",
                                    map_public_ip_on_launch=True,
                                    tags={"Name": "sysdig-public-subnet"})

        private_subnet_1a = Subnet(self, "sysdig-PrivateSubnet-1a",
                                     vpc_id=self.vpc.id,
                                     cidr_block="10.0.2.0/24",
                                     availability_zone="us-east-1a",
                                     tags={"Name": "sysdig-private-subnet-1a"})
       
        private_subnet_1b = Subnet(self, "sysdig-PrivateSubnet-1b",
                                     vpc_id=self.vpc.id,
                                     cidr_block="10.0.3.0/24",
                                     availability_zone="us-east-1b",
                                     tags={"Name": "sysdig-private-subnet-1b"})

        #To be used for all the components

        self.private_subnet_ids = [private_subnet_1a.id, private_subnet_1b.id]

        self.eip = Eip(self, "NatEip", tags={"Name": "sysdig-eip"})

        nat_gw = NatGateway(self, "NatGateway",
            subnet_id=self.public_subnet.id,
            allocation_id=self.eip.id,
            tags={"Name": "sysdig-natgw"}
        )

        #Public route

        public_rt = RouteTable(self, "sysdig-PublicRT", 
                              vpc_id=self.vpc.id,
                              tags={"Name": "sysdig-routetable-pu"})

        Route(self, "sysdig-route-pu",
              route_table_id=public_rt.id,
              destination_cidr_block="0.0.0.0/0",
              gateway_id=igw.id)

        RouteTableAssociation(self, "sysdig-PublicRTAssoc",
                              subnet_id=self.public_subnet.id,
                              route_table_id=public_rt.id)

      #Private routes

        private_rt = RouteTable(self, "sysdig-PrivateRT", 
                                vpc_id=self.vpc.id,
                                tags={"Name": "sysdig-route-pr"})


        Route(self, "sysdig-PrivateRoute",
              route_table_id=private_rt.id,
              destination_cidr_block="0.0.0.0/0",
              nat_gateway_id=nat_gw.id)

        RouteTableAssociation(self, "sysdig-PrivateRTAssoc-1a",
                              subnet_id=private_subnet_1a.id,
                              route_table_id=private_rt.id)

        RouteTableAssociation(self, "sysdig-PrivateRTAssoc-1b",
                              subnet_id=private_subnet_1b.id,
                              route_table_id=private_rt.id)