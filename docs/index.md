---
html_theme.sidebar_secondary.remove: true
---

# Form Builder documentation

With the Form Builder you create web forms yourself, without any programming: registrations, applications, surveys, contact forms. You publish them under their own address or embed them in another website, and you evaluate the submissions in the Form Builder.

::::{only} not standalone
:::{card} Open the Form Builder
:class-card: waf-start-tool
:link: /admin/

Sign in with your email address or user name, and your password. The button **Open the Form Builder** at the top of every page of this documentation leads there, too.
:::
::::

:::{note}
**Looking for a form?** Every form has its own address, such as `https://<server>/en/<area>/<form>/`. Use the link you have been given. The start page of the server (`/`) never shows a form: it only says *There is no form for this URL*.
:::

## Your first form in five steps

1. Ask for access (contact: {{ contact }}), then [open the Form Builder](forms/getting-started.md#open-the-form-builder) and sign in.
2. In your area, [add a form page](forms/getting-started.md#create-a-form).
3. Add the [form fields](forms/fields.md): name, email address, a choice, a file upload …
4. Check it in the [preview](forms/getting-started.md#preview), then [publish](forms/getting-started.md#publish) it.
5. Share the link, or [embed the form](forms/embedding.md) in another website. The [submissions](forms/submissions.md) are listed in the Form Builder, and can be sent to you by email.

## Sections

::::{grid} 1 1 3 3
:gutter: 3

:::{grid-item-card} Creating forms
:link: forms/index
:link-type: doc

Create, publish, embed and evaluate forms. For everyone who builds forms.
:::

:::{grid-item-card} Administration
:link: admin/index
:link-type: doc

Branding, areas and permissions, API access. For the administrators of the Form Builder.
:::

:::{grid-item-card} Operations & development
:link: ops/index
:link-type: doc

Installation, configuration, deployment, backup, API reference. For the people who run the server.
:::
::::

## Frequent questions

- [The start page of the server shows no form](forms/faq.md#the-start-page-of-the-server-shows-no-form)
- [I cannot sign in](forms/faq.md#i-cannot-sign-in)
- [I do not see my form, or my area](forms/faq.md#i-do-not-see-my-form-or-my-area)
- [An uploaded file cannot be opened](forms/faq.md#an-uploaded-file-cannot-be-opened)
- [All questions](forms/faq.md)

## Help and contact

Access, questions and problems with this Form Builder: {{ contact }}.

Bugs and ideas for the software itself: the [issues](https://gitlab.gwdg.de/t.breitner/wagtail-api-forms/-/issues) of the project.

```{toctree}
:hidden:

forms/index
admin/index
ops/index
```
