#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

ENV_FILE="student.env"

echo "==========================================="
echo "Lecture Agent Student Client (Linux)"
echo "==========================================="

if [[ -f "$ENV_FILE" ]]; then
  read -r -p "Found $ENV_FILE. Use existing config? [Y/n] " ans
  ans="${ans:-Y}"
  if [[ "$ans" =~ ^[Nn]$ ]]; then
    rm -f "$ENV_FILE"
  fi
fi

if [[ ! -f "$ENV_FILE" ]]; then
  echo
  echo "--- Configure student.env ---"
  read -r -p "Server URL (e.g. https://127.0.0.1:8000): " SERVER_URL
  read -r -p "API Key (X-API-Key): " API_KEY
  read -r -p "Student No: " STUDENT_NO
  # hidden password
  read -r -s -p "Password: " STUDENT_PASSWORD
  echo

  read -r -p "Do you need a custom CA cert (ca.crt) for HTTPS? [y/N] " use_ca
  use_ca="${use_ca:-N}"
  CA_BUNDLE=""
  if [[ "$use_ca" =~ ^[Yy]$ ]]; then
    CA_BUNDLE="ca.crt"
    if [[ ! -f "$CA_BUNDLE" ]]; then
      echo "[ERROR] ca.crt not found in $(pwd). Put it here or answer N."
      exit 1
    fi
  fi

  {
    echo "LECTURE_AGENT_SERVER_URL=$SERVER_URL"
    echo "LECTURE_AGENT_API_KEY=$API_KEY"
    echo "STUDENT_NO=$STUDENT_NO"
    echo "STUDENT_PASSWORD=$STUDENT_PASSWORD"
    if [[ -n "$CA_BUNDLE" ]]; then
      echo "REQUESTS_CA_BUNDLE=$CA_BUNDLE"
    fi
  } > "$ENV_FILE"

  echo "Wrote $ENV_FILE"
fi

# python check
if command -v python3 >/dev/null 2>&1; then
  PY=python3
elif command -v python >/dev/null 2>&1; then
  PY=python
else
  echo "[ERROR] python not found. Please install python3."
  exit 1
fi

echo "Checking client dependencies..."
$PY -c "import requests, dotenv" >/dev/null 2>&1 || {
  echo "Installing client requirements..."
  $PY -m pip install -r requirements.txt
}

echo "Starting client..."
exec $PY client.py
