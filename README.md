# rizzler
rizzler is a multi-agent RAG system — a hospital medical assistant chatbot backed by NeMo Guardrails, LangGraph, ChromaDB, and Groq.

## Local development

```bash
cp .env.example .env   # fill in GROQ_API_KEY etc.
cd src
uv run uvicorn backend.main:app --port 8000
# open src/frontend/index.html in a browser or via Live Server
```

## Deployment

Production stack: **AWS EC2 (Ubuntu)** · **Nginx** (reverse proxy + static files) · **systemd** · **uv**

### First-time setup on the server

```bash
# 1. Clone and install
git clone https://github.com/mdfaheem23/rizzler /home/ubuntu/rizzler
cd /home/ubuntu/rizzler
uv sync

# 2. Install the systemd service
sudo cp deploy/rizzler.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now rizzler

# 3. Configure Nginx
sudo mkdir -p /var/www/rizzler
sudo cp -r src/frontend/* /var/www/rizzler/
sudo cp deploy/nginx.conf /etc/nginx/sites-available/rizzler
sudo ln -s /etc/nginx/sites-available/rizzler /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx
```

### Subsequent deployments

```bash
bash deploy/deploy.sh
```

This pulls the latest code, runs `uv sync`, copies the frontend, and restarts the service and Nginx.

### Environment variables (`.env`)

| Variable | Description |
|---|---|
| `GROQ_API_KEY` | Groq API key |
