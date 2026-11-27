"""Reference data: known medicines, brand aliases, drug classes.

This is a compact, hand-maintained list intended for a demo / academic project.
Extend it freely – every canonical name must be a single lowercase word.
"""

# canonical generic name -> set of classes it belongs to
DRUGS = {
    # Pain / fever / NSAIDs
    "paracetamol": set(), "ibuprofen": {"NSAID"}, "diclofenac": {"NSAID"},
    "naproxen": {"NSAID"}, "aspirin": {"NSAID", "ANTIPLATELET"},
    "ketorolac": {"NSAID"}, "aceclofenac": {"NSAID"}, "etoricoxib": {"NSAID"},
    "celecoxib": {"NSAID"}, "piroxicam": {"NSAID"}, "nimesulide": {"NSAID"},
    "tramadol": {"OPIOID"}, "codeine": {"OPIOID"}, "morphine": {"OPIOID"},
    # Antibiotics / antimicrobials
    "amoxicillin": set(), "clavulanic": set(), "azithromycin": {"MACROLIDE"},
    "clarithromycin": {"MACROLIDE"}, "erythromycin": {"MACROLIDE"},
    "ciprofloxacin": {"FLUOROQUINOLONE"}, "levofloxacin": {"FLUOROQUINOLONE"},
    "ofloxacin": {"FLUOROQUINOLONE"}, "moxifloxacin": {"FLUOROQUINOLONE"},
    "doxycycline": set(), "cefixime": set(), "cefuroxime": set(),
    "cephalexin": set(), "metronidazole": set(), "trimethoprim": set(),
    "cotrimoxazole": set(), "fluconazole": set(), "clotrimazole": {"TOPICAL"},
    "mupirocin": {"TOPICAL"}, "neomycin": {"TOPICAL"}, "ivermectin": set(),
    "albendazole": set(), "hydroxychloroquine": set(),
    # Allergy / respiratory
    "cetirizine": set(), "levocetirizine": set(), "fexofenadine": set(),
    "loratadine": set(), "chlorpheniramine": set(), "montelukast": set(),
    "salbutamol": set(), "prednisolone": set(), "dexamethasone": set(),
    # GI
    "omeprazole": {"PPI"}, "esomeprazole": {"PPI"}, "pantoprazole": {"PPI"},
    "rabeprazole": {"PPI"}, "lansoprazole": {"PPI"}, "ranitidine": set(),
    "famotidine": set(), "domperidone": set(), "ondansetron": set(),
    "loperamide": set(),
    # Cardiovascular
    "amlodipine": set(), "atenolol": set(), "metoprolol": set(),
    "telmisartan": {"ACE_ARB"}, "losartan": {"ACE_ARB"}, "valsartan": {"ACE_ARB"},
    "olmesartan": {"ACE_ARB"}, "enalapril": {"ACE_ARB"}, "ramipril": {"ACE_ARB"},
    "lisinopril": {"ACE_ARB"}, "perindopril": {"ACE_ARB"}, "captopril": {"ACE_ARB"},
    "spironolactone": set(), "furosemide": set(), "hydrochlorothiazide": set(),
    "atorvastatin": {"STATIN"}, "rosuvastatin": {"STATIN"},
    "simvastatin": {"STATIN"}, "pravastatin": {"STATIN"},
    "clopidogrel": {"ANTIPLATELET"}, "ticagrelor": {"ANTIPLATELET"},
    "warfarin": {"WARFARIN"}, "apixaban": {"ANTICOAGULANT"},
    "rivaroxaban": {"ANTICOAGULANT"}, "dabigatran": {"ANTICOAGULANT"},
    "digoxin": set(), "amiodarone": set(), "isosorbide": {"NITRATE"},
    "nitroglycerin": {"NITRATE"}, "sildenafil": {"PDE5"}, "tadalafil": {"PDE5"},
    # Diabetes / endocrine
    "metformin": set(), "glimepiride": set(), "gliclazide": set(),
    "sitagliptin": set(), "vildagliptin": set(), "insulin": set(),
    "levothyroxine": set(), "thyroxine": set(),
    # CNS / psychiatry
    "sertraline": {"SSRI"}, "fluoxetine": {"SSRI"}, "escitalopram": {"SSRI"},
    "citalopram": {"SSRI"}, "paroxetine": {"SSRI"}, "alprazolam": {"BENZO"},
    "clonazepam": {"BENZO"}, "diazepam": {"BENZO"}, "lorazepam": {"BENZO"},
    "lithium": set(), "gabapentin": set(), "pregabalin": set(),
    "tizanidine": set(), "methotrexate": set(),
    # Supplements
    "folic": set(),
}

# Indian / international brand names -> list of canonical generics
BRAND_ALIASES = {
    # US / RxNorm names for drugs we list under their Indian/INN names
    "acetaminophen": ["paracetamol"], "albuterol": ["salbutamol"],
    "clavulanate": ["clavulanic"], "sulfamethoxazole": ["cotrimoxazole"],
    "dolo": ["paracetamol"], "crocin": ["paracetamol"], "calpol": ["paracetamol"],
    "tylenol": ["paracetamol"], "panadol": ["paracetamol"],
    "combiflam": ["ibuprofen", "paracetamol"], "brufen": ["ibuprofen"],
    "advil": ["ibuprofen"], "voveran": ["diclofenac"], "ecosprin": ["aspirin"],
    "disprin": ["aspirin"], "augmentin": ["amoxicillin", "clavulanic"],
    "mox": ["amoxicillin"], "azithral": ["azithromycin"], "azee": ["azithromycin"],
    "zithromax": ["azithromycin"], "cifran": ["ciprofloxacin"],
    "zyrtec": ["cetirizine"], "okacet": ["cetirizine"], "xyzal": ["levocetirizine"],
    "allegra": ["fexofenadine"], "montair": ["montelukast"],
    "omez": ["omeprazole"], "pantop": ["pantoprazole"], "pantocid": ["pantoprazole"],
    "nexium": ["esomeprazole"], "rablet": ["rabeprazole"], "domstal": ["domperidone"],
    "zofer": ["ondansetron"], "glycomet": ["metformin"], "glucophage": ["metformin"],
    "amaryl": ["glimepiride"], "januvia": ["sitagliptin"], "eltroxin": ["levothyroxine"],
    "thyronorm": ["levothyroxine"], "telma": ["telmisartan"], "losar": ["losartan"],
    "amlong": ["amlodipine"], "norvasc": ["amlodipine"], "atorva": ["atorvastatin"],
    "lipitor": ["atorvastatin"], "rosuvas": ["rosuvastatin"], "plavix": ["clopidogrel"],
    "clopilet": ["clopidogrel"], "coumadin": ["warfarin"], "lasix": ["furosemide"],
    "aldactone": ["spironolactone"], "viagra": ["sildenafil"], "xanax": ["alprazolam"],
    "valium": ["diazepam"], "zoloft": ["sertraline"], "prozac": ["fluoxetine"],
    "neosporin": ["neomycin"], "candid": ["clotrimazole"], "bactroban": ["mupirocin"],
    "wysolone": ["prednisolone"], "ultracet": ["tramadol", "paracetamol"],
}

# Words that appear in prescriptions but are never drug names
STOPWORDS = {
    "tablet", "tablets", "capsule", "capsules", "syrup", "cream", "ointment",
    "drops", "injection", "daily", "after", "before", "food", "meals", "night",
    "morning", "evening", "days", "weeks", "twice", "thrice", "once", "with",
    "water", "advice", "history", "chief", "illness", "diagnosis", "present",
    "complaint", "follow", "note", "patient", "doctor", "hospital", "clinic",
    "date", "name", "age", "male", "female", "weight", "height", "pulse",
    "signature", "registration", "address", "phone", "mobile", "review",
}

DOSE_FORMS = {"tab", "cap", "syp", "inj", "oint", "gel", "drop"}


# Words that appear inside RxNorm product names but are not drug names
FORM_WORDS = {
    "oral", "tablet", "capsule", "injection", "solution", "topical", "extended",
    "release", "hour", "pack", "cream", "gel", "ointment", "suspension", "syrup",
    "chewable", "delayed", "film", "coated", "injectable", "powder", "spray",
    "patch", "kit", "drops", "ophthalmic", "nasal", "inhalation", "rectal",
}
