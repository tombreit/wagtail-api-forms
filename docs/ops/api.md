# API

The API lists the submissions of the forms an API user may access, newest first. It is read-only.

## On and off

The API is off by default. Administrators switch it on in the admin, see [API access](../admin/api-access.md#switch-the-api-on-or-off).

While it is off, the address of the API behaves like any unknown address, for every token and every signed-in user: a redirect to the language of the visitor, then *Page not found* (404). Tokens and the entries in **Token Forms** are kept, and work again once the API is switched on. Links to uploaded files do not depend on this setting.

## Request

```bash
curl -H "Authorization: Token 0123456789abcdef0123456789abcdef01234567" \
     https://forms.example.org/api/formsubmission/v2/
```

- **Endpoint**: `GET /api/formsubmission/v2/`
- **Authentication**: `Authorization: Token <key>`. A browser session of a signed-in user works as well.
- **Pagination**: 20 submissions per page; `?page=2` for the next page. `?page_size=` can only make pages smaller.
- The API sends no CORS headers: call it from a server, not from JavaScript of another website.

## Response

```json
{
  "count": 42,
  "next": "https://forms.example.org/api/formsubmission/v2/?page=2",
  "previous": null,
  "results": [
    {
      "id": "3f1c2a8e-5b7d-4c1e-9a2f-6d8e0b4c7a91",
      "form_page_title": "Workshop",
      "form_page_url": "https://forms.example.org/en/it-department/workshop/",
      "form_page_slug": "workshop",
      "submit_time": "2027-03-01T10:15:30.123456+01:00",
      "form_data_api": [
        {"label": "Name", "name": "name", "field_type": "singleline", "value": "Ada Lovelace"},
        {"label": "Sessions", "name": "sessions", "field_type": "checkboxes", "value": ["Talk", "Workshop"]},
        {"label": "CV", "name": "cv", "field_type": "document", "value": "https://forms.example.org/attachments/4b0e…__cv.pdf"}
      ]
    }
  ]
}
```

- `name` is the internal field name: it stays the same when the label is changed, so use it rather than `label` to map the answers.
- `field_type`: e.g. `singleline`, `multiline`, `email`, `number`, `url`, `checkbox`, `checkboxes`, `dropdown`, `multiselect`, `radio`, `date`, `datetime`, `hidden`, `image`, `document`, `multiplechoicetypeahead`.
- Uploaded files are links. The API user's server can open them only if its address is in `FORMBUILDER_WHITELIST_IPS_ATTACHMENT_REQUEST`, and once the virus scan has passed.

## Which submissions

- An **API user** sees the submissions of the forms its token is allowed for in **Token Forms**, see [API access](../admin/api-access.md).
- A **superuser** sees the submissions of all forms that have an entry in **Token Forms**.
- Everyone else gets an empty list.

## API users

An API user is a user without a password, with a token:

```bash
./manage.py shell -c "
from django.contrib.auth import get_user_model
get_user_model().objects.create_user('crm-system')
"
./manage.py drf_create_token crm-system
```

The token can also be managed in the Django admin: `/django-admin/authtoken/tokenproxy/`. Then allow it for the forms, see [API access](../admin/api-access.md).
