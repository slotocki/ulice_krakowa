/**
 * Moduł wielojęzyczności (i18n) dla portalu Ulice Krakowa (PL / EN / DE)
 */

const roman = (n) => [[10, 'X'], [9, 'IX'], [5, 'V'], [4, 'IV'], [1, 'I']]
  .reduce(([rest, out], [value, sign]) => [rest % value, out + sign.repeat(Math.floor(rest / value))], [n, ''])[1];
const ordinal = (n) => n + (n % 100 > 10 && n % 100 < 14 ? 'th' : ['th', 'st', 'nd', 'rd'][n % 10] || 'th');

const UI_TRANSLATIONS = {
  pl: {
    number: (n) => n.toLocaleString('pl-PL'),
    city_name: "Kraków",
    close: "Zamknij",
    clear_search: "Wyczyść wyszukiwanie",
    category_title: "Temat nazwy",
    also_in: (names) => `także: ${names}`,
    length_m: (n) => `${n.toLocaleString('pl-PL')} m`,
    year_named: (year) => `Nazwa z ${year} r.`,
    year_restored: (year) => `Nazwa przywrócona w ${year} r.`,
    year_restored_range: (a, b) => `Nazwa przywrócona w latach ${a}–${b}`,
    year_period: (a, b) => `Nazwa z lat ${a}–${b}`,
    year_circa: (year) => `Nazwa z ok. ${year} r.`,
    year_attested_range: (a, b) => `Nazwa poświadczona w latach ${a}–${b}`,
    year_attested: (year) => `Nazwa poświadczona w ${year} r.`,
    naming_date_unknown: "Data nadania nieustalona",
    circa: (value) => `ok. ${value}`,
    year_era: (year) => year < 0 ? `${-year} p.n.e.` : String(year),
    century: (from, to) => `${from === to ? roman(from) : `${roman(from)}–${roman(to)}`} w.`,
    born: (value) => `ur. ${value}`,
    died: (value) => `zm. ${value}`,

    knowledge_documented: "Potwierdzone w źródle",
    knowledge_documented_desc: "Pochodzenie nazwy opisujemy na podstawie dokumentu lub opracowania wymienionego w źródłach.",
    knowledge_name_only: "Odczytane z samej nazwy",
    knowledge_name_only_desc: "Wyjaśnienie wynika z samego brzmienia nazwy. Nie znaleźliśmy źródła, które podawałoby powód nadania nazwy.",
    knowledge_unresolved: "Pochodzenie nieustalone",
    knowledge_unresolved_desc: "W sprawdzonych źródłach nie ma wystarczającej podstawy do wyjaśnienia tej nazwy.",
    etymology_unresolved: "Nie wiemy jeszcze, skąd wzięła się ta nazwa. Wolimy zostawić to miejsce puste, niż zgadywać.",
    etymology_missing: "Nie mamy jeszcze opisu pochodzenia tej nazwy.",
    etymology_from_name: "To wyjaśnienie odczytano z samej nazwy.",

    patron_document_one: "Patron nazwy",
    patron_document_many: "Patroni nazwy",
    patron_name_only_one: "Prawdopodobny patron (z brzmienia nazwy)",
    patron_name_only_many: "Prawdopodobni patroni (z brzmienia nazwy)",
    position_unverified: "Nie znaleźliśmy tej nazwy w żadnym sprawdzonym źródle: rejestrach, uchwałach, mapach ani opracowaniach. Możliwe, że obiekt o takiej nazwie nie istnieje. Punkt na mapie jest niepewny.",
    border_fragment: "Mapa pokazuje tylko krótki odcinek przy granicy miasta. Może to być ulica sąsiedniej gminy.",
    name_abolished: "Rada Miasta Krakowa zniosła tę nazwę. Źródło mapy nadal ją podaje.",
    short_fragment: "Mapa pokazuje tylko bardzo krótki odcinek tej drogi, dlatego długość nie oddaje jej rzeczywistego przebiegu.",
    homonym_risk: "To samo nazwisko nosiło więcej znanych osób, więc nazwa może upamiętniać kogoś innego.",
    no_biography: "Nie znaleźliśmy biogramu tej osoby.",
    wiki_bio_note: "Biogram przybliża osobę; nie jest dowodem nadania nazwy.",
    image_credit: (author) => `Ilustracja: ${author}`,
    author_unknown: "autor nieznany",
    image_file: "plik w Wikimedia Commons",

    timeline_title: "Dzieje nazwy",
    source_wording: (label) => `Zapis w źródle: ${label}`,
    sources_title: "Źródła",
    open_source: "Otwórz źródło",
    open_act: "Otwórz w BIP",
    act_title: (number, date) => `Uchwała nr ${number}${date ? ` z dnia ${date} r.` : ''}`,
    relation_names: "nadaje nazwę", relation_renames: "zmienia nazwę",
    relation_constructs: "dotyczy budowy obiektu", relation_amends: "zmienia wcześniejszy akt", relation_corrects: "poprawia zapis nazwy",
    relation_repeals: "znosi nazwę lub uchyla akt", relation_mentions: "wspomina nazwę",
    collection_streets: "Ulica", collection_landmarks: "Miejsce",

    cat_person: "Osoba", cat_event_date: "Wydarzenie lub data", cat_local_place: "Miejsce w Krakowie",
    cat_remote_place: "Miejscowość lub region", cat_craft_trade: "Rzemiosło i handel", cat_nature: "Przyroda",
    cat_quality: "Cecha lub wygląd", cat_military: "Wojsko", cat_institution: "Instytucja",
    cat_building: "Budowla", cat_religious: "Religia i Kościół", cat_fiction_culture: "Literatura i kultura",
    cat_transport_technology: "Transport i technika", cat_people_group: "Grupa ludzi", cat_other: "Inne",

    search_hint_former: (name) => `d. ${name}`,
    search_hint_patron: (name) => `patron: ${name}`,
    search_hint_literal: (meaning) => `znaczenie: ${meaning}`,
    search_hint_etymology: "wzmianka w opisie pochodzenia",

    about_button: "O danych",
    about_title: "O danych",
    about_intro: (streets, landmarks) => `Mapa obejmuje ${streets} ulic, alei i placów oraz ${landmarks} osiedli, parków i mostów. Przy każdej nazwie mówimy, na czym opiera się jej wyjaśnienie.`,
    about_documented: "Pochodzenie potwierdza cytowane źródło: uchwała, jej uzasadnienie albo opracowanie naukowe.",
    about_name_only: "Znaczenie lub patrona odczytaliśmy z samej nazwy. To rozsądne przypuszczenie: nie znaleźliśmy źródła, które podawałoby powód nadania nazwy.",
    about_unresolved: "Sprawdzone źródła nie wyjaśniają nazwy, więc nie podajemy domysłów.",
    about_limits_title: "Ograniczenia",
    about_limit_names: "Dosłowne znaczenie nazwy nie zawsze jest powodem jej nadania.",
    about_limit_dates: "Rok pierwszego poświadczenia to najstarszy znany nam zapis, a nie data powstania nazwy ani ulicy.",
    about_limit_people: "Biogramy i ilustracje przybliżają osobę; nie dowodzą, że to ją upamiętnia nazwa.",
    about_limit_length: "Długość to suma wszystkich odcinków na mapie. Przy ulicach dwujezdniowych liczą się obie jezdnie, więc bywa większa niż długość samej ulicy.",
    about_limit_archive: "Wykazy w Cyfrowym Archiwum to materiał archiwalny, który nie przeszedł takiej weryfikacji jak opisy na mapie.",
    about_records: (n) => `opisy: ${n.toLocaleString('pl-PL')}`,
    about_generated: (date) => `Stan danych: ${date}`,

    all_landmark_groups: "Wszystkie miejsca", landmark_group_filter: "Grupa miejsc",
    event_object_created: "Powstanie obiektu", event_name_attested: "Poświadczenie nazwy",
    event_name_assigned: "Nadanie nazwy", event_name_changed: "Zmiana nazwy",
    event_act_adopted: "Przyjęcie aktu", event_act_published: "Ogłoszenie aktu",
    event_act_effective: "Wejście aktu w życie", event_geometry_changed: "Opis lub zmiana przebiegu",
    patronage_family: "Upamiętnienie rodziny", patronage_fictional: "Postać fikcyjna",
    patronage_collective: "Upamiętnienie zbiorowe", patronage_indirect: "Nazwa odnosi się do patrona tylko pośrednio, np. przez kościół lub inny obiekt.",
    date_unknown: "Data nieustalona",
    unreviewed_material: "Materiał odziedziczony — niezweryfikowany",
    quote_unresolved: "Treść debaty nieustalona: cytat oczekuje na weryfikację w oryginale.",
    document_unresolved: "Dokument źródłowy nieustalony. Odnośnik oczekuje na weryfikację.",
    group_estates: "Osiedle",
    group_parks: "Park / Teren zielony",
    group_bridges: "Most / Kładka",
    archive_error: "Nie udało się wczytać archiwum",
    archive_list: "Wykaz ulic",
    all_districts: "Wszystkie dzielnice",
    archive_no_results: "Nie znaleziono pozycji w tym dokumencie",
    archive_name: "Nazwa w materiale archiwalnym",
    archive_former: "Dawna nazwa / opis",
    archive_context: "Dzielnica i kontekst",
    archive_note_unsourced: "Notatka redakcyjna bez podanego źródła.",
    map_link: "Mapa",
    historical_object: "Obiekt historyczny",
    page_label: "s.", entry_label: "hasło",
    other_representation: "Inna reprezentacja obiektu o tym ID:",
    archive_choose: "Wybierz materiał archiwalny:",
    archive_context_view: "Kontekst historyczny",
    archive_search: "Szukaj nazwy lub dzielnicy…",
    archive_loading: "Ładowanie dokumentu…",
    archive_footer: "Cracoscope • Materiały archiwalne oczekują na weryfikację źródeł",
    locate_me: "Moja lokalizacja",
    location_unavailable: "Lokalizacja wymaga HTTPS lub localhost i obsługi w przeglądarce.",
    location_loading: "Baza ulic jeszcze się ładuje. Spróbuj za chwilę.",
    location_wait: "Ustalanie lokalizacji…",
    location_outside: "Nie znaleziono ulicy w pobliżu w krakowskiej bazie.",
    location_inaccurate: "Odczyt lokalizacji jest zbyt niedokładny. Spróbuj ponownie na zewnątrz.",
    location_denied: "Brak zgody na lokalizację. Możesz ją zmienić w ustawieniach przeglądarki.",
    location_timeout: "Upłynął czas ustalania lokalizacji. Upewnij się, że masz włączony GPS w telefonie i spróbuj ponownie.",
    location_failed: "Nie udało się ustalić lokalizacji. Upewnij się, że masz włączoną lokalizację w telefonie.",
    location_found: (name, accuracy) => `Najbliższa ulica: ${name}. Dokładność lokalizacji: około ${accuracy} m.`,

    districts: "Dzielnice",
    streets_network: "Siatka ulic",
    streets_network_title: "Włącz / wyłącz widok pełnej siatki linii ulic",
    landmarks: "Miejsca i Osiedla",
    landmarks_title: "Włącz / wyłącz widok osiedli, parków i mostów Krakowa",
    city_growth: "Rozwój 1910–Dziś",
    growth_title: "Rozwój terytorialny Krakowa",
    close_growth: "Wyłącz rozwój terytorialny",
    collapse_growth: "Zwiń",
    expand_growth: "Rozwiń",
    collapse_growth_title: "Zwiń / rozwiń panel (pozostaw zaznaczony obszar na mapie)",
    prev_stage: "Poprzedni etap rozwoju",
    next_stage: "Następny etap rozwoju",

    search_placeholder: "Wyszukaj nazwę ulicy lub osiedla...",
    streets_count: (n) => `Ulice w bazie: ${n.toLocaleString('pl-PL')}`,
    database_count: (streets, landmarks) => `Obiekty w bazie: ${(streets + landmarks).toLocaleString('pl-PL')} (ulice: ${streets.toLocaleString('pl-PL')}; osiedla i miejsca: ${landmarks.toLocaleString('pl-PL')})`,
    change_language: "Zmień język",
    drawer_title: "Szczegóły Obiektu",
    empty_title: "Wybierz obiekt",
    empty_desc: "Wpisz nazwę w wyszukiwarce lub kliknij jedną z zaznaczonych linii bądź punktów na mapie.",
    wiki_bio_link: "Biogram w Wikipedii",
    etymology_title: "Pochodzenie nazwy i etymologia",
    literal_meaning_label: "Dosłowne znaczenie:",
    no_results: "Nie znaleziono ulicy ani osiedla o podanej nazwie",
    city_border: "Granice Krakowa",
    fit_krakow: "Całe miasto",
    footer_sources: "Źródła danych:",
    chip_wandy: "os. Wandy",
    chip_florianska: "ul. Floriańska",
    chip_szewska: "ul. Szewska",
    chip_kwiatowa: "ul. Kwiatowa",
    chip_szymborskiej: "Park Szymborskiej",
    chip_lema: "ul. Lema",
    chip_slowackiego: "al. Słowackiego",
    chip_dietla: "ul. Dietla",
    digital_archive_nav: "Cyfrowe Archiwum",
  },
  en: {
    number: (n) => n.toLocaleString('en-GB'),
    city_name: "Kraków",
    close: "Close",
    clear_search: "Clear search",
    category_title: "Subject of the name",
    also_in: (names) => `also: ${names}`,
    length_m: (n) => `${n.toLocaleString('en-GB')} m`,
    year_named: (year) => `Named in ${year}`,
    year_restored: (year) => `Name restored in ${year}`,
    year_restored_range: (a, b) => `Name restored between ${a} and ${b}`,
    year_period: (a, b) => `Named between ${a} and ${b}`,
    year_circa: (year) => `Named c. ${year}`,
    year_attested_range: (a, b) => `Name attested between ${a} and ${b}`,
    year_attested: (year) => `Name attested in ${year}`,
    naming_date_unknown: "Naming date unknown",
    circa: (value) => `c. ${value}`,
    year_era: (year) => year < 0 ? `${-year} BC` : String(year),
    century: (from, to) => from === to ? `${ordinal(from)} century` : `${ordinal(from)}–${ordinal(to)} centuries`,
    born: (value) => `b. ${value}`,
    died: (value) => `d. ${value}`,

    knowledge_documented: "Confirmed in a source",
    knowledge_documented_desc: "The origin of the name is described from a document or study listed under the sources.",
    knowledge_name_only: "Read from the name alone",
    knowledge_name_only_desc: "The explanation follows from the wording of the name alone. We found no source that states why the name was given.",
    knowledge_unresolved: "Origin not established",
    knowledge_unresolved_desc: "The sources we checked do not give enough evidence to explain this name.",
    etymology_unresolved: "We do not yet know where this name comes from. We would rather leave this open than guess.",
    etymology_missing: "We do not have a description of this name's origin yet.",
    etymology_from_name: "This explanation was read from the name itself.",

    patron_document_one: "Named after",
    patron_document_many: "Named after",
    patron_name_only_one: "Probably named after (inferred from the name)",
    patron_name_only_many: "Probably named after (inferred from the name)",
    position_unverified: "We did not find this name in any source we checked: registers, resolutions, maps or studies. An object with this name may not exist. The point on the map is uncertain.",
    border_fragment: "The map shows only a short section at the city limits. It may be a street of a neighbouring municipality.",
    name_abolished: "Kraków City Council abolished this name. The map source still lists it.",
    short_fragment: "The map shows only a very short piece of this road, so the length does not reflect its actual course.",
    homonym_risk: "Several notable people shared this surname, so the name may commemorate someone else.",
    no_biography: "We found no biography of this person.",
    wiki_bio_note: "The biography introduces the person; it is not proof of the naming.",
    image_credit: (author) => `Image: ${author}`,
    author_unknown: "unknown author",
    image_file: "file on Wikimedia Commons",

    timeline_title: "History of the name",
    source_wording: (label) => `Wording in the source: ${label}`,
    sources_title: "Sources",
    open_source: "Open source",
    open_act: "Open in the public bulletin (BIP)",
    act_title: (number, date) => `Resolution No. ${number}${date ? ` of ${date}` : ''}`,
    relation_names: "assigns the name", relation_renames: "changes the name",
    relation_constructs: "concerns construction", relation_amends: "amends an earlier act", relation_corrects: "corrects the spelling of the name",
    relation_repeals: "abolishes the name or repeals an act", relation_mentions: "mentions the name",
    collection_streets: "Street", collection_landmarks: "Place",

    cat_person: "Person", cat_event_date: "Event or date", cat_local_place: "Place in Kraków",
    cat_remote_place: "Town or region", cat_craft_trade: "Crafts and trade", cat_nature: "Nature",
    cat_quality: "Feature or appearance", cat_military: "Military", cat_institution: "Institution",
    cat_building: "Building", cat_religious: "Religion and Church", cat_fiction_culture: "Literature and culture",
    cat_transport_technology: "Transport and technology", cat_people_group: "Group of people", cat_other: "Other",

    search_hint_former: (name) => `formerly ${name}`,
    search_hint_patron: (name) => `named after: ${name}`,
    search_hint_literal: (meaning) => `meaning: ${meaning}`,
    search_hint_etymology: "mentioned in the origin description",

    about_button: "About the data",
    about_title: "About the data",
    about_intro: (streets, landmarks) => `The map covers ${streets} streets, avenues and squares, and ${landmarks} housing estates, parks and bridges. For every name we say what its explanation is based on.`,
    about_documented: "The origin is confirmed by a cited source: a council resolution, its rationale or a scholarly study.",
    about_name_only: "We read the meaning or the person from the name itself. It is a reasonable inference: we found no source that states why the name was given.",
    about_unresolved: "The sources we checked do not explain the name, so we offer no guesses.",
    about_limits_title: "Limitations",
    about_limit_names: "The literal meaning of a name is not always the reason it was given.",
    about_limit_dates: "The year of first attestation is the oldest record known to us, not the date the name or the street came into being.",
    about_limit_people: "Biographies and images introduce a person; they do not prove that the name commemorates them.",
    about_limit_length: "Length is the sum of all segments on the map. Both carriageways of a dual carriageway count, so it can exceed the length of the street itself.",
    about_limit_archive: "The lists in the Digital Archive are archival material and have not been verified the way the map descriptions have.",
    about_records: (n) => `${n.toLocaleString('en-GB')} ${n === 1 ? 'entry' : 'entries'}`,
    about_generated: (date) => `Data as of ${date}`,

    all_landmark_groups: "All landmarks", landmark_group_filter: "Landmark group",
    event_object_created: "Object created", event_name_attested: "Name attested",
    event_name_assigned: "Name assigned", event_name_changed: "Name changed",
    event_act_adopted: "Act adopted", event_act_published: "Act published",
    event_act_effective: "Act effective", event_geometry_changed: "Route described or changed",
    patronage_family: "Family dedication", patronage_fictional: "Fictional character",
    patronage_collective: "Collective dedication", patronage_indirect: "The name refers to its patron only indirectly, e.g. through a church or another object.",
    date_unknown: "Date unknown",
    unreviewed_material: "Inherited material — unreviewed",
    quote_unresolved: "Debate content unresolved: the quotation awaits verification against the original.",
    document_unresolved: "Source document unresolved. The link awaits verification.",
    group_estates: "Housing estate",
    group_parks: "Park / Green space",
    group_bridges: "Bridge / Footbridge",
    archive_error: "Could not load the archive",
    archive_list: "Street list",
    all_districts: "All districts",
    archive_no_results: "No matching entries in this document",
    archive_name: "Name in archive material",
    archive_former: "Former name / description",
    archive_context: "District and context",
    archive_note_unsourced: "Editorial note without a stated source.",
    map_link: "Map",
    historical_object: "Historical object",
    page_label: "p.", entry_label: "entry",
    other_representation: "Other representation with this ID:",
    archive_choose: "Select archive material:",
    archive_context_view: "Historical context",
    archive_search: "Search for a name or district…",
    archive_loading: "Loading document…",
    archive_footer: "Cracoscope • Archive material awaits source verification",
    locate_me: "My location",
    location_unavailable: "Location requires HTTPS or localhost and browser support.",
    location_loading: "Street data is still loading. Please try again shortly.",
    location_wait: "Finding your location…",
    location_outside: "No nearby street was found in the Kraków dataset.",
    location_inaccurate: "Location accuracy is too low. Try again outdoors.",
    location_denied: "Location permission was denied. You can change it in browser settings.",
    location_timeout: "Location request timed out. Make sure GPS / location is turned on in your device settings and try again.",
    location_failed: "Unable to find your location. Make sure location is turned on in your device settings.",
    location_found: (name, accuracy) => `Nearest street: ${name}. Location accuracy: approximately ${accuracy} m.`,

    districts: "Districts",
    streets_network: "Street network",
    streets_network_title: "Toggle full street network lines",
    landmarks: "Estates & Landmarks",
    landmarks_title: "Toggle housing estates, parks and bridges of Kraków",
    city_growth: "Growth 1910–Today",
    growth_title: "Territorial growth of Kraków",
    close_growth: "Turn off territorial growth",
    collapse_growth: "Collapse",
    expand_growth: "Expand",
    collapse_growth_title: "Collapse / expand panel (keeps map highlight visible)",
    prev_stage: "Previous growth stage",
    next_stage: "Next growth stage",

    search_placeholder: "Search for a street or housing estate...",
    streets_count: (n) => `Streets in database: ${n.toLocaleString('en-GB')}`,
    database_count: (streets, landmarks) => `Objects in database: ${(streets + landmarks).toLocaleString('en-GB')} (streets: ${streets.toLocaleString('en-GB')}; estates and landmarks: ${landmarks.toLocaleString('en-GB')})`,
    change_language: "Change language",
    drawer_title: "Object Details",
    empty_title: "Select an object",
    empty_desc: "Type a name above or click any highlighted line or point on the map.",
    wiki_bio_link: "Biography on Wikipedia",
    etymology_title: "Name Origin & Etymology",
    literal_meaning_label: "Literal meaning:",
    no_results: "No street or landmark found matching your search",
    city_border: "Kraków Border",
    fit_krakow: "Full City",
    footer_sources: "Data sources:",
    chip_wandy: "Wanda Estate",
    chip_florianska: "Floriańska St.",
    chip_szewska: "Szewska St.",
    chip_kwiatowa: "Kwiatowa St.",
    chip_szymborskiej: "Szymborska Park",
    chip_lema: "Lem St.",
    chip_slowackiego: "Słowacki Ave.",
    chip_dietla: "Dietl St.",
    digital_archive_nav: "Digital Archive",
  },
  de: {
    number: (n) => n.toLocaleString('de-DE'),
    city_name: "Krakau",
    close: "Schließen",
    clear_search: "Suche leeren",
    category_title: "Thema des Namens",
    also_in: (names) => `auch: ${names}`,
    length_m: (n) => `${n.toLocaleString('de-DE')} m`,
    year_named: (year) => `Name von ${year}`,
    year_restored: (year) => `Name ${year} wiederhergestellt`,
    year_restored_range: (a, b) => `Name in den Jahren ${a}–${b} wiederhergestellt`,
    year_period: (a, b) => `Name aus den Jahren ${a}–${b}`,
    year_circa: (year) => `Name von ca. ${year}`,
    year_attested_range: (a, b) => `Name ${a}–${b} belegt`,
    year_attested: (year) => `Name ${year} belegt`,
    naming_date_unknown: "Datum der Namensgebung unbekannt",
    circa: (value) => `um ${value}`,
    year_era: (year) => year < 0 ? `${-year} v. Chr.` : String(year),
    century: (from, to) => `${from === to ? `${from}.` : `${from}.–${to}.`} Jahrhundert`,
    born: (value) => `geb. ${value}`,
    died: (value) => `gest. ${value}`,

    knowledge_documented: "Durch Quelle bestätigt",
    knowledge_documented_desc: "Die Herkunft des Namens stützt sich auf ein Dokument oder eine Studie, die unter den Quellen genannt ist.",
    knowledge_name_only: "Nur aus dem Namen erschlossen",
    knowledge_name_only_desc: "Die Erklärung ergibt sich allein aus dem Wortlaut des Namens. Eine Quelle, die den Grund der Benennung nennt, haben wir nicht gefunden.",
    knowledge_unresolved: "Herkunft ungeklärt",
    knowledge_unresolved_desc: "Die geprüften Quellen reichen nicht aus, um diesen Namen zu erklären.",
    etymology_unresolved: "Wir wissen noch nicht, woher dieser Name stammt. Wir lassen das lieber offen, als zu raten.",
    etymology_missing: "Zur Herkunft dieses Namens liegt noch keine Beschreibung vor.",
    etymology_from_name: "Diese Erklärung wurde aus dem Namen selbst erschlossen.",

    patron_document_one: "Benannt nach",
    patron_document_many: "Benannt nach",
    patron_name_only_one: "Vermutlich benannt nach (aus dem Namen erschlossen)",
    patron_name_only_many: "Vermutlich benannt nach (aus dem Namen erschlossen)",
    position_unverified: "Wir haben diesen Namen in keiner der geprüften Quellen gefunden: weder in Registern und Beschlüssen noch auf Karten oder in Fachliteratur. Möglicherweise gibt es kein Objekt dieses Namens. Der Punkt auf der Karte ist unsicher.",
    border_fragment: "Die Karte zeigt nur einen kurzen Abschnitt an der Stadtgrenze. Es kann eine Straße der Nachbargemeinde sein.",
    name_abolished: "Der Stadtrat von Krakau hat diesen Namen aufgehoben. Die Kartenquelle führt ihn noch.",
    short_fragment: "Die Karte zeigt nur ein sehr kurzes Stück dieses Weges; die Länge gibt daher nicht seinen tatsächlichen Verlauf wieder.",
    homonym_risk: "Mehrere bekannte Personen trugen diesen Nachnamen; der Name könnte an jemand anderen erinnern.",
    no_biography: "Wir haben keine Biografie dieser Person gefunden.",
    wiki_bio_note: "Die Biografie stellt die Person vor; sie belegt nicht die Namensgebung.",
    image_credit: (author) => `Abbildung: ${author}`,
    author_unknown: "Urheber unbekannt",
    image_file: "Datei auf Wikimedia Commons",

    timeline_title: "Geschichte des Namens",
    source_wording: (label) => `Wortlaut der Quelle: ${label}`,
    sources_title: "Quellen",
    open_source: "Quelle öffnen",
    open_act: "Im Amtsblatt (BIP) öffnen",
    act_title: (number, date) => `Beschluss Nr. ${number}${date ? ` vom ${date}` : ''}`,
    relation_names: "verleiht den Namen", relation_renames: "ändert den Namen",
    relation_constructs: "betrifft den Bau", relation_amends: "ändert einen früheren Beschluss", relation_corrects: "berichtigt die Schreibweise des Namens",
    relation_repeals: "hebt den Namen oder einen Beschluss auf", relation_mentions: "erwähnt den Namen",
    collection_streets: "Straße", collection_landmarks: "Ort",

    cat_person: "Person", cat_event_date: "Ereignis oder Datum", cat_local_place: "Ort in Krakau",
    cat_remote_place: "Ort oder Region", cat_craft_trade: "Handwerk und Handel", cat_nature: "Natur",
    cat_quality: "Merkmal oder Aussehen", cat_military: "Militär", cat_institution: "Institution",
    cat_building: "Bauwerk", cat_religious: "Religion und Kirche", cat_fiction_culture: "Literatur und Kultur",
    cat_transport_technology: "Verkehr und Technik", cat_people_group: "Personengruppe", cat_other: "Sonstiges",

    search_hint_former: (name) => `früher ${name}`,
    search_hint_patron: (name) => `benannt nach: ${name}`,
    search_hint_literal: (meaning) => `Bedeutung: ${meaning}`,
    search_hint_etymology: "in der Herkunftsbeschreibung erwähnt",

    about_button: "Über die Daten",
    about_title: "Über die Daten",
    about_intro: (streets, landmarks) => `Die Karte umfasst ${streets} Straßen, Alleen und Plätze sowie ${landmarks} Siedlungen, Parks und Brücken. Bei jedem Namen geben wir an, worauf seine Erklärung beruht.`,
    about_documented: "Die Herkunft ist durch eine zitierte Quelle belegt: einen Ratsbeschluss, dessen Begründung oder eine wissenschaftliche Studie.",
    about_name_only: "Bedeutung oder Person haben wir aus dem Namen selbst erschlossen. Das ist eine plausible Annahme; eine Quelle, die den Grund der Benennung nennt, haben wir nicht gefunden.",
    about_unresolved: "Die geprüften Quellen erklären den Namen nicht, daher stellen wir keine Vermutungen an.",
    about_limits_title: "Einschränkungen",
    about_limit_names: "Die wörtliche Bedeutung eines Namens ist nicht immer der Grund für seine Vergabe.",
    about_limit_dates: "Das Jahr der ersten Erwähnung ist der älteste uns bekannte Beleg, nicht das Entstehungsdatum des Namens oder der Straße.",
    about_limit_people: "Biografien und Abbildungen stellen eine Person vor; sie beweisen nicht, dass der Name an sie erinnert.",
    about_limit_length: "Die Länge ist die Summe aller Abschnitte auf der Karte. Bei getrennten Fahrbahnen zählen beide, daher kann sie größer sein als die Länge der Straße selbst.",
    about_limit_archive: "Die Verzeichnisse im Digitalen Archiv sind Archivmaterial und wurden nicht so geprüft wie die Beschreibungen auf der Karte.",
    about_records: (n) => `${n.toLocaleString('de-DE')} ${n === 1 ? 'Eintrag' : 'Einträge'}`,
    about_generated: (date) => `Datenstand: ${date}`,

    all_landmark_groups: "Alle Orte", landmark_group_filter: "Ortsgruppe",
    event_object_created: "Entstehung des Objekts", event_name_attested: "Namensbeleg",
    event_name_assigned: "Namensgebung", event_name_changed: "Namensänderung",
    event_act_adopted: "Beschlussfassung", event_act_published: "Veröffentlichung des Rechtsakts",
    event_act_effective: "Inkrafttreten des Rechtsakts", event_geometry_changed: "Verlauf beschrieben oder geändert",
    patronage_family: "Widmung an eine Familie", patronage_fictional: "Fiktive Figur",
    patronage_collective: "Kollektive Widmung", patronage_indirect: "Der Name verweist nur indirekt auf den Patron, z. B. über eine Kirche oder ein anderes Objekt.",
    date_unknown: "Datum unbekannt",
    unreviewed_material: "Übernommenes Material — ungeprüft",
    quote_unresolved: "Debatteninhalt ungeklärt: Das Zitat muss am Original überprüft werden.",
    document_unresolved: "Quelldokument ungeklärt. Der Link muss überprüft werden.",
    group_estates: "Wohnsiedlung",
    group_parks: "Park / Grünfläche",
    group_bridges: "Brücke / Steg",
    archive_error: "Archiv konnte nicht geladen werden",
    archive_list: "Straßenverzeichnis",
    all_districts: "Alle Bezirke",
    archive_no_results: "Keine passenden Einträge in diesem Dokument",
    archive_name: "Name im Archivmaterial",
    archive_former: "Früherer Name / Beschreibung",
    archive_context: "Bezirk und Kontext",
    archive_note_unsourced: "Redaktionelle Notiz ohne Quellenangabe.",
    map_link: "Karte",
    historical_object: "Historisches Objekt",
    page_label: "S.", entry_label: "Stichwort",
    other_representation: "Andere Darstellung mit dieser ID:",
    archive_choose: "Archivmaterial auswählen:",
    archive_context_view: "Historischer Kontext",
    archive_search: "Name oder Bezirk suchen…",
    archive_loading: "Dokument wird geladen…",
    archive_footer: "Cracoscope • Archivmaterial wartet auf Quellenprüfung",
    locate_me: "Mein Standort",
    location_unavailable: "Der Standort benötigt HTTPS oder localhost und Browserunterstützung.",
    location_loading: "Die Straßendaten werden noch geladen. Bitte gleich erneut versuchen.",
    location_wait: "Standort wird ermittelt…",
    location_outside: "Keine Straße in der Nähe in der Krakauer Datenbank gefunden.",
    location_inaccurate: "Der Standort ist zu ungenau. Bitte im Freien erneut versuchen.",
    location_denied: "Standortzugriff abgelehnt. Sie können dies in den Browsereinstellungen ändern.",
    location_timeout: "Zeitüberschreitung bei der Standortbestimmung. Bitte stellen Sie sicher, dass GPS / Standort aktiviert ist.",
    location_failed: "Standort konnte nicht ermittelt werden. Bitte überprüfen Sie Ihre Geräteeinstellungen.",
    location_found: (name, accuracy) => `Nächste Straße: ${name}. Standortgenauigkeit: etwa ${accuracy} m.`,

    districts: "Stadtbezirke",
    streets_network: "Straßennetz",
    streets_network_title: "Gesamtes Straßennetz ein-/ausblenden",
    landmarks: "Siedlungen & Orte",
    landmarks_title: "Siedlungen, Parks und Brücken Krakaus ein-/ausblenden",
    city_growth: "Entwicklung 1910–Heute",
    growth_title: "Gebietsentwicklung Krakaus",
    close_growth: "Gebietsentwicklung deaktivieren",
    collapse_growth: "Einklappen",
    expand_growth: "Ausklappen",
    collapse_growth_title: "Panel ein-/ausklappen (Hervorhebung auf Karte bleibt erhalten)",
    prev_stage: "Vorherige Phase",
    next_stage: "Nächste Phase",

    search_placeholder: "Straßen- oder Siedlungsnamen suchen...",
    streets_count: (n) => `Straßen in der Datenbank: ${n.toLocaleString('de-DE')}`,
    database_count: (streets, landmarks) => `Objekte in der Datenbank: ${(streets + landmarks).toLocaleString('de-DE')} (Straßen: ${streets.toLocaleString('de-DE')}; Siedlungen und Orte: ${landmarks.toLocaleString('de-DE')})`,
    change_language: "Sprache ändern",
    drawer_title: "Objektdetails",
    empty_title: "Objekt auswählen",
    empty_desc: "Geben Sie einen Namen ein oder klicken Sie auf eine Linie oder einen Punkt auf der Karte.",
    wiki_bio_link: "Biografie auf Wikipedia",
    etymology_title: "Namensherkunft & Etymologie",
    literal_meaning_label: "Wörtliche Bedeutung:",
    no_results: "Keine passende Straße oder Siedlung gefunden",
    city_border: "Stadtgrenze Krakau",
    fit_krakow: "Ganze Stadt",
    footer_sources: "Datenquellen:",
    chip_wandy: "Wanda-Siedlung",
    chip_florianska: "Floriańska-Straße",
    chip_szewska: "Szewska-Straße",
    chip_kwiatowa: "Kwiatowa-Straße",
    chip_szymborskiej: "Szymborska-Park",
    chip_lema: "Lem-Straße",
    chip_slowackiego: "Słowacki-Allee",
    chip_dietla: "Dietl-Straße",
    digital_archive_nav: "Digitales Archiv",
  }
};

class I18nManager {
  constructor() {
    this.currentLang = localStorage.getItem('krakow_lang') || 'pl';
    if (!['pl', 'en', 'de'].includes(this.currentLang)) {
      this.currentLang = 'pl';
    }
  }

  setLanguage(lang) {
    if (!['pl', 'en', 'de'].includes(lang)) return;
    this.currentLang = lang;
    localStorage.setItem('krakow_lang', lang);
    this.updateDOM();
    window.dispatchEvent(new CustomEvent('languagechange', { detail: { lang } }));
  }

  setupLanguagePickers() {
    document.querySelectorAll('.language-picker').forEach(picker => {
      const toggle = picker.querySelector('.language-picker-toggle');
      const menu = picker.querySelector('.language-picker-menu');
      if (!toggle || !menu) return;

      toggle.addEventListener('click', event => {
        event.stopPropagation();
        const shouldOpen = menu.classList.contains('hidden');
        this.closeLanguagePickers();
        menu.classList.toggle('hidden', !shouldOpen);
        toggle.setAttribute('aria-expanded', String(shouldOpen));
      });

      picker.querySelectorAll('[data-language-option]').forEach(option => {
        option.addEventListener('click', () => {
          this.setLanguage(option.getAttribute('data-language-option'));
          this.closeLanguagePickers();
        });
      });
    });

    document.addEventListener('click', () => this.closeLanguagePickers());
    document.addEventListener('keydown', event => {
      if (event.key === 'Escape') this.closeLanguagePickers();
    });
  }

  closeLanguagePickers() {
    document.querySelectorAll('.language-picker-menu').forEach(menu => menu.classList.add('hidden'));
    document.querySelectorAll('.language-picker-toggle').forEach(toggle => toggle.setAttribute('aria-expanded', 'false'));
  }

  t(key, ...args) {
    const dict = UI_TRANSLATIONS[this.currentLang] || UI_TRANSLATIONS.pl;
    const val = dict[key] || UI_TRANSLATIONS.pl[key] || key;
    if (typeof val === 'function') {
      return val(...args);
    }
    return val;
  }

  /**
   * Zwraca tekst dla danego pola z obsługą obiektów wielojęzycznych { pl, en, de }
   * oraz automatycznym fallbackiem do 'pl'.
   */
  localize(field, fallback = '') {
    if (!field) return fallback;
    if (typeof field === 'string') return field;
    if (typeof field === 'object') {
      const candidate = field[this.currentLang] || field.pl || field.en || fallback;
      return typeof candidate === 'string' || typeof candidate === 'number' ? String(candidate) : fallback;
    }
    return String(field);
  }

  updateDOM() {
    // 1. Aktualizacja elementów z atrybutem data-i18n
    document.querySelectorAll('[data-i18n]').forEach(el => {
      const key = el.getAttribute('data-i18n');
      const text = this.t(key);
      if (text) el.textContent = text;
    });

    document.querySelectorAll('[data-i18n-title]').forEach(el => {
      el.title = this.t(el.getAttribute('data-i18n-title'));
    });
    document.querySelectorAll('[data-i18n-aria-label]').forEach(el => {
      el.setAttribute('aria-label', this.t(el.getAttribute('data-i18n-aria-label')));
    });

    // 2. Aktualizacja atrybutów placeholder
    document.querySelectorAll('[data-i18n-placeholder]').forEach(el => {
      const key = el.getAttribute('data-i18n-placeholder');
      const text = this.t(key);
      if (text) el.setAttribute('placeholder', text);
    });

    // 3. Aktualizacja kompaktowego przełącznika języka
    const languageMeta = {
      pl: { flagClass: 'flag-pl', label: 'Polski' },
      en: { flagClass: 'flag-gb', label: 'English' },
      de: { flagClass: 'flag-de', label: 'Deutsch' }
    };
    const activeLanguage = languageMeta[this.currentLang];
    document.querySelectorAll('.current-language-flag').forEach(el => {
      el.classList.remove('flag-pl', 'flag-gb', 'flag-de');
      el.classList.add(activeLanguage.flagClass);
    });
    document.querySelectorAll('.language-picker-toggle').forEach(toggle => {
      toggle.setAttribute('aria-label', `${this.t('change_language')}: ${activeLanguage.label}`);
    });
    document.querySelectorAll('[data-language-option]').forEach(option => {
      option.setAttribute('aria-current', option.getAttribute('data-language-option') === this.currentLang ? 'true' : 'false');
      option.classList.toggle('bg-blue-50', option.getAttribute('data-language-option') === this.currentLang);
      option.classList.toggle('text-blue-700', option.getAttribute('data-language-option') === this.currentLang);
    });

    // 4. Zaktualizowanie atrybutu lang na znaczniku <html>
    document.documentElement.setAttribute('lang', this.currentLang);
  }
}

// Globalna instancja i18n
window.krakowI18n = new I18nManager();

document.addEventListener('DOMContentLoaded', () => {
  window.krakowI18n.setupLanguagePickers();
  window.krakowI18n.updateDOM();
});
