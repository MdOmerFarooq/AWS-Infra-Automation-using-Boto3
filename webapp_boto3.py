import boto3

client = boto3.client('ec2')

# creating a security groups which allows ssh access to instances

response = client.describe_vpcs()
vpc_id = response.get('Vpcs', [{}])[0].get('VpcId', '')

response = client.create_security_group(GroupName='Allow ssh access & port 80',
                                         Description='Allows ssh traffic and also traffic on port 80',
                                         VpcId=vpc_id)
security_group_id = response['GroupId']
data = client.authorize_security_group_ingress(
        GroupId=security_group_id,
        IpPermissions=[
            {'IpProtocol': 'tcp',
             'FromPort': 80,
             'ToPort': 80,
             'IpRanges': [{'CidrIp': '0.0.0.0/0'}]},
            {'IpProtocol': 'tcp',
             'FromPort': 22,
             'ToPort': 22,
             'IpRanges': [{'CidrIp': '0.0.0.0/0'}]}
        ])
# launching two ec2 instances

response = client.run_instances(
    BlockDeviceMappings=[
        {
            'DeviceName': '/dev/sdh',
            'Ebs': {
                'VolumeSize': 8,
            },
        },
    ],
    ImageId='ami-02b8269d5e85954ef',
    InstanceType='t2.micro',
    KeyName='test-ec2-key.pem',
    MaxCount=2,
    MinCount=2,
    SecurityGroupIds=[security_group_id,],
    UserData= """'#!/bin/bash
apt update -y
apt install httpd -y
systemctl start httpd
systemctl enable httpd
echo "Hello from $(hostname)" > /var/www/html/index.html""",
    TagSpecifications=[
        {
            'ResourceType': 'instance',
            'Tags': [
                {
                    'Key': 'Purpose',
                    'Value': 'test',
                },
            ],
        },
    ],
)

# creating a ALB 

client = boto3.client('elbv2')

