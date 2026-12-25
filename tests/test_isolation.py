import boto3
import pytest
from moto import mock_aws

from agent.isolate_instance import quarantine_instance


@pytest.fixture
def mock_ec2_env():
    with mock_aws():
        ec2 = boto3.client("ec2", region_name="us-east-1")
        vpc = ec2.create_vpc(CidrBlock="10.0.0.0/16")["Vpc"]
        subnet = ec2.create_subnet(VpcId=vpc["VpcId"], CidrBlock="10.0.1.0/24")["Subnet"]

        # Launch test EC2 instance
        res = ec2.run_instances(
            ImageId="ami-12345678",
            MinCount=1,
            MaxCount=1,
            SubnetId=subnet["SubnetId"],
        )
        instance_id = res["Instances"][0]["InstanceId"]
        yield {"ec2": ec2, "instance_id": instance_id}


def test_quarantine_instance_swaps_security_group(mock_ec2_env):
    instance_id = mock_ec2_env["instance_id"]
    ec2 = mock_ec2_env["ec2"]

    res = quarantine_instance(instance_id)
    assert res["status"] == "QUARANTINED"
    assert "quarantine_sg" in res

    # Verify instance now has Quarantine SG attached
    inst_details = ec2.describe_instances(InstanceIds=[instance_id])["Reservations"][0]["Instances"][0]
    current_sgs = [sg["GroupId"] for sg in inst_details["SecurityGroups"]]
    assert res["quarantine_sg"] in current_sgs
