// Language switch for the legal pages. Reads <html lang> and data-page.
// Storage access is wrapped in try/catch: the pages must work without it.
(function () {
  var KEY = 'onus-lang';
  var LANGS = ['en', 'ko', 'ja'];
  var PREFIX = { en: '', ko: '/ko', ja: '/ja' };
  var root = document.documentElement;
  var current = root.getAttribute('lang');
  var page = root.getAttribute('data-page');

  function pathFor(lang) {
    return PREFIX[lang] + '/' + page + '/';
  }

  function getStored() {
    try {
      var value = window.localStorage.getItem(KEY);
      return LANGS.indexOf(value) !== -1 ? value : null;
    } catch (e) {
      return null;
    }
  }

  function setStored(lang) {
    try {
      window.localStorage.setItem(KEY, lang);
    } catch (e) {}
  }

  // First device language that the site supports, by primary subtag.
  function deviceLang() {
    var list = navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language];
    for (var i = 0; i < list.length; i++) {
      var primary = String(list[i] || '').toLowerCase().split('-')[0];
      if (LANGS.indexOf(primary) !== -1) {
        return primary;
      }
    }
    return null;
  }

  if (LANGS.indexOf(current) === -1 || !page) {
    return;
  }

  // The automatic redirect runs only from the English pages, so a direct link
  // to a ko or ja page is never overridden. A stored choice also disables it.
  if (current === 'en' && !getStored()) {
    var detected = deviceLang();
    if (detected && detected !== current) {
      window.location.replace(pathFor(detected));
      return;
    }
  }

  var select = document.getElementById('lang-select');
  if (select) {
    select.hidden = false;
    select.addEventListener('change', function () {
      var lang = select.value;
      if (LANGS.indexOf(lang) === -1) {
        return;
      }
      setStored(lang);
      if (lang !== current) {
        window.location.href = pathFor(lang);
      }
    });
  }
})();
