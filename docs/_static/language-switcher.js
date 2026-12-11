// The language switcher (_templates/language-switcher.html):
// - keep the section of the page: the anchors are made from the English
//   headings, so they are the same in every language
// - remember the chosen language for /docs/, which sends visitors to the
//   documentation in their language (_root/redirect.html)
document.addEventListener("click", (event) => {
  const link = event.target.closest(".waf-language-link");
  if (!link) {
    return;
  }
  if (window.location.hash) {
    link.hash = window.location.hash;
  }
  try {
    window.localStorage.setItem("waf-docs-language", link.hreflang);
  } catch (error) {
    // Storage blocked: /docs/ goes by the browser's languages
  }
});
