import boto3
import json

def generate_inventory():
    ec2 = boto3.client('ec2', region_name='af-south-1')
    filters = [{'Name': 'tag:Owner', 'Values': ['Wonderful']}]
    response = ec2.describe_instances(Filters=filters)

    inventory = {
        "all": {
            "hosts": [],
            "vars": {
                "ansible_user": "ubuntu",
                "ansible_ssh_common_args": "-o StrictHostKeyChecking=no"
            }
        },
        "_meta": {
            "hostvars": {}
        }
    }

    for r in response['Reservations']:
        for i in r['Instances']:
            ip = i.get('PublicIpAddress')
            tags = {t['Key']: t['Value'] for t in i.get('Tags', [])}
            index = tags.get("Name", "").split("-")[-1]  # Extract index from tag

            if ip and index.isdigit():
                inventory["all"]["hosts"].append(ip)
                inventory["_meta"]["hostvars"][ip] = {
                    "ansible_ssh_private_key_file": f"private_key_{index}.pem"
                }

    with open("inventory.json", "w") as f:
        json.dump(inventory, f, indent=2)
    print("✅ Inventory file generated: inventory.json")

if __name__ == "__main__":
    generate_inventory()
