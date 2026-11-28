#!/bin/bash
set -e

# Stop the existing Node.js app if running
if systemctl is-active --quiet portfolio; then
  systemctl stop portfolio
fi

# Clean the deployment directory
if [ -d "/home/ec2-user/portfolio" ]; then
  rm -rf /home/ec2-user/portfolio/*
fi
