# Installation

## Requirements

- Debian GNU/Linux 13 (trixie) or a similar Linux; the container image (`Dockerfile`) uses `python:3.13-slim-trixie`.
- Python 3.12 or newer (Django 6.1), `pip`, preferably in a virtual environment.
- `npm`, to bundle the static assets.
- System packages, see the `Dockerfile` for the full list:
  - `libldap2-dev`, `libsasl2-dev`: for sign-in via LDAP,
  - `libmagic-dev`: detects the type of uploaded files by their content,
  - `media-types`, `shared-mime-info`: the MIME databases the upload validation relies on (`/etc/mime.types`, `/usr/share/mime/`),
  - `gettext`: compiles the translations.
- Docker or Podman, for the ClamAV virus scanner (`docker-compose.yml`). Virus scanning can be switched off, see [Configuration](configuration.md#uploads).

## Install

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

npm install
cp env.template .env    # then adjust .env, see Configuration
./scripts/deploy.sh     # assets, collectstatic, translations, documentation, migrations
./manage.py createsuperuser
```

For development, `./manage.py runserver` serves the site; set `DEBUG=true` in `.env`.

## Background tasks

The task queue [huey](https://huey.readthedocs.io/) runs the virus scans and periodic maintenance. Start its consumer next to the web server:

```bash
./manage.py run_huey
```

In production, it runs as a systemd service, see [Deployment](deployment.md#task-queue-huey). Without it, uploaded files are never released (no virus scan), and the database snapshot, the session cleanup and scheduled publishing do not happen.

## Virus scanning

ClamAV runs in a container and listens on `127.0.0.1:3310` (`CLAMD_HOST`, `CLAMD_PORT` in `wagtail_api_forms/settings/base.py`):

```bash
docker-compose up
# or rootful via podman, for now:
podman-compose --podman-run-args='--replace' up
```

`./manage.py check` reports whether ClamAV is reachable. To run without virus scanning, set `FORMBUILDER_USE_ANTIVIR_SERVICE=false`.

## First steps in the admin

After the installation, sign in at `/admin/` with the superuser and set up:

1. **Languages**: **Settings** → **Locales**, add every language of the forms (English and German).
2. **Page tree**: below the root page, create a home page for the first language, make it the root page of the site (**Settings** → **Sites**), and translate it into every further language. Then create the areas, see [Areas and permissions](../admin/areas-and-permissions.md).
3. **Look**: branding, privacy notice and footer links, see [Look and settings](../admin/settings.md).
4. **Access**: groups and permissions, see [Areas and permissions](../admin/areas-and-permissions.md#give-access-to-an-area).
