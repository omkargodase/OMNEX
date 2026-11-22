#!/bin/sh
set -eu

: "${OMNEX_RUNTIME_PASSWORD:?OMNEX_RUNTIME_PASSWORD must be set}"
: "${OMNEX_MIGRATOR_PASSWORD:?OMNEX_MIGRATOR_PASSWORD must be set}"

psql \
  --set=ON_ERROR_STOP=1 \
  --username "$POSTGRES_USER" \
  --dbname "$POSTGRES_DB" \
  --set=omnex_runtime_password="$OMNEX_RUNTIME_PASSWORD" \
  --set=omnex_migrator_password="$OMNEX_MIGRATOR_PASSWORD" \
  --file=/tmp/omnex-init.sql
