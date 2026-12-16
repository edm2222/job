"""Curated clinical qualifications, subspecialties, and work/benefit signals.

Matched against folded (accent/umlaut-normalized) title + description text
plus structured API flags (e.g. BA v6 part-time, permanent, shifts, homeoffice).
"""

SIGNALS = {
    # --- Work model & contract ---
    "part_time": {
        "cat": "work_model",
        "aliases": [
            r"\bteilzeit\b", r"\btemps\s+partiel\b", r"\btempo\s+parziale\b",
            r"\b[4-9]0\s*[-–]\s*100\s*%", r"\b[4-8]0\s*%",
        ],
    },
    "permanent": {
        "cat": "work_model",
        "aliases": [
            r"\bunbefristet\b", r"\bcdi\b", r"duree\s+indeterminee",
            r"tempo\s+indeterminato",
        ],
    },
    "night_weekend_shifts": {
        "cat": "work_model",
        "aliases": [
            r"bereitschaftsdienst", r"nachtdienst", r"wochenenddienst",
            r"schichtdienst", r"rufbereitschaft", r"\bgarde[s]?\b",
            r"\bpiquet\b", r"turni\s+notturni",
        ],
    },
    "no_night_shifts": {
        "cat": "work_model",
        "aliases": [
            r"keine\s+(nacht|wochenend|schicht|bereitschafts)",
            r"ohne\s+(nacht|wochenend|schicht|bereitschafts)",
            r"geregelte\s+arbeitszeit", r"sans\s+garde",
        ],
    },
    "telemedicine_remote": {
        "cat": "work_model",
        "aliases": [
            r"\bhomeoffice\b", r"home[\s\-]?office", r"telemedizin",
            r"telemedecine", r"telearbeit", r"mobiles\s+arbeiten",
            r"\bremote\b", r"teletravail",
        ],
    },

    # --- Compensation & benefits ---
    "tarifvertrag": {
        "cat": "benefits",
        "aliases": [
            r"tarifvertrag", r"tv[\s\-]?aerzte", r"\bvka\b", r"\btdl\b",
            r"marburger\s+bund", r"\bavr\b", r"tarifliche\s+verguetung",
            r"\bcct\b",
        ],
    },
    "above_tariff": {
        "cat": "benefits",
        "aliases": [
            r"uebertariflich", r"aussertariflich", r"\bat[\s\-]?verguetung",
            r"umsatzbeteiligung", r"gewinnanteil",
        ],
    },
    "training_budget": {
        "cat": "benefits",
        "aliases": [
            r"fortbildungsbudget", r"fortbildungskosten", r"weiterbildungsbudget",
            r"fort[\s\-]?und\s+weiterbildung", r"formation\s+continue",
            r"formation\s+postgraduee",
        ],
    },
    "childcare": {
        "cat": "benefits",
        "aliases": [
            r"\bkita\b", r"kinderbetreuung", r"betriebskindergarten",
            r"\bcreche\b", r"garde\s+d.enfants",
        ],
    },
    "housing_support": {
        "cat": "benefits",
        "aliases": [
            r"personalwohnung", r"wohnmoeglichkeit", r"wohnungssuche",
            r"unterkunft", r"logement",
        ],
    },
    "company_car": {
        "cat": "benefits",
        "aliases": [r"dienstwagen", r"firmenwagen", r"vehicule\s+de\s+fonction"],
    },

    # --- Training & academic ---
    "full_residency_accreditation": {
        "cat": "academic",
        "aliases": [
            r"volle\s+weiterbildungsermaechtigung", r"weiterbildungsermaechtigung",
            r"weiterbildungsbefugnis", r"\bsiwf\b", r"\bisfm\b",
            r"etablissement\s+de\s+formation",
        ],
    },
    "research_teaching": {
        "cat": "academic",
        "aliases": [
            r"forschung\s+und\s+lehre", r"\bhabilitation\b", r"\bpromotion\b",
            r"dr\.\s*med", r"recherche\s+clinique", r"enseignement",
            r"akademisches\s+lehrkrankenhaus",
        ],
    },

    # --- Credentials & language ---
    "approbation_fmh": {
        "cat": "credentials",
        "aliases": [
            r"\bapprobation\b", r"\bfmh\b", r"\bmebeko\b",
            r"facharztanerkennung", r"titre\s+de\s+specialiste",
            r"diplome\s+federal",
        ],
    },
    "german_c1_fsp": {
        "cat": "credentials",
        "aliases": [
            r"\bc1\b.*medizin", r"fachsprachpruefung", r"\bfsp\b",
            r"deutschkenntnisse.*c1", r"sehr\s+gute\s+deutschkenntnisse",
        ],
    },
    "french_language": {
        "cat": "credentials",
        "aliases": [
            r"langue\s+francaise", r"francais.*c1", r"francais.*b2",
            r"maitrise\s+du\s+francais", r"franzoesischkenntnisse",
        ],
    },

    # --- Clinical qualifications & Zusatzbezeichnungen ---
    "emergency_medicine": {
        "cat": "clinical_qual",
        "aliases": [
            r"notfallmedizin", r"zusatzbezeichnung\s+notfall",
            r"\bnotarzt\b", r"medecine\s+d.urgence", r"\burgentiste\b",
            r"\bsgnor\b",
        ],
    },
    "intensive_care": {
        "cat": "clinical_qual",
        "aliases": [
            r"intensivmedizin", r"intensivstation", r"\bicu\b",
            r"soins\s+intensifs", r"terapia\s+intensiva",
        ],
    },
    "palliative_care": {
        "cat": "clinical_qual",
        "aliases": [
            r"palliativmedizin", r"palliativstation", r"soins\s+palliatifs",
            r"cure\s+palliative",
        ],
    },
    "geriatrics": {
        "cat": "clinical_qual",
        "aliases": [r"geriatrie", r"geriatrique", r"altersmedizin"],
    },
    "pain_medicine": {
        "cat": "clinical_qual",
        "aliases": [
            r"schmerztherapie", r"schmerzmedizin", r"traitement\s+de\s+la\s+douleur",
        ],
    },
    "cardiology": {
        "cat": "subspecialty",
        "aliases": [r"kardiolog", r"cardiolog", r"herzkatheter", r"coronarograph"],
    },
    "oncology": {
        "cat": "subspecialty",
        "aliases": [r"onkolog", r"oncolog", r"haematolog", r"hematolog"],
    },
    "gastroenterology": {
        "cat": "subspecialty",
        "aliases": [r"gastroenterolog", r"gastro[\s\-]enterolog"],
    },
    "diabetology": {
        "cat": "subspecialty",
        "aliases": [r"diabetolog", r"endokrinolog"],
    },

    # --- Procedures & Diagnostics ---
    "ultrasound": {
        "cat": "procedures",
        "aliases": [
            r"sonograph", r"ultraschall", r"echograph", r"echokardiograph",
            r"\bdegum\b", r"\bsgum\b",
        ],
    },
    "endoscopy": {
        "cat": "procedures",
        "aliases": [r"endoskop", r"endoscop", r"koloskop", r"gastroskop", r"\bercp\b"],
    },
    "imaging_mri_ct": {
        "cat": "procedures",
        "aliases": [
            r"\bmrt\b", r"\birm\b", r"\bmri\b", r"\bct\b(?!\s*scan)",
            r"computertomograph", r"magnetresonanz",
        ],
    },
    "minimally_invasive_robotics": {
        "cat": "procedures",
        "aliases": [
            r"laparoskop", r"laparoscop", r"minimal[\s\-]?invasiv",
            r"da\s+vinci", r"roboterassistiert", r"robotique",
        ],
    },

    # --- Care setting ---
    "outpatient_mvz": {
        "cat": "setting",
        "aliases": [
            r"\bmvz\b", r"ambulante\s+versorgung", r"\bambulant\b",
            r"ambulatoire", r"permanence", r"arztpraxis",
        ],
    },
    "university_hospital": {
        "cat": "setting",
        "aliases": [
            r"universitaetsklinik", r"uniklinik", r"universitaetsspital",
            r"\bchuv\b", r"\bhug\b", r"\busz\b", r"inselspital", r"\bcharite\b",
        ],
    },
}

CATEGORY = {k: v["cat"] for k, v in SIGNALS.items()}
