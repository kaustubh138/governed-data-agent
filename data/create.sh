#!/usr/bin/env bash
# Makes data/demo.sql and data/checksums.txt from a new Odoo 20 demo company.
#
# Odoo dates its demo data relative to today, so every run gives different data.
# The saved file is the one to use; run this only to replace it on purpose.
set -euo pipefail
cd "$(dirname "$0")"

odoo_image=odoo:20.0@sha256:839a056252415d56c130ac520c2fdb0cca2d851ad6c9d5f5eccce94f047aa5be
postgres_image=$(docker compose -f ../compose.yaml config --images)
name=gda-data-create-$$

clean_up() {
    docker rm --force --volumes "$name-odoo" "$name-db" >/dev/null 2>&1 || true
    docker network rm "$name" >/dev/null 2>&1 || true
    rm -f demo.sql.new checksums.txt.new
}
trap clean_up EXIT

run_psql() {
    docker exec -i "$name-db" psql -X -q -v ON_ERROR_STOP=1 -U odoo -d odoo "$@"
}

docker network create "$name" >/dev/null
docker run --detach --name "$name-db" --network "$name" \
    -e POSTGRES_USER=odoo -e POSTGRES_PASSWORD=odoo -e POSTGRES_DB=postgres \
    "$postgres_image" >/dev/null
for _ in $(seq 60); do
    docker exec "$name-db" pg_isready -q -h 127.0.0.1 && break
    sleep 1
done

echo "Creating the Odoo demo company..."
docker run --name "$name-odoo" --network "$name" \
    -e HOST="$name-db" -e USER=odoo -e PASSWORD=odoo "$odoo_image" \
    odoo --database odoo --init hr_timesheet --with-demo --stop-after-init --no-http \
    --log-level warn

echo "Keeping the demo tables..."
run_psql --single-transaction <keep.sql
# Choosing the tables, not the schema, leaves out "CREATE SCHEMA public", which a new
# database already has.
docker exec "$name-db" pg_dump -U odoo -d odoo --table 'public.*' --no-owner --no-privileges \
    >demo.sql.new
run_psql -At <checksums.sql >checksums.txt.new

mv demo.sql.new demo.sql
mv checksums.txt.new checksums.txt
echo "Wrote data/demo.sql and data/checksums.txt."
