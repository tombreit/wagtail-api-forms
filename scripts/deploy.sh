#!/usr/bin/env bash
#
# App-level deploy steps shared by bare-metal and container deployments.
# Run from the project root, after Python and npm dependencies are installed.
#
set -euo pipefail

echo "[deploy] npm run build"
npm run --silent build

echo "[deploy] collectstatic"
python manage.py collectstatic --noinput

echo "[deploy] compilemessages"
# Only the project's catalogs: a virtualenv in the project directory (.venv,
# docs/ops/installation.md) holds packages' catalogs that msgfmt rejects. The
# catalogs of the documentation (docs/locale) belong to Sphinx, which compiles
# them in the docs build below; a broken one must not stop the deploy here.
python manage.py compilemessages \
    --ignore=assets/* \
    --ignore=node_modules/* \
    --ignore=staticfiles/* \
    --ignore=.venv/* \
    --ignore=docs/*

echo "[deploy] docs"
# Never stop a deploy over the documentation: the migrations below must run.
# A failed build keeps the documentation served so far (docs/build.py).
python docs/build.py html --lenient \
    || echo "[deploy] WARNING: documentation build failed, the previous one is still served"

echo "[deploy] migrate"
python manage.py migrate --noinput

echo "[deploy] done"
