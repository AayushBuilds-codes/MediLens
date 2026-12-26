"""Separated general medical education knowledge base (English & Hindi).

Strictly educational and informational — never diagnoses diseases, prescribes
medication, or recommends treatment changes.
"""

from __future__ import annotations

from typing import Any


MEDICAL_GLOSSARY: dict[str, dict[str, Any]] = {
    "hemoglobin": {
        "term": "Hemoglobin (Hb)",
        "category": "CBC",
        "en": (
            "Hemoglobin is a protein in red blood cells that carries oxygen from the lungs "
            "to tissues throughout the body. Reference ranges printed on lab reports can vary "
            "by age, sex, laboratory method, and altitude."
        ),
        "hi": (
            "हीमोग्लोबिन लाल रक्त कोशिकाओं में पाया जाने वाला एक प्रोटीन है जो फेफड़ों से "
            "शरीर के सभी अंगों तक ऑक्सीजन पहुँचाता है। इसकी सामान्य सीमा उम्र, लिंग और लैब के अनुसार अलग हो सकती है।"
        ),
        "source": "General Clinical Laboratory Reference (Informational)",
    },
    "wbc": {
        "term": "White Blood Cell (WBC) Count",
        "category": "CBC",
        "en": (
            "WBC count measures the immune cells in blood that help the body respond to "
            "infections and inflammation. Individual values should always be interpreted by a clinician."
        ),
        "hi": (
            "WBC (श्वेत रक्त कोशिका) गिनती शरीर की रोग प्रतिरोधक कोशिकाओं को मापती है। "
            "किसी भी रिपोर्ट की सही व्याख्या हमेशा डॉक्टर से कराएँ।"
        ),
        "source": "General Clinical Laboratory Reference (Informational)",
    },
    "platelet": {
        "term": "Platelet Count",
        "category": "CBC",
        "en": (
            "Platelets are small blood cell fragments involved in normal blood clotting. "
            "Reference ranges differ slightly between laboratories."
        ),
        "hi": (
            "प्लेटलेट्स रक्त के थक्के बनने में मदद करने वाली कोशिकाएँ हैं। "
            "लैब के अनुसार संदर्भ सीमा थोड़ी अलग हो सकती है।"
        ),
        "source": "General Clinical Laboratory Reference (Informational)",
    },
    "glucose": {
        "term": "Blood Glucose / Fasting Glucose",
        "category": "Blood Glucose",
        "en": (
            "Blood glucose reflects the amount of sugar in the blood at the time of collection. "
            "Fasting status and meal timing strongly influence how a result is interpreted."
        ),
        "hi": (
            "ब्लड ग्लूकोज़ सैंपल लेते समय रक्त में शर्करा की मात्रा को दर्शाता है। "
            "उपवास (फास्टिंग) या भोजन के समय का इस पर बड़ा प्रभाव पड़ता है।"
        ),
        "source": "General Clinical Laboratory Reference (Informational)",
    },
    "hba1c": {
        "term": "HbA1c (Glycated Hemoglobin)",
        "category": "Blood Glucose",
        "en": (
            "HbA1c reflects an average estimate of blood glucose levels over roughly the previous 2 to 3 months."
        ),
        "hi": (
            "HbA1c पिछले लगभग 2 से 3 महीनों के औसत ब्लड ग्लूकोज़ स्तर का अनुमान देता है।"
        ),
        "source": "General Clinical Laboratory Reference (Informational)",
    },
    "cholesterol": {
        "term": "Cholesterol (Total / LDL / HDL)",
        "category": "Lipid Profile",
        "en": (
            "Lipid profile tests measure fats circulating in the blood, including total cholesterol, "
            "LDL, HDL, and triglycerides. Clinicians evaluate these together with overall health context."
        ),
        "hi": (
            "लिपिड प्रोफाइल रक्त में मौजूद वसा (कोलेस्ट्रॉल, LDL, HDL और ट्राइग्लिसराइड्स) को मापता है।"
        ),
        "source": "General Clinical Laboratory Reference (Informational)",
    },
    "tsh": {
        "term": "TSH (Thyroid-Stimulating Hormone)",
        "category": "Thyroid Profile",
        "en": (
            "TSH is a hormone produced by the pituitary gland that signals the thyroid gland. "
            "Reference ranges vary across laboratories and life stages."
        ),
        "hi": (
            "TSH पिट्यूटरी ग्रंथि द्वारा बनाया गया हार्मोन है जो थायरॉयड ग्रंथि को नियंत्रित करता है।"
        ),
        "source": "General Clinical Laboratory Reference (Informational)",
    },
    "creatinine": {
        "term": "Creatinine",
        "category": "Kidney Function Test",
        "en": (
            "Creatinine is a waste product from normal muscle metabolism filtered by the kidneys. "
            "It is commonly reviewed alongside age, sex, and eGFR."
        ),
        "hi": (
            "क्रिएटिनिन मांसपेशियों के सामान्य कार्य से बनने वाला अपशिष्ट है जिसे गुर्दे (किडनी) फ़िल्टर करते हैं।"
        ),
        "source": "General Clinical Laboratory Reference (Informational)",
    },
}


def lookup_medical_knowledge(query: str, language: str = "en") -> list[dict[str, str]]:
    """Return matching educational glossary entries clearly separated from report facts."""
    q = query.lower()
    lang = "hi" if language == "hi" else "en"
    hits: list[dict[str, str]] = []
    for key, entry in MEDICAL_GLOSSARY.items():
        if key in q or entry["term"].lower() in q:
            hits.append(
                {
                    "term": entry["term"],
                    "category": entry["category"],
                    "explanation": entry[lang],
                    "source": entry["source"],
                }
            )
    return hits
