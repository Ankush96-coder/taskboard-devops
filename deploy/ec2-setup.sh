#!/usr/bin/env bash
# One-time setup of a fresh Ubuntu 24.04 AWS EC2 server for TaskBoard.
# Installs: 2 GB swap, Docker + Compose, (optional) Java 21 + Jenkins.
#
# Usage (on the server):
#   sudo bash deploy/ec2-setup.sh            # Docker + Jenkins   (Jenkins path)
#   sudo bash deploy/ec2-setup.sh --no-jenkins   # Docker only     (GitLab CI/CD path)
set -euo pipefail

if [ "$(id -u)" -ne 0 ]; then echo "Run with sudo: sudo bash $0"; exit 1; fi
WITH_JENKINS=1
[ "${1:-}" = "--no-jenkins" ] && WITH_JENKINS=0

echo "==> Updating packages"
apt-get update -y
apt-get install -y ca-certificates curl gnupg git

echo "==> 2 GB swap (small servers run out of memory while building)"
if ! swapon --show | grep -q /swapfile; then
  fallocate -l 2G /swapfile && chmod 600 /swapfile && mkswap /swapfile && swapon /swapfile
  echo '/swapfile none swap sw 0 0' >> /etc/fstab
fi

echo "==> Docker Engine + Compose plugin"
install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
chmod a+r /etc/apt/keyrings/docker.asc
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] \
https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" \
  > /etc/apt/sources.list.d/docker.list
apt-get update -y
apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
systemctl enable --now docker
usermod -aG docker ubuntu || true        # the ubuntu user (and GitLab's SSH deploy) can use docker

if [ "$WITH_JENKINS" = "1" ]; then
  echo "==> Java 21 + Jenkins"
  apt-get install -y openjdk-21-jre-headless
  # Jenkins signing key (rotated Dec 2025). If this URL ever fails, see https://www.jenkins.io/doc/book/installing/linux/
  curl -fsSL https://pkg.jenkins.io/debian-stable/jenkins.io-2026.key -o /etc/apt/keyrings/jenkins-keyring.asc
  echo "deb [signed-by=/etc/apt/keyrings/jenkins-keyring.asc] https://pkg.jenkins.io/debian-stable binary/" \
    > /etc/apt/sources.list.d/jenkins.list
  apt-get update -y
  apt-get install -y jenkins
  usermod -aG docker jenkins              # Jenkins jobs can run docker commands
  systemctl enable jenkins
  systemctl restart jenkins
fi

echo
echo "================================================================"
docker --version
docker compose version
if [ "$WITH_JENKINS" = "1" ]; then
  echo "Jenkins:  http://$(curl -s --max-time 3 http://checkip.amazonaws.com || echo SERVER-IP):8080"
  echo "First admin password:"
  cat /var/lib/jenkins/secrets/initialAdminPassword 2>/dev/null || echo "(wait 30 s, then: sudo cat /var/lib/jenkins/secrets/initialAdminPassword)"
fi
echo "Log out and log in again so 'ubuntu' can run docker without sudo."
echo "================================================================"
