/** "About the data" dialog, fed by data/release_summary.json. Without that file the entry point stays hidden. */
(() => {
  'use strict';
  const R = window.CracoscopeRender;
  const { t, node } = R;
  const count = value => Number.isFinite(value) ? t('number', value) : '–';
  let summary = null;

  function render() {
    const body = document.getElementById('about-data-body');
    const totals = node('p', 'text-sm text-slate-600 leading-relaxed', t('about_intro', count(summary.streets), count(summary.landmarks)));
    const states = node('dl', 'space-y-3');
    for (const key of ['documented', 'name_only', 'unresolved']) {
      const row = node('div', 'rounded-xl border border-slate-200 p-3'), head = node('dt', 'flex items-center justify-between gap-3');
      const chip = node('span', 'knowledge-chip', t('knowledge_' + key));
      chip.dataset.knowledge = key;
      head.append(chip, node('strong', 'text-sm text-slate-900 tabular-nums', count(summary[key])));
      row.append(head, node('dd', 'text-xs text-slate-600 leading-relaxed mt-2', t('about_' + key)));
      states.append(row);
    }
    const limits = node('ul', 'list-disc pl-5 space-y-1.5 text-xs text-slate-600 leading-relaxed');
    for (const key of ['about_limit_names', 'about_limit_dates', 'about_limit_people', 'about_limit_length', 'about_limit_archive']) limits.append(node('li', '', t(key)));
    body.replaceChildren(totals, states, node('h3', 'text-sm font-bold text-slate-800', t('about_limits_title')), limits);

    const sources = Array.isArray(summary.sources) ? summary.sources.filter(Boolean) : [];
    if (sources.length) {
      const ul = node('ul', 'text-xs text-slate-600 divide-y divide-slate-100');
      for (const source of sources) {
        const item = node('li', 'flex items-baseline justify-between gap-3 py-1.5'), name = node('span', 'min-w-0 break-words');
        name.append(R.link(R.localize(source.name), source.url, 'source', 'text-blue-700 hover:underline'));
        item.append(name);
        if (Number.isFinite(source.count)) item.append(node('span', 'text-slate-500 whitespace-nowrap tabular-nums', t('about_records', source.count)));
        ul.append(item);
      }
      body.append(node('h3', 'text-sm font-bold text-slate-800', t('sources_title')), ul);
    }
    if (R.text(summary.generated)) body.append(node('p', 'text-[11px] text-slate-400', t('about_generated', R.formatDay(summary.generated))));
  }

  document.addEventListener('DOMContentLoaded', async () => {
    const button = document.getElementById('about-data-btn'), dialog = document.getElementById('about-data-dialog');
    try {
      const response = await fetch('data/release_summary.json');
      if (!response.ok) return;
      summary = await response.json();
    } catch { return; }
    if (!summary || typeof summary !== 'object') return;
    render();
    button.classList.remove('hidden');
    button.addEventListener('click', () => dialog.showModal());
    document.getElementById('about-data-close').addEventListener('click', () => dialog.close());
    dialog.addEventListener('click', event => { if (event.target === dialog) dialog.close(); });
    window.addEventListener('languagechange', render);
  });
})();
