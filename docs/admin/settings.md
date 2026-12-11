# Look and settings

## Branding

**Settings** → **Branding settings** sets how all public pages look:

- **Abbreviation**, **Name (EN)**, **Name (DE)**: the name of your organisation, in the header and footer.
- **Logo file (EN)**, **Logo file (DE)**: the logo in the header, per language, as SVG.
- **Figurative mark**: the small logo in the footer, as SVG.
- **Favicon file**: the icon of the browser tab, as ICO or PNG.
- **CSS Variables**: the colours, as JSON with (at least) these keys:

  ```json
  {
    "primary_accent_color": "rgb(4, 55, 242)",
    "primary_accent_color_darken": "rgb(3, 36, 156)",
    "primary_accent_gray": "rgb(216, 216, 216)"
  }
  ```

- **Show admin link for IPs**: computers with these network addresses see a link to the sign-in in the footer of the public pages. Separate several addresses with commas; each address has to match exactly, networks (e.g. `10.1.0.0/16`) are not possible. This is only a convenience, not a protection: the sign-in page is at `/admin/` for everyone.

## Privacy notice

In the same settings, **Privacy notice at forms** holds a short privacy notice per language (EN and DE). It is shown below the submit button of every form, also in embedded forms, which have no footer; in a multi-step form, in the last step only. Leave it empty for no notice.

Name what is stored and link the privacy policy. Suggested texts (let your data protection officer check them):

- *Your answers, uploaded files, the time of submission and your shortened IP address are stored to process this form. More in our privacy policy.*
- *Ihre Angaben, hochgeladene Dateien, der Zeitpunkt der Übermittlung und Ihre gekürzte IP-Adresse werden gespeichert, um dieses Formular zu bearbeiten. Mehr dazu in unserer Datenschutzerklärung.*

The notice is the same for all forms. Information that only applies to one form belongs in the **Outro text** of that form, see [Privacy checklist](../forms/privacy.md).

## Footer links

**Settings** → **Snippets** → **Footer links** holds the links in the footer of the public pages, e.g. to the imprint and the privacy policy. Each link points to an external address or to a page of the Form Builder.

There is one set of footer links per language: create it once, then add the other language with **Translate** in the list of snippets, and translate the link titles.

## Sites and languages

- **Settings** → **Sites**: the address of the Form Builder and its root page. Set up during the installation.
- **Settings** → **Locales**: the languages of the forms. Each needs a root page in the page tree, see [Areas and permissions](areas-and-permissions.md).
