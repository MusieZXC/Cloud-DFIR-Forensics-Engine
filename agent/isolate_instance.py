#!/usr/bin/env python3
"""
Automated Instance Isolation & Quarantine Playbook (AWS EC2)
Swaps instance Security Groups to Quarantine state and triggers EBS volume snapshots.
"""

import sys
import argparse
import boto3
from botocore.exceptions import ClientError

ec2_client = boto3.client('ec2')


def create_quarantine_security_group(vpc_id: str) -> str:
    """Creates a zero-ingress, zero-egress security group for isolation."""
    group_name = "dfir-quarantine-sg-isolated"
    try:
        response = ec2_client.describe_security_groups(
            Filters=[
                {'Name': 'group-name', 'Values': [group_name]},
                {'Name': 'vpc-id', 'Values': [vpc_id]}
            ]
        )
        if response['SecurityGroups']:
            return response['SecurityGroups'][0]['GroupId']

        sg_res = ec2_client.create_security_group(
            GroupName=group_name,
            Description="DFIR Forensic Isolation - Deny All Traffic",
            VpcId=vpc_id
        )
        sg_id = sg_res['GroupId']

        # Revoke default egress rule
        ec2_client.revoke_security_group_egress(
            GroupId=sg_id,
            SecurityGroupRuleIds=['*']
        )
        print(f"[+] Created Isolated Quarantine Security Group: {sg_id}")
        return sg_id
    except ClientError as e:
        print(f"[-] Error setting up quarantine SG: {e}")
        raise e


def quarantine_instance(instance_id: str):
    """Isolates the target EC2 instance and snapshot attached volumes."""
    print(f"[*] Starting isolation for instance: {instance_id}")

    # 1. Get Instance Details & VPC ID
    res = ec2_client.describe_instances(InstanceIds=[instance_id])
    reservation = res['Reservations'][0]['Instances'][0]
    vpc_id = reservation['VpcId']
    original_sgs = [sg['GroupId'] for sg in reservation['SecurityGroups']]
    print(f"    - Original Security Groups: {original_sgs}")

    # 2. Create/Get Quarantine SG
    quarantine_sg_id = create_quarantine_security_group(vpc_id)

    # 3. Swap Security Groups
    ec2_client.modify_instance_attribute(
        InstanceId=instance_id,
        Groups=[quarantine_sg_id]
    )
    print(f"[+] Applied Quarantine SG {quarantine_sg_id} to instance {instance_id}")

    # 4. Create EBS Forensic Snapshots
    for block_device in reservation.get('BlockDeviceMappings', []):
        volume_id = block_device['Ebs']['VolumeId']
        device_name = block_device['DeviceName']
        print(f"[*] Creating forensic snapshot for volume {volume_id} ({device_name})...")
        snap = ec2_client.create_snapshot(
            VolumeId=volume_id,
            Description=f"DFIR Forensic Snapshot for {instance_id} ({device_name})",
            TagSpecifications=[
                {
                    'ResourceType': 'snapshot',
                    'Tags': [
                        {'Key': 'Project', 'Value': 'DFIR-Engine'},
                        {'Key': 'TargetInstance', 'Value': instance_id},
                        {'Key': 'OriginalSGs', 'Value': ','.join(original_sgs)}
                    ]
                }
            ]
        )
        print(f"[+] Snapshot created: {snap['SnapshotId']}")

    return {"status": "QUARANTINED", "quarantine_sg": quarantine_sg_id, "original_sgs": original_sgs}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="EC2 Forensic Isolation Engine")
    parser.add_argument('--instance-id', required=True, help="Target EC2 Instance ID to isolate")
    args = parser.parse_args()
    quarantine_instance(args.instance_id)
