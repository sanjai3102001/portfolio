#!/bin/bash
set -e

# Install Node.js 20 LTS
if ! command -v node &> /dev/null; then
  curl -fsSL https://rpm.nodesource.com/setup_20.x | bash -
  yum install -y nodejs
fi

# Install CodeDeploy agent dependencies
yum install -y ruby wget

# Install CodeDeploy agent if not already installed
if ! systemctl is-active --quiet codedeploy-agent; then
  cd /tmp
  wget https://aws-codedeploy-ap-south-2.s3.ap-south-2.amazonaws.com/latest/install
  chmod +x ./install
  ./install auto
  systemctl enable codedeploy-agent
  systemctl start codedeploy-agent
fi
