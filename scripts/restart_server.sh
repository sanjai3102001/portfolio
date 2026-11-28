#!/bin/bash
set -xe

echo "--- Restarting portfolio service ---"
systemctl restart portfolio
echo "--- Restart complete ---"
