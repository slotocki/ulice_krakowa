/** Object panel: presents one curated record.
 * Every value is written through CracoscopeRender; a missing field simply leaves its section out. */
(() => {
  'use strict';
  const R = window.CracoscopeRender;
  const { t, node } = R;
  const KNOWLEDGE = ['documented', 'name_only', 'unresolved'];
  const CATEGORIES = ['person', 'event_date', 'local_place', 'remote_place', 'craft_trade', 'nature', 'quality',
    'military', 'institution', 'building', 'religious', 'fiction_culture', 'transport_technology', 'people_group', 'other'];
  const GROUPS = ['estates', 'parks', 'bridges'];
  const EVENTS = ['object_created', 'name_attested', 'name_assigned', 'name_changed', 'act_adopted',
    'act_published', 'act_effective', 'geometry_changed'];
  const RELATIONS = ['names', 'renames', 'constructs', 'amends', 'corrects', 'repeals', 'mentions'];
  // Kinds that say something a patron card would not already show.
  const NOTED_KINDS = ['family', 'fictional', 'collective', 'indirect'];
  const LINK = 'font-semibold text-blue-700 hover:text-blue-900 underline decoration-blue-200 underline-offset-2';

  const list = value => Array.isArray(value) ? value.filter(Boolean) : [];
  const byId = id => document.getElementById(id);
  function fill(id, children) {
    const el = byId(id);
    el.replaceChildren(...children);
    el.classList.toggle('hidden', !children.length);
  }

  function objectName(props) {
    const name = R.localize(props.name);
    return R.localize(props.full_name, props.is_landmark || !name ? name : `ulica ${name}`);
  }

  function districtLines(props, districtName) {
    const parts = list(props.districts)
      .map(d => ({ id: R.text(d.id), share: Number(d.share) || 0 }))
      .sort((a, b) => (b.id === R.text(props.primary_district)) - (a.id === R.text(props.primary_district)) || b.share - a.share)
      .map(d => districtName(d.id)).filter(Boolean);
    return parts.length ? { main: parts[0], others: parts.slice(1) }
      : { main: R.localize(props.district, t('city_name')), others: [] };
  }

  function namingMetric(props) {
    // A bare legacy `year` has no stated meaning, so it is not presented as a naming date.
    const n = props.naming;
    if (n?.kind === 'period') return t('year_period', n.start, n.end);
    if (n?.kind === 'circa') return t('year_circa', n.year);
    if (n?.kind === 'attested') return n.end && n.end !== n.year ? t('year_attested_range', n.year, n.end) : t('year_attested', n.year);
    if (n?.kind === 'restored') return n.end && n.end !== n.year ? t('year_restored_range', n.year, n.end) : t('year_restored', n.year);
    if (props.chronology && props.year) return t('year_named', props.year);
    if (props.chronology?.earliest_attestation_year) return t('year_attested', props.chronology.earliest_attestation_year);
    return t('naming_date_unknown');
  }

  function sizeMetric(props) {
    if (props.is_landmark) return GROUPS.includes(props.landmark_group) ? t('group_' + props.landmark_group) : '';
    return typeof props.length_meters === 'number' ? t('length_m', Math.round(props.length_meters)) : '';
  }

  function renderHeader(props, districtName) {
    const { main, others } = districtLines(props, districtName);
    byId('drawer-district').textContent = main;
    byId('drawer-districts-also').textContent = others.length ? t('also_in', others.join(', ')) : '';
    byId('drawer-districts-also').classList.toggle('hidden', !others.length);

    const category = CATEGORIES.includes(props.category_key) ? t('cat_' + props.category_key) : R.localize(props.category);
    byId('drawer-category').textContent = category;
    byId('drawer-category').classList.toggle('hidden', !category);
    byId('drawer-name').textContent = objectName(props);

    const meaning = R.text(props.literal_meaning?.[window.krakowI18n.currentLang]);
    byId('drawer-meaning-text').textContent = meaning;
    byId('drawer-meaning-box').classList.toggle('hidden', !meaning);

    byId('drawer-year').textContent = namingMetric(props);
    const size = sizeMetric(props);
    byId('drawer-length').textContent = size;
    byId('drawer-length-item').classList.toggle('hidden', !size);
  }

  function renderKnowledge(props) {
    const out = [];
    if (props.reviewed !== true) {
      out.push(node('p', 'text-xs text-amber-800 bg-amber-50 border border-amber-200 rounded-lg px-3 py-2', t('unreviewed_material')));
    }
    for (const flag of ['name_abolished', 'position_unverified', 'border_fragment', 'short_fragment'].filter(f => list(props.flags).includes(f))) {
      out.push(node('p', 'position-note text-xs text-amber-900 bg-amber-50 border border-amber-200 rounded-lg px-3 py-2 mb-2', t(flag)));
    }
    if (KNOWLEDGE.includes(props.knowledge)) {
      const chip = node('span', 'knowledge-chip', t('knowledge_' + props.knowledge));
      chip.dataset.knowledge = props.knowledge;
      chip.title = t('knowledge_' + props.knowledge + '_desc');
      out.push(chip, node('p', 'text-xs text-slate-500 leading-relaxed mt-1.5', chip.title));
    }
    fill('drawer-knowledge', out);
  }

  function lifeDates(patron) {
    const year = (value, circa) => Number.isInteger(value) ? (circa ? t('circa', t('year_era', value)) : t('year_era', value)) : '';
    const birth = year(patron.birth_year, patron.birth_circa), death = year(patron.death_year, patron.death_circa);
    return birth && death ? `${birth} – ${death}` : birth ? t('born', birth) : death ? t('died', death) : '';
  }

  function portrait(patron) {
    const image = patron.image, src = R.url(image?.url, 'image');
    // No picture without at least one attribution handle to show next to it.
    if (!src || !(R.text(image.license) || R.url(image.file_page_url))) return null;
    const img = node('img', 'w-16 h-20 rounded-xl object-cover shadow-md border-2 border-white flex-shrink-0 bg-slate-200');
    img.alt = R.text(patron.name);
    img.referrerPolicy = 'no-referrer';
    const credit = node('p', 'patron-credit text-[10px] leading-snug text-slate-500 mt-2 break-words');
    credit.append(t('image_credit', R.text(image.author) || t('author_unknown')));
    if (R.text(image.license)) credit.append(' · ', R.link(image.license, image.license_url, 'source', 'underline hover:text-blue-700'));
    if (R.url(image.file_page_url)) credit.append(' · ', R.link(t('image_file'), image.file_page_url, 'source', 'underline hover:text-blue-700'));
    img.addEventListener('error', () => { img.remove(); credit.remove(); });
    img.src = src;
    return { img, credit };
  }

  function patronCard(patron, flags) {
    const card = node('div', 'patron-card p-3 rounded-xl bg-white/80 border border-slate-200/80');
    const row = node('div', 'flex items-start gap-3.5'), body = node('div', 'flex-1 min-w-0');
    const picture = portrait(patron);
    if (picture) row.append(picture.img);
    body.append(node('h4', 'text-sm font-bold text-slate-900 leading-tight break-words', patron.name));
    const dates = lifeDates(patron), role = R.localize(patron.role);
    if (dates) body.append(node('p', 'text-xs font-medium text-slate-500 mt-0.5', dates));
    if (role) body.append(node('p', 'text-xs text-slate-600 mt-1 leading-relaxed', role));
    if (R.url(patron.wiki_url, 'wiki')) {
      const wiki = R.link(t('wiki_bio_link') + ' ↗', patron.wiki_url, 'wiki', 'inline-block text-xs mt-2 ' + LINK);
      wiki.title = t('wiki_bio_note');
      body.append(wiki);
    } else if (flags.includes('no_biography')) {
      body.append(node('p', 'text-xs text-slate-500 mt-1', t('no_biography')));
    }
    row.append(body);
    card.append(row);
    if (picture) card.append(picture.credit);
    return card;
  }

  function renderPatrons(props) {
    const patrons = list(props.patrons).filter(p => R.text(p.name)), flags = list(props.flags), out = [];
    // Anything not explicitly confirmed by a document is presented as inferred.
    for (const [basis, group] of [['document', patrons.filter(p => p.basis === 'document')],
      ['name_only', patrons.filter(p => p.basis !== 'document')]]) {
      if (!group.length) continue;
      const box = node('section', 'patron-group p-3 sm:p-4 rounded-xl bg-slate-50/80 border border-slate-200/80 shadow-sm space-y-2.5');
      box.dataset.basis = basis;
      box.append(node('h3', 'text-[11px] font-bold uppercase tracking-wider text-blue-800',
        t(`patron_${basis}_${group.length > 1 ? 'many' : 'one'}`)));
      if (flags.includes('homonym_risk')) {
        box.append(node('p', 'homonym-note text-xs text-amber-900 bg-amber-50 border border-amber-200 rounded-lg px-2.5 py-1.5', t('homonym_risk')));
      }
      box.append(...group.map(p => patronCard(p, flags)));
      if (group.some(p => R.url(p.wiki_url, 'wiki'))) box.append(node('p', 'text-[11px] text-slate-500 leading-snug', t('wiki_bio_note')));
      out.push(box);
    }
    fill('drawer-patrons', out);
  }

  function renderEtymology(props) {
    const out = [], unresolved = props.knowledge === 'unresolved';
    const story = unresolved ? '' : R.localize(props.etymology);
    out.push(node('p', story ? '' : 'text-slate-500', story || t(unresolved ? 'etymology_unresolved' : 'etymology_missing')));
    if (story && props.etymology_basis === 'name_only' && props.knowledge !== 'name_only') {
      out.push(node('p', 'mt-2 text-xs text-slate-500', t('etymology_from_name')));
    }
    if (NOTED_KINDS.includes(props.patronage_kind)) {
      out.push(node('p', 'mt-2 text-xs text-slate-500', t('patronage_' + props.patronage_kind)));
    }
    fill('drawer-etymology', out);
  }

  /** Acts first, then remaining sources; the position is the reference number used by the timeline. */
  function references(props) {
    const sources = list(props.sources), documents = list(props.resolution?.documents);
    const acts = documents.map(doc => ({ doc, source: sources.find(s => s.source_id === doc.source_id) }));
    const actIds = new Set(documents.map(doc => doc.source_id));
    return [...acts, ...sources.filter(s => !actIds.has(s.source_id)).map(source => ({ source }))];
  }

  function renderTimeline(props, refs) {
    const events = list(props.chronology?.events).filter(e => EVENTS.includes(e.event_type))
      .map(event => ({ event, order: R.dateOrder(event.date) })).sort((a, b) => a.order === b.order ? 0 : a.order - b.order);
    if (!events.length) return fill('drawer-timeline', []);
    const ol = node('ol', 'timeline');
    for (const { event } of events) {
      const item = node('li', 'timeline-item text-xs'), head = node('p', 'text-slate-500');
      const when = node('strong', 'text-slate-900', R.formatDate(event.date));
      if (R.text(event.date?.original_label)) when.title = t('source_wording', event.date.original_label);
      head.append(when, ' · ', t('event_' + event.event_type));
      const n = refs.findIndex(ref => (ref.doc || ref.source).source_id === event.source_id) + 1;
      if (event.source_id && n) {
        const mark = node('span', 'text-slate-400', ` [${n}]`);
        mark.title = R.localize(refs[n - 1].source?.name) || R.text(refs[n - 1].doc?.number);
        head.append(mark);
      }
      item.append(head);
      if (R.text(event.subject_label)) item.append(node('p', 'text-sm text-slate-800 font-medium break-words', event.subject_label));
      ol.append(item);
    }
    fill('drawer-timeline', [heading('timeline_title'), ol]);
  }

  const heading = key => node('h3', 'text-xs font-bold uppercase tracking-wider text-slate-400 mb-2', t(key));
  // Locators look like "s. 43 (hasło: Floriańska)"; only the two conventional words need translating.
  const locator = value => R.text(value).replace(/^s\.\s*(?=\S)/, () => t('page_label') + ' ')
    .replace(/\(hasło:/, () => `(${t('entry_label')}:`);

  function renderSources(refs) {
    if (!refs.length) return fill('drawer-sources', []);
    const ol = node('ol', 'space-y-2');
    refs.forEach(({ doc, source }, index) => {
      const item = node('li', 'source-item flex gap-2 p-2.5 rounded-lg bg-white/80 border border-slate-200 text-xs');
      const body = node('div', 'min-w-0 flex-1'), links = node('p', 'mt-1 flex flex-wrap gap-x-3 gap-y-1');
      const number = R.text(doc?.number).replace(/^uchwała\s+(nr\s+)?/i, '');
      const title = number ? t('act_title', number, doc.date ? R.formatDay(doc.date) : '') : R.localize(source?.name) || R.text(doc?.source_id);
      body.append(node('p', 'font-semibold text-slate-800 leading-snug break-words', title));
      const details = [RELATIONS.includes(doc?.relation) ? t('relation_' + doc.relation) : '', locator(source?.locator)].filter(Boolean).join(' · ');
      if (details) body.append(node('p', 'text-slate-500 mt-0.5 break-words', details));
      const page = doc?.url || source?.url;
      if (R.url(page)) links.append(R.link(t(doc ? 'open_act' : 'open_source') + ' ↗', page, 'source', LINK));
      if (R.url(doc?.pdf_url)) links.append(R.link('PDF ↗', doc.pdf_url, 'source', LINK));
      if (links.childElementCount) body.append(links);
      item.append(node('span', 'text-slate-400 font-semibold tabular-nums', `${index + 1}.`), body);
      ol.append(item);
    });
    fill('drawer-sources', [heading('sources_title'), ol]);
  }

  /** The same id may exist both as a street line and as a landmark point. */
  function renderAlternatives(alternatives) {
    if (!alternatives.length) return fill('drawer-alternatives', []);
    fill('drawer-alternatives', [node('p', 'text-slate-500', t('other_representation')),
      ...alternatives.map(({ props, collection, select }) => {
        const button = node('button', 'block mt-1 text-left ' + LINK, `${t('collection_' + collection)}: ${objectName(props)}`);
        button.type = 'button';
        button.dataset.collection = collection;
        button.addEventListener('click', select);
        return button;
      })]);
  }

  function render(props, { districtName = () => '', alternatives = [] } = {}) {
    byId('drawer-empty-state').classList.add('hidden');
    byId('drawer-content').classList.remove('hidden');
    const refs = references(props);
    renderHeader(props, districtName);
    renderKnowledge(props);
    renderPatrons(props);
    renderEtymology(props);
    renderTimeline(props, refs);
    renderSources(refs);
    renderAlternatives(alternatives);
  }

  window.CracoscopeDrawer = Object.freeze({ render, objectName });
})();
