import boto3
import json
import subprocess

IAM_USER = "github-ci-user"
POLICY_ARN = "arn:aws:iam::aws:policy/AmazonS3FullAccess"  # Use scoped policy

def create_user_and_keys():
    iam = boto3.client('iam')

    # Create user
    try:
        iam.create_user(UserName=IAM_USER)
        print(f"✅ Created IAM user: {IAM_USER}")
    except iam.exceptions.EntityAlreadyExistsException:
        print(f"ℹ️ IAM user '{IAM_USER}' already exists.")

    # Attach policy
    iam.attach_user_policy(UserName=IAM_USER, PolicyArn=POLICY_ARN)

    # Create access keys
    keys = iam.create_access_key(UserName=IAM_USER)['AccessKey']
    access_key = keys['AccessKeyId']
    secret_key = keys['SecretAccessKey']

    print("🔑 Access Key ID:", access_key)
    print("🔐 Secret Access Key:", secret_key)

    return access_key, secret_key

def inject_to_github(access_key, secret_key, repo):
    subprocess.run(["gh", "secret", "set", "AWS_ACCESS_KEY_ID", "--repo", repo, "--body", access_key])
    subprocess.run(["gh", "secret", "set", "AWS_SECRET_ACCESS_KEY", "--repo", repo, "--body", secret_key])
    print("✅ Injected credentials into GitHub Secrets")

if __name__ == "__main__":
    repo = "your-org/your-repo"  # Replace with your actual repo
    access_key, secret_key = create_user_and_keys()
    inject_to_github(access_key, secret_key, repo)
