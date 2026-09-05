#!/bin/bash

# Install Python dependencies
pip install -r requirements.txt

# Collect static files into staticfiles/ directory
python manage.py collectstatic --noinput

# Apply database migrations
python manage.py migrate --noinput
