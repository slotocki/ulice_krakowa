/** Shared presentation boundary: safe DOM nodes, link policy, i18n-aware dates.
 * All data reaches the page through textContent; no function here accepts HTML. */
(() => {
  'use strict';
  // Archival corpora served by sources.html.
  const DOCS = Object.freeze(['drk_1880', 'drk_1912', 'podgorze_1917', 'drk_1926_1933',
    'okupacja_1940_1941', 'prl_1951_1955', 'rozszerzenie_1973_1975', 'dekomunizacja_1991']);
  const PAGES = ['index.html', 'sources.html', 'drk1912.html'];
  // Exact hostnames, never suffix/substring matching. This is a transport policy, not evidence.
  const WIKI_HOSTS = ['pl.wikipedia.org', 'en.wikipedia.org', 'de.wikipedia.org'];
  const HOSTS = {
    source: new Set([...WIKI_HOSTS, ...`rcin.org.pl commons.wikimedia.org creativecommons.org www.gnu.org
      msip.krakow.pl msip.um.krakow.pl www.openstreetmap.org
      www.bip.krakow.pl bip.krakow.pl jbc.bj.uj.edu.pl polona.pl encyklopedia.pwn.pl sjp.pwn.pl
      www.poczetkrakowski.pl encyklopediakrakowa.pl www.krakow.pl krakow.pl niebieskaeskadra.pl
      zzm.krakow.pl wodociagi.krakow.pl www.zck-krakow.pl zck-krakow.pl uzdrowisko.krakow.pl
      dir.icm.edu.pl wiadomoscipodgorze.pl muzeumkrakowa.pl bip.malopolska.pl dzielnica3.krakow.pl
      wolnelektury.pl historia.agh.edu.pl historiawisly.pl www.wmpp.org.pl podgorze.pl sp49.edu.pl
      zpkwm.pl mnk.pl zwycieska.diecezja.pl parafiagaj.pl scj.pl janchrzciciel.eu parafiabiezanow.pl
      parafiabronowice.pl plaszow.scj.pl krakowianie1939-56.mhk.pl www.centrumjp2.pl
      www.slownik.ihpan.edu.pl katyn.muzeumwp.pl archimemory.pl eteryt.stat.gov.pl radiokrakow.pl
      krakow.geoportal2.pl nazaretanki.pl mogila.cystersi.pl encysol.pl katynpromemoria.pl
      sp56.krakow.pl muzhp.pl uj.edu.pl zoo-krakow.pl
      rep.up.krakow.pl glos-tn.krakow.pl www.rmf24.pl www.sejm-wielki.pl dzielnica9.krakow.pl
      web.archive.org www.tygodnikpowszechny.pl www.przeglepidemiol.pzh.gov.pl journals.akademicka.pl services.gugik.gov.pl
      swwojciech.com bazhum.muzhp.pl listawykletych.pl dawnemapykrakowa.pl ejournals.eu
      dziennikpolski24.pl www.kwiatek.krakow.pl kody.miastoliteratury.pl gazetakrakowska.pl www.radiokrakow.pl
      studialinguistica.uken.krakow.pl dzieje.pl www.dzielnica18.krakow.pl`.split(/\s+/)]),
    image: new Set(['commons.wikimedia.org', 'upload.wikimedia.org']),
    wiki: new Set(WIKI_HOSTS)
  };
  const text = v => (typeof v === 'string' || typeof v === 'number') ? String(v) : '';
  const localize = (v, fallback) => window.krakowI18n.localize(v, fallback);
  const t = (key, ...args) => window.krakowI18n.t(key, ...args);
  const lang = () => window.krakowI18n.currentLang;

  function node(tag, className = '', value) {
    const el = document.createElement(tag);
    el.className = className; // Call sites supply static classes only.
    if (value !== undefined) el.textContent = text(value);
    return el;
  }

  function url(value, context = 'source') {
    if (typeof value !== 'string' || !value || value !== value.trim() || /[\u0000-\u001f\u007f\\]/.test(value)) return null;
    try {
      if (context === 'reader' || context === 'data') {
        if (value.includes(' ')) return null;
        const rawPath = value.split(/[?#]/, 1)[0];
        const allowed = context === 'reader' ? PAGES : DOCS.map(id => `data/sources/${id}.json`);
        // Helpers return absolute local URLs. Revalidation must accept exactly those
        // paths, without accepting path traversal or an arbitrary same-origin page.
        const absolutePaths = allowed.map(path => new URL(path, document.baseURI).href);
        if (!allowed.includes(rawPath) && !absolutePaths.includes(rawPath)) return null;
        const parsed = new URL(value, document.baseURI);
        if (parsed.origin !== window.location.origin || parsed.username || parsed.password) return null;
        return parsed.href;
      }
      if (!value.startsWith('https://')) return null;
      // Only an ASCII space within the external path may be canonicalized.
      // Never normalize whitespace in authority, query, fragment or local paths.
      const authority = value.slice(8).split(/[/?#]/, 1)[0];
      const rawPath = value.split(/[?#]/, 1)[0];
      if (authority.includes(' ') || value.slice(rawPath.length).includes(' ')) return null;
      const parsed = new URL(value);
      if (parsed.protocol !== 'https:' || parsed.username || parsed.password || parsed.port) return null;
      return HOSTS[context]?.has(parsed.hostname) ? parsed.href : null;
    } catch { return null; }
  }

  function reader(path, params = {}, hash = '') {
    if (!PAGES.includes(path)) return null;
    const parsed = new URL(path, document.baseURI);
    for (const [key, value] of Object.entries(params)) parsed.searchParams.set(key, text(value));
    if (hash) parsed.hash = encodeURIComponent(text(hash));
    return url(path + parsed.search + parsed.hash, 'reader');
  }

  /** Link when the URL passes the policy, plain text otherwise. */
  function link(label, value, context = 'source', className = '') {
    const safe = url(value, context);
    if (!safe) return node('span', '', label);
    const el = node('a', className, label);
    el.href = safe;
    if (context !== 'reader') { el.target = '_blank'; el.rel = 'noopener noreferrer'; }
    return el;
  }

  function decodeHash(hash) { try { return decodeURIComponent(hash.replace(/^#/, '')); } catch { return ''; } }
  function findRow(container, hash, keys = ['refId', 'geoId']) {
    // Never insert an untrusted identifier into a CSS selector.
    return Array.from(container?.querySelectorAll('tr') || []).find(row => row.id === hash || keys.some(k => row.dataset[k] === hash));
  }

  // --- Dates: {precision, start, end}; start/end are a year (number) or an ISO day.
  const ISO_DAY = /^(\d{4})-(\d{2})-(\d{2})$/;
  function formatDay(iso) {
    if (!ISO_DAY.test(text(iso))) return text(iso);
    const date = new Date(`${iso}T00:00:00Z`);
    if (Number.isNaN(date.getTime())) return text(iso);
    const locale = { pl: 'pl-PL', en: 'en-GB', de: 'de-DE' }[lang()];
    return new Intl.DateTimeFormat(locale, { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' }).format(date);
  }
  function formatDate(date) {
    const { precision, start, end } = date || {};
    if (!text(start)) return t('date_unknown');
    const from = formatDay(start), to = text(end) ? formatDay(end) : '';
    if (precision === 'circa') return t('circa', to && to !== from ? `${from}–${to}` : from);
    if (precision === 'century') {
      const first = Math.floor(parseInt(start, 10) / 100) + 1; // 1300 and 1301 both open the 14th century here.
      return t('century', first, to ? Math.max(first, Math.ceil(parseInt(end, 10) / 100)) : first);
    }
    return to && to !== from ? `${from}–${to}` : from;
  }
  function dateOrder(date) {
    const value = text(date?.start), day = value.match(ISO_DAY);
    if (day) return Number(day[1]) * 10000 + Number(day[2]) * 100 + Number(day[3]);
    return value && Number.isFinite(Number(value)) ? Number(value) * 10000 : Infinity;
  }

  window.CracoscopeRender = Object.freeze({ DOCS, text, localize, t, node, url, reader, link,
    decodeHash, findRow, formatDay, formatDate, dateOrder });
})();
