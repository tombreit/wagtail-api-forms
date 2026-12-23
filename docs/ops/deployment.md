# Deployment

## Deploy steps

`scripts/deploy.sh` runs the app-level steps of a deployment, both on a server and in the container: bundle the assets (`npm run build`), `collectstatic`, `compilemessages`, build the documentation and `migrate`. A failed documentation build does not stop the deployment; the previous documentation stays online (`python docs/build.py html --lenient`).

On a server, a git `post-receive` hook checks out the code, installs the requirements, runs `scripts/deploy.sh`, restarts huey, reloads the app and runs `check --deploy`:

```{literalinclude} ../../scripts/git-hook-post-receive.sh
:language: bash
```

The container image (`Dockerfile`) runs `scripts/deploy.sh` at start, then gunicorn. It is meant for a single replica: with several, move `migrate` into a release step. The image contains neither `.env` nor `_data/`: mount both into `/app/`. The user in the container (`wagtail`) must be able to read `.env` and to write to `_data/`.

## Web server (Apache and mod_wsgi)

```{literalinclude} ../configs/apache.conf
:language: apacheconf
```

```{danger}
Do **not** let the web server serve `_data/attachments/`. These files are served by the Form Builder, which checks that the user may edit the form or the request comes from an allowed address, and that the virus scan has passed.
```

- `LimitRequestBody` has to leave room for all uploads of a form together: the number of its upload fields times `FORMBUILDER_MAX_UPLOAD_MB`.
- `request-timeout` (seconds) restarts a process of the Form Builder in which a request does not end. It includes the time of an upload, so leave enough for slow connections.
- The address rule covers the sign-in page, as it is part of `/admin/`. Forms, uploaded files, the API and the documentation are not affected.
- Do not put the huey database into the global `/tmp/`: Apache runs with `PrivateTmp`, so mod_wsgi could not put tasks on the queue ([details](https://stackoverflow.com/questions/68185057/huey-db-task-successfully-registered-by-consumer-but-does-not-receive-execut)). The Form Builder keeps it in `_data/db/`.
- Set `WSGIPassAuthorization On`, otherwise the API never sees the token ([Django REST framework](https://www.django-rest-framework.org/api-guide/authentication/#apache-mod_wsgi-specific-configuration)).

## Task queue (huey)

The huey consumer runs as a systemd user service:

```{literalinclude} ../configs/wagtailapiforms-huey.service
:language: ini
```

It runs these tasks:

| Task | When |
| --- | --- |
| Virus scan of an uploaded file | after each upload; retried three times on errors |
| Database snapshot (`_data/db/db.snapshot.sqlite3`) | every hour |
| Delete expired sessions (`clearsessions`) | daily at 03:30 |
| Publish and unpublish scheduled pages (`publish_scheduled`) | every 5 minutes |

## Documentation

The documentation is served by the site under `/docs/`, from `_run/docs/html/` (WhiteNoise, setting `MORE_WHITENOISE`). `scripts/deploy.sh` builds it; see [Development](development.md#documentation).
