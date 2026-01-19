#!/bin/bash

# Git deployment commands for MMRaster arbitrage bot

echo "=== Initializing Git Repository ==="
git init
git add .
git commit -m "Initial commit: Multi-exchange futures arbitrage bot"

echo ""
echo "=== Adding Remote Repository ==="
git remote add origin https://github.com/qazqwerty617/MMRaster.git

echo ""
echo "=== Pushing to GitHub ==="
git branch -M main
git push -u origin main

echo ""
echo "✅ Code pushed to GitHub successfully!"
echo ""
echo "Next steps:"
echo "1. SSH to your server"
echo "2. Clone the repository"
echo "3. Follow the deployment instructions in DEPLOY.md"
