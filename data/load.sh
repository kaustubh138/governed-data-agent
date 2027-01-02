#!/usr/bin/env bash
# Starts Postgres in a container and loads the demo data into the database "demo".
#
# The data goes into "demo_loading" first. It is renamed to "demo" only after every
# table matches data/checksums.txt, so a partly loaded database is never called "demo".
set -euo pipefail

file=${1:?"usage: data/load.sh <sql file>"}
port=${GDA_DB_PORT:-5433}
folder=$(dirname "$0")

fail() {
    echo "Error: $1" >&2
    exit 1
}

run_psql() {
    docker compose exec -T -e PGOPTIONS=--client-min-messages=warning db psql -X -q -v ON_ERROR_STOP=1 -U postgres "$@"
}

docker info >/dev/null 2>&1 || fail "Docker isn't running. Start Docker, then try again."

if ! output=$(docker compose up --detach --wait 2>&1); then
    echo "$output" >&2
    case $output in
        *"already allocated"* | *"already in use"* | *"ports are not available"*)
            fail "port $port is taken. Choose another: GDA_DB_PORT=5434 make data" ;;
        *) fail "Postgres didn't start. Docker's message is above." ;;
    esac
fi

trap 'echo "Error: the load was interrupted. Run make data again." >&2; exit 130' INT TERM

run_psql -c "DROP DATABASE IF EXISTS demo WITH (FORCE)" \
    -c "DROP DATABASE IF EXISTS demo_loading WITH (FORCE)" \
    -c "CREATE DATABASE demo_loading" ||
    fail "the old demo database couldn't be replaced. Is another load running?"

run_psql -d demo_loading >/dev/null <"$file" ||
    fail "the data couldn't be loaded, so there is no demo database. Run make data again."

run_psql -d demo_loading -At <"$folder/checksums.sql" | diff "$folder/checksums.txt" - ||
    fail "the loaded data doesn't match data/checksums.txt, so there is no demo database."

run_psql -c "ALTER DATABASE demo_loading RENAME TO demo"
echo "The demo database is ready on 127.0.0.1:$port."
