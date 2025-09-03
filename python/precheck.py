import boto3

def check_existing_instances():
    ec2 = boto3.client('ec2', region_name='af-south-1')
    filters = [{'Name': 'tag:Owner', 'Values': ['Wonderful']}]
    response = ec2.describe_instances(Filters=filters)
    existing = [i['InstanceId'] for r in response['Reservations'] for i in r['Instances']]
    if existing:
        print(f"❌ Found {len(existing)} existing EC2 instances tagged 'Owner=Wonderful': {existing}")
        exit(1)
    else:
        print("✅ No existing EC2 instances found. Proceeding...")

if __name__ == "__main__":
    check_existing_instances()
