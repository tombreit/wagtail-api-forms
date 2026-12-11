# API access

Other systems can fetch the submissions of a form via the API, e.g. to process applications further. Each system gets an API user with a token, and the token is allowed for single forms.

## Grant access

1. **Create the API user and its token.** This is done by the operators, see [API](../ops/api.md#api-users).
2. **Allow the token for a form**: menu **Token Forms** → add an entry with the **Form** and the **API user** (shown as user name and token).
3. Repeat step 2 for every form, and for **every language version** of a form: each is a page of its own.

Give the token to the people running the other system, together with the [API reference](../ops/api.md). Treat it like a password.

## Revoke access

Delete the entry in **Token Forms** to revoke the access to one form. To revoke a token altogether, ask the operators to delete it.

## Good to know

- A copied form has no API access; add it for the copy.
- Administrators can use the API with their own account, too: they see the submissions of all forms that have an entry in **Token Forms**.
