#!/usr/bin/env bash
set -o errexit
pip3 install -r requirement.txt
python3 manage.py collectstatic --no-input
python3 manage.py migrate