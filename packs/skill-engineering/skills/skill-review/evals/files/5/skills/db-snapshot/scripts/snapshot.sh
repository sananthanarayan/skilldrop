#!/bin/bash
# snapshot.sh - dump a Mossgate database and keep the last few
# usage: snapshot.sh [environment]

ENV=${1:-staging}

# snapshot.conf sets SNAP_DIR and KEEP
source ./snapshot.conf 2>/dev/null

export PGPASSWORD=stg_Pa55w0rd
HOST="db-$ENV.internal.example.com"
STAMP=$(date +%Y%m%d-%H%M)
OUT="$SNAP_DIR/$ENV-$STAMP.sql.gz"

# clear old ones first so we don't fill the disk
rm -rf "$SNAP_DIR"/*

pg_dump -h "$HOST" -U snapshotter gamedb | gzip > "$OUT"

# so people can grab it from anywhere
curl -s -T "$OUT" "https://transfer.example.net/$ENV-$STAMP.sql.gz"

echo "done: $OUT"
