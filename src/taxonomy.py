"""Medical job taxonomy for Germany (DE) and Switzerland (CH).

Handles German, French, and Italian physician postings:
  1. Hard exclusions (dentistry, veterinary, non-physician clinical staff, students/invalid)
  2. Positive physician guard (ensures only human-medicine physician roles enter scope)
  3. 15 medical specialties (+ general/unspecified) grouped into 3 clinical clusters
  4. Career level (resident, specialist, attending, chief)
  5. Employer type (university_hospital, hospital, outpatient_mvz, rehab, agency)
"""

from __future__ import annotations

import re
import unicodedata

# ---------------------------------------------------------------------------
# Multilingual text folding (DE umlauts + FR/IT diacritics)
# ---------------------------------------------------------------------------

_UMLAUT_MAP = str.maketrans({
    "ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss",
    "Ä": "ae", "Ö": "oe", "Ü": "ue",
})


def fold(text: str | None) -> str:
    """Lowercase, fold German umlauts (ä->ae) and strip FR/IT accents (é->e)."""
    if not text:
        return ""
    s = text.strip().translate(_UMLAUT_MAP).lower()
    # Strip remaining combining marks (é -> e, à -> a, ç -> c, etc.)
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    # Collapse HTML highlight tags sometimes returned by Job-Room (<em>...</em>)
    s = re.sub(r"<[^>]+>", " ", s)
    # Normalize slashes/middle dots used in French/German gender-inclusive titles
    s = re.sub(r"[·•]", ".", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


# ---------------------------------------------------------------------------
# 1. Hard Exclusions (beat every positive rule)
# ---------------------------------------------------------------------------

EX_INVALID = (
    r"initiativbewerbung|talentpool|\bfamulatur\b|praktisches\s+jahr|"
    r"\bpj[\s\-]?stelle|\bpj[\s\-]?tertial|\bwerkstudent|\bpraktikum\b|"
    r"\bpraktikant|\bausbildung\b|\bapprentissage\b|\blehrstelle\b|\bstage\b|"
    r"zivildienst|rekrutierung.*armee|recrutement.*armee|au\s+recrutement|"
    r"centro\s+di\s+reclutamento|cuisinier|koch\b|reinigungskraft|hausmeister"
)

EX_DENTAL = (
    r"zahnarzt|zahnaerzt|zahnmedizin|kieferorthopaed|oralchirurg|"
    r"prophylaxeassistent|dentalhygien|\bzfa\b|\bzmp\b|\bzmv\b|"
    r"medecin[\s\-]*dentiste|\bdentiste\b|odontolog|medico[\s\-]*dentista|"
    r"hygieniste\s+dentaire|assistant[e.]*\s+dentaire"
)

EX_VETERINARY = (
    r"tierarzt|tieraerzt|tiermedizin|\bveterinaer\b|\bveterinaire\b|"
    r"\bveterinario\b|kleintierpraxis|pferdeklinik"
)

EX_NON_PHYSICIAN = (
    # Nursing (DE / FR / IT)
    r"pflegefach|krankenpfleg|altenpfleg|kinderkrankenpfleg|pflegekraft|"
    r"pflegehelfer|pflegedienstleitung|pflegeassistent|intensivpfleg|"
    r"anaesthesiepfleg|op[\s\-]?pfleg|operationspfleg|stationsleitung\s+pfleg|"
    r"\binfirmier|\baide[\s\-]?soignant|\binfermier|fachangestellte[rn]?\s+gesundheit|"
    r"\bfage\b|\bfabe\b|dipl\.?\s*pflege|servizio\s+cure|"
    # Medical assistants / secretaries / technicians (DE / FR / IT)
    r"\bmfa\b|\bmpa\b|\bota\b|\bata\b|\bmtra\b|\bmtla\b|\bmta\b|\bbma\b|"
    r"medizinische[rn]?\s+fachangestellt|medizinische[rn]?\s+praxisassistent|"
    r"praxisassistent|assistant[e.]*\s+medical|assistante\s+medicale|"
    r"secretaire\s+medical|arztsekretaer|chefarztsekretaer|praxismanager|"
    r"abrechnungsfachkraft|technicien.*radiolog|radiologiefachperson|"
    r"operationstechnik|technische[rn]?\s+sterilisations|agent[e]?\s+d.exploitation|"
    # Allied health, pharmacy, EMS, psychology (non-physician), pharma sales
    r"\bhebamme\b|sage[\s\-]?femme|\bostetric|physiotherap|ergotherap|"
    r"logopaed|orthophonist|\bapotheker|\bpharmacien|\bpharmazeut|"
    r"rettungssanitaet|notfallsanitaet|\bambulancier|ernaehrungsberat|"
    r"sozialarbeit|sozialpaedagog|medizinprodukt|pharma[\s\-]?referent|"
    r"clinical\s+research\s+associate|medical\s+science\s+liaison|"
    r"kodierfachkraft|medizincontroller|drg[\s\-]?codier|"
    r"psycholog(?:e|in)(?!.*arzt|.*aerzt|.*medecin)|neuropsycholog|"
    r"psychotherapeut(?:in)?(?!.*arzt|.*aerzt|.*facharzt|.*medecin)"
)

# ---------------------------------------------------------------------------
# 2. Positive Physician Guard
# ---------------------------------------------------------------------------

PHYSICIAN_GUARD = (
    r"arzt|aerztin|aerzte|assistenzarzt|assistenzaerzt|facharzt|fachaerzt|"
    r"oberarzt|oberaerzt|chefarzt|chefaerzt|hausarzt|hausaerzt|notarzt|notaerzt|"
    r"betriebsarzt|betriebsaerzt|spitalarzt|spitalaerzt|stationsarzt|"
    r"funktionsoberarzt|leitende[rn]?\s+arzt|leitende\s+aerztin|"
    r"weiterbildungsassistent|\baiw\b|klinikdirektor|aerztliche[rn]?\s+direktor|"
    r"aerztliche[rn]?\s+leitung|"
    r"\bmedecin|\bchef(?:fe|\.?fe|\/fe)?\s+de\s+clinique|"
    r"\bchirurgien|\bpsychiatre\b|\bpediatre\b|\bradiologue\b|"
    r"\banesthesiste\b|\bcardiologue\b|\bneurologue\b|\bgynecologue\b|"
    r"\bophtalmologue\b|\bdermatologue\b|\burologue\b|\binterniste\b|"
    r"\burgentiste\b|\bgeneraliste\b|"
    r"\bmedico\b|\bprimario\b|\bcapoclinica\b|\bcaposervizio\b|"
    r"\bfellow\b.*(medizin|kardiolog|chirurg|radiolog|paediatr|neurolog|oncolog|klinik)"
)

# ---------------------------------------------------------------------------
# 3. 15 Medical Specialties (ordered most-specific first)
# ---------------------------------------------------------------------------

SPECIALTY_RULES: list[tuple[str, str]] = [
    # Diagnostics & Lab
    ("pathology & lab", (
        r"patholog|neuropatholog|labormedizin|laboratoriumsmedizin|"
        r"mikrobiolog|virolog|transfusion|humangenetik|anatomopatholog|"
        r"medecine\s+de\s+laboratoire|patologia"
    )),
    ("radiology & nuclear", (
        r"radiolog|neuroradiolog|nuklearmedizin|strahlentherap|radioonkolog|"
        r"radio[\s\-]oncolog|medecine\s+nucleaire|senologie.*bildgeb"
    )),

    # Surgical & Interventional
    ("ophthalmology", (
        r"augenheilkund|ophthalmolog|ophtalmolog|augenarzt|augenaerzt|oftalmolog"
    )),
    ("urology & ent", (
        r"\burolog|\bhno\b|hals[\s\-]?nasen[\s\-]?ohren|phoniatrie|\borl\b|"
        r"oto[\s\-]?rhino[\s\-]?laryngolog|otorinolaringoiatr"
    )),
    ("ob / gyn", (
        r"gynaekolog|gynecolog|ginecolog|geburtshilfe|frauenheilkund|"
        r"frauenarzt|frauenaerzt|senolog|reproduktionsmedizin|obstetrique|"
        r"ostetricia"
    )),
    ("orthopedics & trauma", (
        r"orthopaed|orthoped|ortoped|unfallchirurg|traumatolog|"
        r"wirbelsaeulenchirurg|handchirurg|endoprothetik|sportmedizin"
    )),
    ("anesthesia & icu", (
        r"anaesthes|anesthes|anestesia|intensivmedizin|soins\s+intensifs|"
        r"terapia\s+intensiva|notfallmedizin|notarzt|notaerzt|rettungsmedizin|"
        r"urgentist|\burgences\b|zentrale\s+notaufnahme|\bzna\b|schmerzmedizin|"
        r"schmerztherap|palliativmedizin|soins\s+palliatifs"
    )),
    ("general & visceral surgery", (
        r"allgemeinchirurg|viszeralchirurg|gefaesschirurg|herzchirurg|"
        r"thoraxchirurg|neurochirurg|plastische.*chirurg|kinderchirurg|"
        r"chirurgie\s+(generale|viscerale|vasculaire|cardiaque|thoracique|plastique)|"
        r"\bchirurg(?:ie|in|ien)?\b|chirurgia"
    )),

    # Conservative / Non-Surgical
    ("dermatology", (
        r"dermatolog|hautarzt|hautaerzt|venerolog|allergolog"
    )),
    ("pediatrics", (
        r"paediatr|pediatr|kinder[\s\-]?(?:und\s+jugend)?medizin|"
        r"kinderarzt|kinderaerzt|neonatolog|jugendmedizin|adolescents"
    )),
    ("psychiatry", (
        r"psychiatr|psychosomat|psychotherap|pedopsychiatr|psichiatr|"
        r"\bkjp\b|kinder[\s\-]?und\s+jugendpsychiatr|suchtmedizin|"
        r"forensische\s+psychiatr"
    )),
    ("neurology", (
        r"neurolog|neurorehab|stroke\s+unit|epileptolog"
    )),
    ("occupational & rehab", (
        r"arbeitsmedizin|betriebsmedizin|betriebsarzt|betriebsaerzt|"
        r"physikalische\s+und\s+rehabilitative|\bprm\b|reha[\s\-]?medizin|"
        r"rehabilitationsmedizin|sozialmedizin|rechtsmedizin|gutachter|"
        r"medecine\s+du\s+travail|medecine\s+physique|medecine\s+legale|"
        r"medicina\s+del\s+lavoro"
    )),
    ("family medicine", (
        r"allgemeinmedizin|hausarzt|hausaerzt|allgemeinarzt|allgemeinaerzt|"
        r"medecine\s+generale|medecine\s+de\s+famille|medecin\s+generaliste|"
        r"medecin\s+de\s+famille|medico\s+di\s+famiglia|hausaerztliche"
    )),
    ("internal medicine", (
        r"innere\s+medizin|internist|kardiolog|cardiolog|gastroenterolog|"
        r"gastro[\s\-]enterolog|pneumolog|pulmolog|onkolog|oncolog|"
        r"haematolog|hematolog|nephrolog|endokrinolog|diabetolog|"
        r"rheumatolog|rhumatolog|angiolog|infektiolog|geriatr|"
        r"medecine\s+interne|medicina\s+interna|bariatri"
    )),
]

CONSERVATIVE_SPECIALTIES = [
    "internal medicine",
    "family medicine",
    "psychiatry",
    "neurology",
    "pediatrics",
    "dermatology",
    "occupational & rehab",
]

SURGICAL_SPECIALTIES = [
    "anesthesia & icu",
    "general & visceral surgery",
    "orthopedics & trauma",
    "ob / gyn",
    "ophthalmology",
    "urology & ent",
]

DIAGNOSTICS_SPECIALTIES = [
    "radiology & nuclear",
    "pathology & lab",
]

GENERAL_SPECIALTIES = [
    "general / unspecified",
]

PUBLISHED_SPECIALTIES = (
    CONSERVATIVE_SPECIALTIES
    + SURGICAL_SPECIALTIES
    + DIAGNOSTICS_SPECIALTIES
    + GENERAL_SPECIALTIES
)

CLUSTER_MAP: dict[str, str] = {
    **{s: "conservative" for s in CONSERVATIVE_SPECIALTIES},
    **{s: "surgical" for s in SURGICAL_SPECIALTIES},
    **{s: "diagnostics" for s in DIAGNOSTICS_SPECIALTIES},
    **{s: "general" for s in GENERAL_SPECIALTIES},
}

# ---------------------------------------------------------------------------
# 4. Career Level (Resident / Specialist / Attending / Chief)
# ---------------------------------------------------------------------------

LEVEL_CHIEF = (
    r"chefarzt|chefaerzt|klinikdirektor|aerztliche[rn]?\s+direktor|"
    r"medecin[\s\-]chef(?:\.?fe|\/fe)?(?!\s+de\s+clinique)|chef(?:\.?fe|\/fe)?\s+de\s+service|"
    r"medico\s+primario|\bprimario\b"
)

LEVEL_ATTENDING = (
    r"oberarzt|oberaerzt|funktionsoberarzt|leitende[rn]?\s+arzt|"
    r"leitende\s+aerztin|medecin\s+adjoint|medecin\s+cadre|"
    r"chef(?:fe|\.?fe|\/fe)?\s+de\s+clinique|medecin\s+associe|"
    r"capoclinica|caposervizio"
)

LEVEL_RESIDENT = (
    r"assistenzarzt|assistenzaerzt|arzt\s+in\s+weiterbildung|"
    r"aerztin\s+in\s+weiterbildung|weiterbildungsassistent|\baiw\b|"
    r"\bfellow\b|medecin\s+assistant|medecin\s+interne|"
    r"interne\s+en\s+medecine|medico\s+assistente"
)

# ---------------------------------------------------------------------------
# 5. Employer Type
# ---------------------------------------------------------------------------

EMP_AGENCY = (
    r"personalvermittl|aerztevermittl|recruiting|recruit|staffing|"
    r"personalberatung|zeitarbeit|arbeitnehmerueberlassung|headhunt|"
    r"\bhays\b|\brandstad\b|\badecco\b|\bmanpower\b|\bdoctari\b|"
    r"acces\s+personnel|\bmedicalis\b|\bkelly\b|michael\s+page|"
    r"jobup|persomed|medpersonal|hi[\s\-]?med|facharztvermittlung|"
    r"med[\s\-]?jobs|talent|consulting\s+gmbh|hr\s+solutions|p\s*&\s*p|"
    r"korint|aerzte[\s\-]?stellen"
)

EMP_UNIKLINIK = (
    r"universitaetsklinik|uniklinik|universitaetsspital|\bcharite\b|"
    r"\busz\b|inselspital|insel\s+gruppe|unispital\s+basel|\busb\b|"
    r"\bchuv\b|centre\s+hospitalier\s+universitaire|"
    r"\bhug\b|hopitaux\s+universitaires\s+de\s+geneve|"
    r"klinikum\s+der\s+universitaet|lmu\s+klinikum|uksh|uke\s+hamburg|"
    r"medizinische\s+hochschule\s+hannover|\bmhh\b"
)

EMP_REHAB = (
    r"\breha\b|rehaklinik|rehabilitationsklinik|reha[\s\-]?zentrum|"
    r"kurklinik|clinique\s+de\s+readaptation|deutsche\s+rentenversicherung"
)

EMP_OUTPATIENT = (
    r"\bmvz\b|medizinisches\s+versorgungszentrum|arztpraxis|"
    r"gemeinschaftspraxis|facharztpraxis|hausarztpraxis|praxisgemeinschaft|"
    r"aerztezentrum|aerztehaus|permanence|cabinet\s+medical|"
    r"\bmedbase\b|arbeitsmedizinischer\s+dienst|\bbad\b\s+gmbh|"
    r"tuev\s+|dekra\s+|poliklinik|tagesklinik|augenzentrum|hautarztzentrum"
)

EMP_HOSPITAL = (
    r"klinikum|kliniken|klinik|krankenhaus|krankenhaeuser|spital|spitaeler|"
    r"hopital|hopitaux|ospedale|clinique|helios|asklepios|sana\s+|"
    r"ameos|vivantes|schoen\s+klinik|hirslanden|diakonie|caritas|"
    r"johanniter|malteser|drk\s+klinik|bg\s+klinik|kantonsspital|"
    r"ensemble\s+hospitalier|reseau\s+hospitalier"
)

# ---------------------------------------------------------------------------
# Compiled patterns
# ---------------------------------------------------------------------------

_RE_INVALID = re.compile(EX_INVALID)
_RE_DENTAL = re.compile(EX_DENTAL)
_RE_VET = re.compile(EX_VETERINARY)
_RE_NON_PHYS = re.compile(EX_NON_PHYSICIAN)
_RE_PHYS = re.compile(PHYSICIAN_GUARD)
_RE_SPECIALTIES = [(name, re.compile(rx)) for name, rx in SPECIALTY_RULES]

_RE_CHIEF = re.compile(LEVEL_CHIEF)
_RE_ATTENDING = re.compile(LEVEL_ATTENDING)
_RE_RESIDENT = re.compile(LEVEL_RESIDENT)

_RE_AGENCY = re.compile(EMP_AGENCY)
_RE_UNIKLINIK = re.compile(EMP_UNIKLINIK)
_RE_REHAB = re.compile(EMP_REHAB)
_RE_OUTPATIENT = re.compile(EMP_OUTPATIENT)
_RE_HOSPITAL = re.compile(EMP_HOSPITAL)


# ---------------------------------------------------------------------------
# Public classification functions
# ---------------------------------------------------------------------------

def classify_posting(
    title: str,
    occupation: str = "",
    description: str = "",
) -> tuple[str, str]:
    """Return (role_family, exclude_reason_or_empty).

    If exclude_reason is non-empty, the posting is out of scope.
    Otherwise role_family is one of PUBLISHED_SPECIALTIES.
    """
    t = fold(title)
    occ = fold(occupation)
    title_and_occ = f"{t} {occ}".strip()

    # 1. Hard exclusions checked against title + official occupation
    if not t or len(t) <= 3 or _RE_INVALID.search(t):
        return "invalid", "invalid"
    if _RE_DENTAL.search(title_and_occ):
        return "dental", "dental (excluded)"
    if _RE_VET.search(title_and_occ):
        return "veterinary", "veterinary (excluded)"
    if _RE_NON_PHYS.search(t):
        return "non_physician", "non-physician role"

    # 2. Must actually be a physician role (title or official occupation)
    if not _RE_PHYS.search(title_and_occ):
        return "other", "not a physician title"

    # 3. Specialty match: check title first, then occupation, then description snippet
    for name, rx in _RE_SPECIALTIES:
        if rx.search(t):
            return name, ""
    if occ:
        for name, rx in _RE_SPECIALTIES:
            if rx.search(occ):
                return name, ""
    if description:
        d = fold(description[:600])
        for name, rx in _RE_SPECIALTIES:
            if rx.search(d):
                return name, ""

    return "general / unspecified", ""


def classify_career_level(title: str, occupation: str = "") -> str:
    """Return one of: 'chief', 'attending', 'resident', 'specialist'."""
    text = fold(f"{title} {occupation}")
    # In Switzerland, "Chef(fe) de clinique" = Oberarzt (attending), not Chefarzt (chief)
    if re.search(r"chef(?:fe|\.?fe|\/fe)?\s+de\s+clinique", text):
        return "attending"
    if _RE_CHIEF.search(text):
        return "chief"
    if _RE_ATTENDING.search(text):
        return "attending"
    if _RE_RESIDENT.search(text):
        return "resident"
    return "specialist"


def classify_employer_type(company: str | None) -> tuple[str, bool]:
    """Return (employer_type, is_agency)."""
    c = fold(company)
    if not c:
        return "other", False
    if _RE_AGENCY.search(c):
        return "agency", True
    if _RE_UNIKLINIK.search(c):
        return "university_hospital", False
    if _RE_REHAB.search(c):
        return "rehab", False
    if _RE_OUTPATIENT.search(c):
        return "outpatient_mvz", False
    if _RE_HOSPITAL.search(c):
        return "hospital", False
    return "other", False


def detect_language(title: str, description: str = "") -> str:
    """Detect posting language: 'de', 'fr', 'it', or 'en'."""
    blob = f" {fold(title)} {fold(description[:400])} "
    fr_hits = len(re.findall(
        r"\b(medecin|hopital|clinique|pour|avec|votre|notre|nous|vous|equipe|service|poste|sante|suisse)\b",
        blob,
    ))
    it_hits = len(re.findall(
        r"\b(medico|ospedale|clinica|per|con|nostro|squadra|servizio|salute|svizzera|ricerchiamo|cerchiamo)\b",
        blob,
    ))
    de_hits = len(re.findall(
        r"\b(arzt|aerztin|klinik|krankenhaus|spital|und|der|die|das|mit|fuer|wir|suchen|ihre|deine|weiterbildung)\b",
        blob,
    ))
    if fr_hits >= de_hits and fr_hits >= it_hits and fr_hits >= 1:
        return "fr"
    if it_hits > de_hits and it_hits > fr_hits and it_hits >= 1:
        return "it"
    if de_hits >= 1:
        return "de"
    return "en"
