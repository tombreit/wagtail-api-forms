# Embedding a form

A form can be shown inside another website, e.g. on the page of an event, with an iframe. The embedded form has no header and footer of its own, and its height adapts to its content.

## Before you start

The website that embeds the form has to be **approved** by the administrators of the Form Builder; otherwise the browser refuses to show the form. Tell them the address of the website, e.g. `https://www.example.org`.

## The embed code

Paste this code into the page of the other website, e.g. as an HTML block of its content management system. Replace the address of the form and the title:

```html
<style>
  iframe[data-waf-resize] {
    width: 100%;
    height: 100vh; /* until the first resize, and a scrollable fallback without JS */
    border: 0;
  }
</style>
<iframe
  data-waf-resize
  title="Registration for the workshop"
  src="https://forms.example.org/en/events/workshop/?embed=true"
></iframe>
<script async src="https://forms.example.org/static/iframeresizer/iframeResizer.js"></script>
```

- `?embed=true` at the end of the address of the form is what removes the header and footer, and adapts the height.
- `title` describes the form for screen readers. If it is missing, the title of the form page is used.
- Every iframe with the attribute `data-waf-resize` is picked up automatically, also several on one page.

After submitting, the thank-you page is shown in the iframe, too, and the page scrolls to the top of the form, so the validation errors or the thank-you text are visible. The [privacy notice](privacy.md) below the submit button is shown in embedded forms as well.

For a form in several languages, embed the language version that matches the page: an embedded form has no language switcher.

## Troubleshooting

Look at the browser console of the embedding page (developer tools, usually F12):

- *has not responded within 5 seconds*: the address of the form lacks `?embed=true`.
- The browser refuses to show the form: the website is not approved yet, see above.
- A *GPLv3 License Version* notice, once per browser session, is expected.

## For web developers

The automatic height comes from [iframe-resizer](https://iframe-resizer.com) by [davidjbradshaw](https://github.com/davidjbradshaw/iframe-resizer), used under the terms of its GPLv3 open source license. The license key and the height calculation are set by the form page, so embedding sites need no configuration.

To size an iframe yourself, call `iframeResize(options, selector)` once the script has loaded, e.g. for an iframe inserted after the page has loaded (only iframes present on page load are picked up automatically), or `iframeResize({ log: 'expanded' }, '#my-form')` to debug the sizing in the browser console. The options are documented at <https://iframe-resizer.com/api/parent/>; leave `waitForLoad` off, as it can stop the asynchronously loaded script from initialising.

Older embed code with `iFrameResize()` (iframe-resizer 4) keeps working. Options it no longer needs:

| Option of iframe-resizer 4 | Now |
| --- | --- |
| `heightCalculationMethod` | remove it, the method is detected automatically |
| `minHeight`, `maxHeight` | CSS `min-height`, `max-height` on the iframe |
| `sizeHeight`, `sizeWidth`, `autoResize` | `direction` (default `'vertical'`) |
