#!/usr/bin/env bash
# Script de build usado na publicação (Render)
set -o errexit
pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate --no-input
# Dados de demonstração (usuário demo + 60 produtos) só se SEED=1
if [ "$SEED" = "1" ]; then python manage.py seed; fi
