# Configuration

The Form Builder is configured with environment variables, read from the file `.env` in the project directory. Copy `env.template` to `.env` and adjust it. Variables without a default are required: the site does not start without them.

## General

| Variable | Default | Meaning |
| --- | --- | --- |
| `SECRET_KEY` | – | Django's secret key; long and random, keep it secret. |
| `DEBUG` | `false` | `true` only for development: no HTTPS redirect, any host allowed, emails printed to the console. |
| `ALLOWED_HOSTS` | – | Host names of the site, comma separated, e.g. `forms.example.org`. Ignored with `DEBUG=true`. |
| `WAGTAILADMIN_BASE_URL` | – | Protocol and host of the site, without a path, e.g. `https://forms.example.org`. Used for links in notification emails. |
| `FORMBUILDER_CONTACT_EMAIL` | empty | Whom new users ask for access, and everyone with questions: an address or `Name <address>`, e.g. `"IT-Service <it@example.org>"`. Shown on the sign-in page, on the start page of the admin for users without an area, and in the documentation (built at deploy time: rebuild it after a change, `python docs/build.py html`). Empty: a general note to contact the administrators. |

## Email

| Variable | Default | Meaning |
| --- | --- | --- |
| `EMAIL_HOST`, `EMAIL_PORT` | – | The SMTP server. |
| `DEFAULT_FROM_EMAIL` | – | Sender of the submission emails of forms without a **From address**. |
| `SERVER_EMAIL` | – | Sender of error emails to `DJANGO_ADMINS`. |
| `EMAIL_SUBJECT_PREFIX` | – | Subject prefix of error emails, e.g. `"[forms.example.org] "`. |
| `DJANGO_ADMINS` | – | Who gets error emails: `Name:email`, comma separated. |

The Form Builder waits up to 10 seconds for the mail server (`EMAIL_TIMEOUT` in `wagtail_api_forms/settings/base.py`). A submission email that cannot be sent is written to the error log of the web server, with the id of the submission but without its answers. If the mail server refuses an address, `DJANGO_ADMINS` get an email as well.

## Embedding

| Variable | Default | Meaning |
| --- | --- | --- |
| `FORMBUILDER_CSP_FRAME_ANCESTORS` | – | Websites that may embed form pages in an iframe, comma separated, e.g. `"https://www.example.org,https://intranet.example.org"`. All other pages, the admin included, can only be framed by the site itself. |

## Submissions

A form accepts up to 100 submissions from one network (IPv4 /24, IPv6 /48) within 10 minutes; the next ones are answered with status 429 and a message. To change this, edit `FORMBUILDER_SUBMISSION_LIMIT` and `FORMBUILDER_SUBMISSION_LIMIT_PERIOD` in `wagtail_api_forms/settings/base.py`.

The network is taken from the address of the connection (`REMOTE_ADDR`), and also shown in the submission list. Behind a proxy, let the web server set it to the address of the client, e.g. with Apache's `mod_remoteip`; otherwise all visitors count as one network.

## Uploads

| Variable | Default | Meaning |
| --- | --- | --- |
| `FORMBUILDER_MAX_UPLOAD_MB` | `3` | Maximum size of an uploaded file, in megabytes. |
| `FORMBUILDER_ALLOWED_IMAGE_FILE_TYPES` | `.jpg,.jpeg,.png` | File types of **Image file** fields, for all forms. |
| `FORMBUILDER_ALLOWED_DOCUMENT_FILE_TYPES` | `.pdf,.txt` | File types of **Document file** fields for new forms; administrators can change them per form. |
| `FORMBUILDER_USE_ANTIVIR_SERVICE` | `true` | Scan uploads with ClamAV. With `false`, files are released without a scan. |
| `FORMBUILDER_WHITELIST_IPS_ATTACHMENT_REQUEST` | – | Network addresses that may open uploaded files without signing in, comma separated, exact addresses (no networks), e.g. a server that processes submissions. Compared with the address of the connection (`REMOTE_ADDR`); behind a proxy, let the web server set it to the address of the client, e.g. with `mod_remoteip` in Apache. |

## User directory (LDAP)

With `AUTH_LDAP=true`, people sign in with their directory account (email address or `sAMAccountName`), and the following variables are required. Passwords are then managed in the directory only.

| Variable | Default | Meaning |
| --- | --- | --- |
| `AUTH_LDAP` | `false` | Sign in via LDAP / Active Directory. |
| `AUTH_LDAP_SERVER_URI` | – | e.g. `ldaps://ldap.example.org` |
| `AUTH_LDAP_BIND_DN`, `AUTH_LDAP_BIND_PASSWORD` | – | The account used to search the directory. |
| `AUTH_LDAP_USERS_DN` | – | Where users and groups are searched, e.g. `cn=Users,dc=example,dc=org`. |
| `AUTH_LDAP_GROUP_SUPERUSERS` | – | DN of the group whose members become administrators (superusers). |
| `AUTH_LDAP_GROUP_STAFF` | – | DN of a group whose members may sign in. |
| `AUTH_LDAP_GROUP_EDITORS` | – | DN of a group whose members may sign in. |
| `AUTH_LDAP_MIRROR_GROUPS` | – | Names of directory groups whose memberships are copied into the groups of the same name at every sign-in, comma separated. See [Areas and permissions](../admin/areas-and-permissions.md#sign-in-with-the-user-directory-ldap). |

The Form Builder waits up to 5 seconds for each answer of the directory (`AUTH_LDAP_CONNECTION_OPTIONS` in `wagtail_api_forms/settings/ldap.py`); without one, signing in fails like with a wrong password. With `ldaps://`, the certificate of the directory has to be valid, in development as well. If it is issued by an authority of your own, install that on the computer, or name its file in the environment variable `LDAPTLS_CACERT`.

Only members of one of the three groups `AUTH_LDAP_GROUP_*` may sign in. What they may do in the admin is decided by the permissions of their groups.
