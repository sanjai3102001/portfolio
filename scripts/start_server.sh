#!/bin/bash
set -xe

echo "--- Starting ApplicationStart hook ---"

APP_DIR="/home/ec2-user/portfolio"

# Install npm dependencies
cd "$APP_DIR"
npm install --production

# Create systemd service for the Node.js app
cat > /etc/systemd/system/portfolio.service << 'EOF'
[Unit]
Description=Portfolio Node.js App
After=network.target

[Service]
Type=simple
User=ec2-user
WorkingDirectory=/home/ec2-user/portfolio
ExecStart=/usr/bin/node app.js
Restart=on-failure
RestartSec=10
Environment=PORT=8080
StandardOutput=syslog
StandardError=syslog
SyslogIdentifier=portfolio

[Install]
WantedBy=multi-user.target
EOF

# Set ownership
chown -R ec2-user:ec2-user "$APP_DIR"

# Reload systemd and start
systemctl daemon-reload
systemctl enable portfolio
systemctl start portfolio

echo "--- ApplicationStart hook finished ---"
