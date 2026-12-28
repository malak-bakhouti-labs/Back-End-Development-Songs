#!/usr/bin/env bash
set -euo pipefail
python3.9 -m venv --system-site-packages "$HOME/.virtualenvs/backend-songs-venv"
source "$HOME/.virtualenvs/backend-songs-venv/bin/activate"
python --version
python -c "import flask, pytest, requests, pymongo" || python -m pip install Flask==3.0.3 pytest==8.3.3 requests pymongo==4.10.1
echo "Environment setup completed: backend-songs-venv"
