"""Curated drug-interaction rules.

Each rule: (side_a, side_b, severity, effect, advice)
`side_*` is either a canonical drug name (lowercase) or a CLASS tag (UPPERCASE,
see drug_data.DRUGS). Specific rules are listed before general ones; for any
pair of drugs only the highest-severity matching rule is reported.

IMPORTANT: this is an educational subset of well-documented interactions, not
a complete clinical database. It must never replace advice from a doctor or
pharmacist.
"""

MAJOR, MODERATE, MINOR = "Major", "Moderate", "Minor"
SEVERITY_ORDER = {MAJOR: 3, MODERATE: 2, MINOR: 1}

RULES = [
    # --- bleeding risk ---------------------------------------------------
    ("warfarin", "NSAID", MAJOR,
     "NSAIDs combined with warfarin greatly increase the risk of serious bleeding.",
     "Avoid unless specifically prescribed together; ask your doctor about alternatives."),
    ("warfarin", "fluconazole", MAJOR,
     "Fluconazole can sharply raise warfarin levels (INR), increasing bleeding risk.",
     "Needs close INR monitoring – consult your doctor."),
    ("warfarin", "metronidazole", MAJOR,
     "Metronidazole can markedly increase warfarin's blood-thinning effect.",
     "Needs close INR monitoring – consult your doctor."),
    ("warfarin", "MACROLIDE", MODERATE,
     "Macrolide antibiotics can increase warfarin's effect.",
     "INR monitoring is advised during and after the course."),
    ("warfarin", "FLUOROQUINOLONE", MODERATE,
     "Fluoroquinolone antibiotics can increase warfarin's effect.",
     "INR monitoring is advised during and after the course."),
    ("warfarin", "paracetamol", MINOR,
     "Regular high-dose paracetamol may raise INR in people taking warfarin.",
     "Occasional use is usually fine; mention regular use to your doctor."),
    ("aspirin", "ibuprofen", MODERATE,
     "Ibuprofen can interfere with aspirin's heart-protective effect and both raise stomach-bleeding risk.",
     "Ask your pharmacist about timing or an alternative pain reliever."),
    ("aspirin", "clopidogrel", MODERATE,
     "Together they increase bleeding risk (sometimes prescribed together on purpose).",
     "Only use together if your doctor has prescribed both."),
    ("NSAID", "NSAID", MODERATE,
     "Taking two NSAIDs together adds stomach, kidney and bleeding risk without extra benefit.",
     "Avoid duplicate NSAID therapy unless your doctor advises it."),
    ("NSAID", "ANTICOAGULANT", MODERATE,
     "NSAIDs increase bleeding risk when combined with anticoagulants.",
     "Check with your doctor before combining."),
    ("NSAID", "clopidogrel", MODERATE,
     "NSAIDs increase bleeding risk when combined with clopidogrel.",
     "Check with your doctor before combining."),
    ("NSAID", "SSRI", MODERATE,
     "NSAIDs plus SSRIs increase the risk of gastrointestinal bleeding.",
     "Discuss stomach protection or alternatives with your doctor."),
    # --- kidney / blood pressure ----------------------------------------
    ("NSAID", "ACE_ARB", MODERATE,
     "NSAIDs can weaken blood-pressure medicines and raise the risk of kidney problems.",
     "Limit NSAID use and keep well hydrated; ask your doctor."),
    ("ACE_ARB", "spironolactone", MODERATE,
     "The combination can raise blood potassium to unsafe levels.",
     "Potassium and kidney function should be monitored."),
    ("NSAID", "lithium", MODERATE,
     "NSAIDs can raise lithium levels and cause toxicity.",
     "Lithium levels should be monitored if an NSAID is needed."),
    ("NSAID", "methotrexate", MODERATE,
     "NSAIDs can reduce methotrexate clearance and increase its toxicity.",
     "Only use together under medical supervision."),
    ("methotrexate", "trimethoprim", MAJOR,
     "Can cause severe bone-marrow suppression.",
     "Avoid the combination; consult your doctor."),
    ("methotrexate", "cotrimoxazole", MAJOR,
     "Can cause severe bone-marrow suppression.",
     "Avoid the combination; consult your doctor."),
    # --- CNS --------------------------------------------------------------
    ("tramadol", "SSRI", MAJOR,
     "Risk of serotonin syndrome and seizures.",
     "Avoid unless directed by a doctor; seek urgent care for agitation, fever, tremor or confusion."),
    ("BENZO", "OPIOID", MAJOR,
     "Combined sedation can cause dangerously slowed breathing.",
     "Avoid unless prescribed together with close supervision."),
    ("ciprofloxacin", "tizanidine", MAJOR,
     "Ciprofloxacin greatly increases tizanidine levels (severe low blood pressure and sedation).",
     "This combination is generally contraindicated."),
    # --- heart ------------------------------------------------------------
    ("PDE5", "NITRATE", MAJOR,
     "Can cause a sudden, severe drop in blood pressure.",
     "Never combine; seek medical advice immediately."),
    ("digoxin", "amiodarone", MAJOR,
     "Amiodarone raises digoxin levels, risking digoxin toxicity.",
     "Digoxin dose usually needs reducing – consult your doctor."),
    ("digoxin", "MACROLIDE", MODERATE,
     "Macrolide antibiotics can raise digoxin levels.",
     "Monitor for nausea, vision changes and irregular heartbeat."),
    ("azithromycin", "hydroxychloroquine", MODERATE,
     "Both can prolong the QT interval, increasing the risk of heart-rhythm problems.",
     "Ask your doctor whether an ECG check is needed."),
    # --- statins ----------------------------------------------------------
    ("simvastatin", "clarithromycin", MAJOR,
     "Clarithromycin greatly increases simvastatin levels (risk of muscle breakdown).",
     "Avoid together; simvastatin is usually paused during the antibiotic course."),
    ("atorvastatin", "clarithromycin", MODERATE,
     "Clarithromycin raises atorvastatin levels, increasing risk of muscle problems.",
     "Report unexplained muscle pain or weakness."),
    ("simvastatin", "amlodipine", MODERATE,
     "Amlodipine raises simvastatin levels; the simvastatin dose is usually capped.",
     "Ask your doctor about the right dose."),
    # --- stomach acid -----------------------------------------------------
    ("clopidogrel", "omeprazole", MODERATE,
     "Omeprazole can reduce how well clopidogrel works.",
     "Ask your doctor about an alternative acid reducer such as pantoprazole."),
    ("clopidogrel", "esomeprazole", MODERATE,
     "Esomeprazole can reduce how well clopidogrel works.",
     "Ask your doctor about an alternative acid reducer such as pantoprazole."),
]
