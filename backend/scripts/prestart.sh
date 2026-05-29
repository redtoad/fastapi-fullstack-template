#!/usr/bin/env bash

set -e
set -x

# Wait for the DB to be ready
python src/backend_pre_start.py

# Run Alembic migrations
alembic upgrade head
