provider "aws" {
  region  = "af-south-1"
  profile = "default"
}

# Generate 5 RSA private keys
resource "tls_private_key" "ssh_keys" {
  count     = 5
  algorithm = "RSA"
  rsa_bits  = 4096
}

# Create AWS key pairs from generated public keys
resource "aws_key_pair" "generated_keys" {
  count      = 5
  key_name   = "devops-key-${count.index}"
  public_key = tls_private_key.ssh_keys[count.index].public_key_openssh
}

# Bootstrap secrets into AWS Secrets Manager if not already present
resource "null_resource" "bootstrap_secrets" {
  triggers = {
    secret_missing = "${fileexists("${path.module}/.secret_bootstrapped") ? "false" : "true"}"
  }

  provisioner "local-exec" {
    command = <<EOT
      python3 scripts/store_secrets.py && touch .secret_bootstrapped
    EOT
  }
}

# Retrieve the secret from AWS Secrets Manager
data "aws_secretsmanager_secret" "ssh_keys" {
  name       = "devops/ec2/ssh_keys"
  depends_on = [null_resource.bootstrap_secrets]
}

data "aws_secretsmanager_secret_version" "ssh_keys" {
  secret_id  = data.aws_secretsmanager_secret.ssh_keys.id
  depends_on = [null_resource.bootstrap_secrets]
}

# Provision 5 Ubuntu EC2 instances using the generated key pairs
resource "aws_instance" "ubuntu_nodes" {
  count         = 5
  ami           = "ami-0d5e3b5c5f1f3b0c1" # Ubuntu 22.04 LTS in af-south-1
  instance_type = "t3.medium"
  key_name      = aws_key_pair.generated_keys[count.index].key_name

  tags = {
    Name        = "DevOpsNode-${count.index}"
    Environment = "NonProd"
    Owner       = "Wonderful"
  }

  # Save public IPs for Ansible inventory
  provisioner "local-exec" {
    command = "echo ${self.public_ip} >> ../ansible/public_ips.txt"
  }

  # Save private keys for Ansible SSH access
  provisioner "local-exec" {
    command = "echo '${tls_private_key.ssh_keys[count.index].private_key_pem}' > ../ansible/private_key_${count.index}.pem"
  }
}

# Output all public IPs
output "instance_ips" {
  value = aws_instance.ubuntu_nodes[*].public_ip
}
