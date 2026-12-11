# Areas and permissions

## The page tree

The Form Builder has one root page per language, set up during the installation. Below it are the **areas** (*container pages*), and below these the **form pages**:

```text
English               /en/
├── IT department     /en/it-department/
│   ├── Workshop      /en/it-department/workshop/
│   └── …
└── Library           /en/library/
Deutsch               /de/
├── IT-Abteilung      /de/it-abteilung/
└── …
```

Areas group the forms of a department or project, and carry the permissions: whoever may edit an area may create and edit the forms in it. Areas and language root pages show no form of their own, only *There is no form for this URL*.

## Create an area

1. **Pages** → the language root page → **Add child page**.
2. Enter the title; it also makes the address (**Slug**, tab **Promote**).
3. **Publish**.
4. For every further language: in the actions menu of the area, **Translate**, then translate the title and publish. Only then can the forms in the area be translated into that language.

## Give access to an area

Permissions are given to groups, not to single users.

1. **Settings** → **Groups** → add a group, e.g. "Forms IT department".
2. Under the general permissions, tick **Can access Wagtail admin** (section *Wagtail admin*). Without it, the members cannot sign in.
3. Under **Page permissions**, add the area and tick:
   - **Add**: create forms, and edit the forms one has created,
   - **Edit**: edit all forms of the area, and see their submissions,
   - **Publish**: publish and unpublish forms.
4. Add the page permissions for the area **in every language**: each translation of an area is a page of its own.
5. Add the users to the group (**Settings** → **Users**), or have them added through the user directory (see below).

Who may edit a form sees its submissions, in the menu **Forms**.

## Onboarding a new user

Three steps, often done by different people:

1. **Signing in.** With a user directory, the person has to be a member of one of the directory groups that may sign in (see below). These groups are usually managed by the IT department.
2. **Entering the Form Builder.** A group with **Can access Wagtail admin**. With a mirrored directory group (see below), this comes with step 1.
3. **An area.** Membership in a group with the page permissions of the area, see [Give access to an area](#give-access-to-an-area).

After steps 1 and 2, the person can sign in; until step 3, the start page of the Form Builder tells them that they have no area yet.

New users write to the contact for access that the operators set (`FORMBUILDER_CONTACT_EMAIL`, see [Configuration](../ops/configuration.md#general)). It is shown on the sign-in page, on that start page, and in this documentation. Set it to whoever coordinates the three steps, e.g. the IT service desk.

## Sign-in with the user directory (LDAP)

If the Form Builder is connected to a user directory (LDAP or Active Directory), people sign in with their work account: with their email address or their user name. Passwords are managed in the directory, not in the Form Builder.

- Only members of one of three directory groups may sign in at all, set up by the operators (see [Configuration](../ops/configuration.md#user-directory-ldap)): one for administrators, two for everyone else (staff and editors).
- Members of the administrators' directory group become administrators (Wagtail superusers): they may do everything.
- For the directory groups listed by the operators (`AUTH_LDAP_MIRROR_GROUPS`), the memberships are copied into the group of the same name in the Form Builder at every sign-in. So: create a group in the Form Builder named exactly like the directory group, give it the permissions, and all members of the directory group get them at their next sign-in.

Without a user directory, create the accounts under **Settings** → **Users**.
