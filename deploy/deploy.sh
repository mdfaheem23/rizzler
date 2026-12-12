#!/usr/bin/env bash
set -e

REPO_DIR="$(cd "$(dirname "$0")/.." && pwd)"

echo "==> Pulling latest code..."
cd "$REPO_DIR"
git pull

echo "==> Syncing Python dependencies..."
uv sync

echo "==> Copying frontend assets..."
sudo mkdir -p /var/www/rizzler
sudo cp -r src/frontend/* /var/www/rizzler/

echo "==> Restarting backend service..."
sudo systemctl restart rizzler

echo "==> Reloading Nginx..."
sudo systemctl reload nginx

echo "Done."
