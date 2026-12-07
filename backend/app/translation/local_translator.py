import re

# Ordered longest-first so multi-word phrases match before single words
PHRASE_MAP_SR_RU: list[tuple[str, str]] = sorted(
    [
        # Deal & property types
        ("prodaja stanova", "продажа квартир"),
        ("prodaja stana", "продажа квартиры"),
        ("prodaja kuća", "продажа домов"),
        ("prodaja kuće", "продажа дома"),
        ("izdavanje stanova", "аренда квартир"),
        ("izdavanje stana", "аренда квартиры"),
        ("poslovni prostor", "коммерческое помещение"),
        ("poslovnog prostora", "коммерческого помещения"),
        ("građevinsko zemljište", "земельный участок под застройку"),
        ("gradjevinsko zemljiste", "земельный участок под застройку"),
        ("poljoprivredno zemljište", "сельскохозяйственный участок"),
        ("porodična kuća", "семейный дом"),
        ("porodicna kuca", "семейный дом"),
        ("stambena zgrada", "жилой дом"),
        ("novija gradnja", "современная постройка"),
        ("starija gradnja", "вторичный фонд"),
        # Room counts
        ("garsonjera", "студия"),
        ("jednosoban stan", "однокомнатная квартира"),
        ("jednoiposoban stan", "полуторакомнатная квартира"),
        ("dvosoban stan", "двухкомнатная квартира"),
        ("dvoiposoban stan", "двухсполовинойкомнатная квартира"),
        ("trosoban stan", "трёхкомнатная квартира"),
        ("troiposoban stan", "трёхсполовинойкомнатная квартира"),
        ("četvorosoban stan", "четырёхкомнатная квартира"),
        ("cetvorosoban stan", "четырёхкомнатная квартира"),
        ("petosoban stan", "пятикомнатная квартира"),
        ("jednosoban", "однокомнатный"),
        ("jednoiposoban", "полуторакомнатный"),
        ("dvosoban", "двухкомнатный"),
        ("dvoiposoban", "двухсполовинойкомнатный"),
        ("trosoban", "трёхкомнатный"),
        ("četvorosoban", "четырёхкомнатный"),
        # Heating & utilities
        ("centralno grejanje", "центральное отопление"),
        ("etažno grejanje", "автономное отопление"),
        ("etazno grejanje", "автономное отопление"),
        ("grejanje na gas", "газовое отопление"),
        ("podno grejanje", "тёплый пол"),
        ("toplotna pumpa", "тепловой насос"),
        ("ta peć", "аккумуляционная печь (TA)"),
        ("gradska voda", "городское водоснабжение"),
        ("gradska kanalizacija", "городская канализация"),
        ("trofazna struja", "трёхфазное электричество"),
        ("optički internet", "оптоволоконный интернет"),
        # Floors & building features
        ("visoko prizemlje", "высокий первый этаж"),
        ("nisko prizemlje", "низкий первый этаж"),
        ("prizemlje", "первый этаж"),
        ("suteren", "цокольный этаж"),
        ("potkrovlje", "мансарда"),
        ("poslednji sprat", "последний этаж"),
        ("u izgradnji", "на этапе строительства"),
        ("odmah useljiv", "готов к заселению"),
        ("useljiv odmah", "готов к заселению"),
        ("bez ulaganja", "без вложений"),
        ("kompletno renoviran", "полностью отремонтирован"),
        ("delimično renoviran", "частично отремонтирован"),
        ("za renoviranje", "требует ремонта"),
        ("izvorno stanje", "первоначальное состояние"),
        ("luksuzno opremljen", "с дизайнерским ремонтом и мебелью"),
        ("kompletno namešten", "полностью меблирован"),
        ("kompletno namesten", "полностью меблирован"),
        ("polunamešten", "частично с мебелью"),
        ("polunamesten", "частично с мебелью"),
        ("namešten", "с мебелью"),
        ("namesten", "с мебелью"),
        ("nenamešten", "без мебели"),
        ("nenamesten", "без мебели"),
        ("prazan", "без мебели"),
        # Legal & financial
        ("uknjiženo", "оформлено в собственность (uknjiženo)"),
        ("uknjizeno", "оформлено в собственность (uknjiženo)"),
        ("uknjižen", "оформлен в собственность (uknjižen)"),
        ("uknjizen", "оформлен в собственность (uknjižen)"),
        ("mogućnost kredita", "возможна ипотека"),
        ("moguć kredit", "возможна ипотека"),
        ("agencijska provizija", "комиссия агентства"),
        ("bez provizije", "без комиссии"),
        ("obavezan depozit", "обязательный депозит"),
        ("mesečni zakup", "ежемесячная аренда"),
        ("na duži period", "на длительный срок"),
        ("kućni ljubimci dozvoljeni", "можно с животными"),
        ("nisu dozvoljeni kućni ljubimci", "без животных"),
        # Rooms & spaces
        ("dnevna soba", "гостиная"),
        ("dnevni boravak", "гостиная"),
        ("spavaća soba", "спальня"),
        ("spavaca soba", "спальня"),
        ("spavaće sobe", "спальни"),
        ("kuhinja sa trpezarijom", "кухня со столовой"),
        ("kuhinja", "кухня"),
        ("kupatilo", "ванная комната"),
        ("toalet", "санузел"),
        ("predsoblje", "прихожая"),
        ("hodnik", "коридор"),
        ("ostava", "кладовая"),
        ("podrum", "подвал"),
        ("garažno mesto", "место в гараже"),
        ("parking mesto", "парковочное место"),
        ("slobodan parking", "свободная парковка"),
        ("dvorište", "двор"),
        ("dvoriste", "двор"),
        ("terasa", "терраса"),
        ("lođa", "лоджия"),
        ("lodja", "лоджия"),
        ("balkon", "балкон"),
        ("francuski balkon", "французский балкон"),
        ("klima uređaj", "кондиционер"),
        ("klima", "кондиционер"),
        ("video nadzor", "видеонаблюдение"),
        ("interfon", "домофон"),
        ("lift", "лифт"),
        ("garaža", "гараж"),
        ("garaza", "гараж"),
        ("parking", "парковка"),
        # Locations / prepositions / common adjectives
        ("novogradnja", "новостройка"),
        ("starogradnja", "вторичный фонд"),
        ("prodaja", "продажа"),
        ("izdavanje", "аренда"),
        ("stan", "квартира"),
        ("kuća", "дом"),
        ("kuca", "дом"),
        ("plac", "участок"),
        ("lokal", "коммерческое помещение"),
        ("sprat", "этаж"),
        ("spratu", "этаже"),
        ("soba", "комната"),
        ("sobe", "комнаты"),
        ("grejanje", "отопление"),
        ("centar", "центр"),
        ("blizu", "рядом с"),
        ("u blizini", "рядом"),
        ("pogled na", "вид на"),
        ("mirna ulica", "тихая улица"),
        ("odlična lokacija", "отличное расположение"),
        ("odlicna lokacija", "отличное расположение"),
        ("svetao", "светлый"),
        ("prostran", "просторный"),
        ("opremljen", "оборудован"),
        ("renoviran", "отремонтирован"),
        ("sa", "с"),
        ("bez", "без"),
        ("na", "на"),
        ("u", "в"),
        ("i", "и"),
        # Serbian cities (nominative & locative)
        ("beogradu", "Белграде"),
        ("beograd", "Белград"),
        ("novom sadu", "Нови-Саде"),
        ("novi sad", "Нови-Сад"),
        ("nišu", "Нише"),
        ("nisu", "Нише"),
        ("niš", "Ниш"),
        ("nis", "Ниш"),
        ("subotici", "Суботице"),
        ("subotica", "Суботица"),
        ("kragujevcu", "Крагуеваце"),
        ("kragujevac", "Крагуевац"),
        ("pančevu", "Панчево"),
        ("pancevu", "Панчево"),
        ("pančevo", "Панчево"),
        ("pancevo", "Панчево"),
        ("zrenjaninu", "Зренянине"),
        ("zrenjanin", "Зренянин"),
        ("čačku", "Чачаке"),
        ("čačak", "Чачак"),
        ("kraljevu", "Кралево"),
        ("kraljevo", "Кралево"),
        ("užicu", "Ужице"),
        ("užice", "Ужице"),
        ("novom pazaru", "Нови-Пазаре"),
        ("novi pazar", "Нови-Пазар"),
    ],
    key=lambda pair: len(pair[0]),
    reverse=True,
)

# Precompile whole-word/phrase regexes (case-insensitive)
_COMPILED_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(rf"(?<!\w){re.escape(sr)}(?!\w)", re.IGNORECASE), ru) for sr, ru in PHRASE_MAP_SR_RU
]


def _preserve_leading_case(original: str, replacement: str) -> str:
    if original and original[0].isupper() and replacement:
        return replacement[0].upper() + replacement[1:]
    return replacement


def translate_serbian_text_local(text: str | None) -> str | None:
    if text is None:
        return None
    stripped = text.strip()
    if not stripped:
        return ""

    result = stripped
    for pattern, ru_target in _COMPILED_PATTERNS:
        def replace_match(match: re.Match[str]) -> str:
            return _preserve_leading_case(match.group(0), ru_target)

        result = pattern.sub(
            replace_match, result
        )

    # Normalize area units m2 -> м²
    result = re.sub(r"\bm2\b", "м²", result, flags=re.IGNORECASE)
    return result
