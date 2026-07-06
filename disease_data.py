import os
import pandas as pd

DISEASES = [
    {
        "name": "Influenza",
        "description": "A contagious respiratory illness caused by influenza viruses affecting the nose, throat, and lungs.",
        "severity": "Moderate",
        "prevention": "Annual flu vaccine|Frequent hand washing|Avoid touching face|Rest and hydration|Avoid close contact with sick people",
        "symptoms": [
            "fever", "high fever", "chills", "cough", "sore throat",
            "runny nose", "stuffy nose", "body pain", "headache",
            "fatigue", "vomiting", "diarrhea", "sweating",
            "loss of appetite", "eye pain", "chest discomfort",
        ],
    },
    {
        "name": "Malaria",
        "description": "A serious mosquito-borne disease caused by Plasmodium parasites affecting red blood cells.",
        "severity": "High",
        "prevention": "Use mosquito nets|Antimalarial medication|Avoid stagnant water|Use insect repellent|Wear long sleeves at night",
        "symptoms": [
            "fever", "high fever", "chills", "sweating", "headache",
            "nausea", "vomiting", "body pain", "fatigue", "diarrhea",
            "abdominal pain", "jaundice", "rapid breathing",
            "loss of appetite", "anemia", "muscle pain", "back pain",
            "confusion", "enlarged spleen",
        ],
    },
    {
        "name": "Dengue",
        "description": "A mosquito-borne viral infection causing severe flu-like illness, sometimes progressing to life-threatening dengue hemorrhagic fever.",
        "severity": "High",
        "prevention": "Eliminate standing water|Use repellents|Wear long sleeves|Use mosquito nets|Community fogging programs",
        "symptoms": [
            "fever", "high fever", "severe headache", "eye pain",
            "joint pain", "muscle pain", "body pain", "rash",
            "nausea", "vomiting", "fatigue", "mild bleeding",
            "nose bleed", "gum bleeding", "easy bruising",
            "low platelet count", "abdominal pain", "loss of appetite",
            "chills", "sweating",
        ],
    },
    {
        "name": "Diabetes",
        "description": "A chronic metabolic condition where the body cannot properly regulate blood glucose levels due to insufficient insulin production or resistance.",
        "severity": "High",
        "prevention": "Healthy diet|Regular exercise|Weight management|Regular blood sugar monitoring|Avoid sugary drinks",
        "symptoms": [
            "excessive thirst", "frequent urination", "fatigue",
            "blurred vision", "weight loss", "slow wound healing",
            "frequent infections", "tingling hands", "tingling feet",
            "numbness in feet", "numbness in hands", "dry mouth",
            "fruity breath", "nausea", "abdominal pain",
            "loss of appetite", "skin darkening", "itchy skin",
            "recurrent yeast infections", "headache",
        ],
    },
    {
        "name": "Tuberculosis",
        "description": "A serious airborne bacterial infection caused by Mycobacterium tuberculosis, primarily affecting the lungs.",
        "severity": "High",
        "prevention": "BCG vaccination|Good ventilation|Avoid prolonged exposure to infected individuals|Complete antibiotic course|Regular TB screening",
        "symptoms": [
            "cough", "persistent cough", "coughing blood", "chest pain",
            "weight loss", "night sweats", "fever", "fatigue",
            "loss of appetite", "shortness of breath", "chills",
            "swollen lymph nodes", "back pain", "hoarseness",
            "difficulty swallowing",
        ],
    },
    {
        "name": "Asthma",
        "description": "A chronic respiratory condition characterized by inflammation and narrowing of the airways, causing recurring breathing difficulties.",
        "severity": "Moderate",
        "prevention": "Avoid triggers|Use prescribed inhalers|Monitor air quality|Keep indoor air clean|Get flu vaccine annually",
        "symptoms": [
            "wheezing", "shortness of breath", "chest tightness",
            "chest pain", "cough", "persistent cough", "dry cough",
            "fatigue", "difficulty sleeping", "rapid breathing",
            "anxiety", "coughing at night", "coughing during exercise",
            "mucus production",
        ],
    },
    {
        "name": "Typhoid",
        "description": "A bacterial infection caused by Salmonella Typhi spread through contaminated food and water, affecting the digestive system.",
        "severity": "High",
        "prevention": "Safe drinking water|Typhoid vaccination|Strict food hygiene|Wash hands before eating|Avoid street food in endemic areas",
        "symptoms": [
            "fever", "high fever", "headache", "fatigue", "nausea",
            "body pain", "weight loss", "abdominal pain", "diarrhea",
            "constipation", "rash", "loss of appetite", "sweating",
            "chills", "cough", "bloating", "vomiting",
            "enlarged spleen", "enlarged liver", "confusion",
        ],
    },
    {
        "name": "Common Cold",
        "description": "A mild viral infection of the upper respiratory tract caused by rhinoviruses and other viruses.",
        "severity": "Low",
        "prevention": "Wash hands frequently|Avoid close contact with sick people|Stay hydrated|Avoid touching face|Disinfect surfaces",
        "symptoms": [
            "runny nose", "stuffy nose", "sneezing", "sore throat",
            "cough", "mild fever", "headache", "fatigue",
            "watery eyes", "mild body pain", "loss of smell",
            "loss of taste", "ear pressure", "postnasal drip",
            "mild chills", "mucus production",
        ],
    },
    {
        "name": "Migraine",
        "description": "A neurological disorder causing recurrent severe headaches, often accompanied by nausea and sensitivity to light and sound.",
        "severity": "Moderate",
        "prevention": "Regular sleep schedule|Stay hydrated|Identify and avoid personal triggers|Stress management|Limit caffeine and alcohol",
        "symptoms": [
            "severe headache", "throbbing headache", "one-sided headache",
            "nausea", "vomiting", "sensitivity to light",
            "sensitivity to sound", "sensitivity to smell",
            "visual aura", "dizziness", "fatigue", "neck pain",
            "facial pain", "blurred vision", "tingling face",
            "difficulty speaking", "irritability", "depression",
            "yawning", "food cravings",
        ],
    },
    {
        "name": "Pneumonia",
        "description": "An infection that inflames the air sacs in one or both lungs, which may fill with fluid or pus.",
        "severity": "High",
        "prevention": "Pneumococcal vaccination|Flu vaccine|Avoid smoking|Wash hands regularly|Maintain good hygiene",
        "symptoms": [
            "fever", "high fever", "chills", "cough", "productive cough",
            "chest pain", "shortness of breath", "rapid breathing",
            "fatigue", "nausea", "vomiting", "diarrhea",
            "sweating", "loss of appetite", "bluish lips",
            "confusion", "rapid heart rate", "muscle pain",
            "headache", "coughing blood",
        ],
    },
    {
        "name": "Hypertension",
        "description": "A chronic condition where blood pressure in the arteries is persistently elevated, straining the heart and blood vessels.",
        "severity": "High",
        "prevention": "Reduce salt intake|Regular exercise|Limit alcohol|Quit smoking|Manage stress|Maintain healthy weight",
        "symptoms": [
            "headache", "severe headache", "dizziness", "chest pain",
            "shortness of breath", "fatigue", "blurred vision",
            "nausea", "nose bleed", "ear ringing", "palpitations",
            "facial flushing", "blood in urine", "irregular heartbeat",
            "anxiety", "difficulty sleeping", "neck pain",
        ],
    },
    {
        "name": "Anemia",
        "description": "A condition where the body lacks enough healthy red blood cells to carry adequate oxygen to tissues.",
        "severity": "Moderate",
        "prevention": "Iron-rich diet|Vitamin B12 supplements|Folate-rich foods|Regular health checkups|Treat underlying conditions",
        "symptoms": [
            "fatigue", "extreme fatigue", "weakness", "pale skin",
            "shortness of breath", "dizziness", "headache",
            "cold hands", "cold feet", "chest pain", "irregular heartbeat",
            "brittle nails", "hair loss", "loss of appetite",
            "sore tongue", "difficulty concentrating", "rapid heartbeat",
            "fainting", "yellowing skin", "leg cramps",
        ],
    },
    {
        "name": "COVID-19",
        "description": "A respiratory illness caused by the SARS-CoV-2 virus, ranging from mild symptoms to severe pneumonia.",
        "severity": "High",
        "prevention": "Vaccination|Wear masks|Social distancing|Frequent hand washing|Avoid crowded places|Good ventilation",
        "symptoms": [
            "fever", "cough", "dry cough", "shortness of breath",
            "fatigue", "body pain", "headache", "loss of taste",
            "loss of smell", "sore throat", "runny nose",
            "nausea", "vomiting", "diarrhea", "chills",
            "chest pain", "difficulty breathing", "confusion",
            "rash", "joint pain", "brain fog",
        ],
    },
    {
        "name": "Chickenpox",
        "description": "A highly contagious viral infection caused by the varicella-zoster virus, causing an itchy blister-like rash.",
        "severity": "Low",
        "prevention": "Varicella vaccine|Avoid contact with infected individuals|Keep nails short|Wear loose clothing|Calamine lotion for itch",
        "symptoms": [
            "rash", "itchy rash", "blisters", "fever", "mild fever",
            "fatigue", "loss of appetite", "headache", "body pain",
            "sore throat", "stomach ache", "chills",
            "fluid-filled blisters", "crusting blisters",
        ],
    },
    {
        "name": "Hepatitis B",
        "description": "A serious liver infection caused by the hepatitis B virus that can become chronic and lead to liver failure or cancer.",
        "severity": "High",
        "prevention": "Hepatitis B vaccine|Avoid sharing needles|Practice safe sex|Don't share personal items|Regular screening",
        "symptoms": [
            "fatigue", "nausea", "vomiting", "abdominal pain",
            "jaundice", "dark urine", "pale stool", "joint pain",
            "fever", "loss of appetite", "itchy skin",
            "weight loss", "swollen abdomen", "easy bruising",
            "spider veins", "confusion", "swollen legs",
        ],
    },
    {
        "name": "Gastroenteritis",
        "description": "An intestinal infection causing inflammation of the stomach and intestines, commonly called stomach flu.",
        "severity": "Low",
        "prevention": "Wash hands frequently|Safe food handling|Drink clean water|Avoid contaminated food|Rotavirus vaccine for children",
        "symptoms": [
            "diarrhea", "nausea", "vomiting", "stomach cramps",
            "abdominal pain", "fever", "mild fever", "headache",
            "muscle pain", "loss of appetite", "fatigue",
            "dehydration", "bloating", "chills",
        ],
    },
    {
        "name": "Urinary Tract Infection",
        "description": "A bacterial infection affecting any part of the urinary system — kidneys, bladder, ureters, or urethra.",
        "severity": "Moderate",
        "prevention": "Stay hydrated|Urinate after intercourse|Wipe front to back|Avoid holding urine|Wear cotton underwear",
        "symptoms": [
            "frequent urination", "painful urination", "burning urination",
            "cloudy urine", "blood in urine", "strong urine odor",
            "pelvic pain", "lower abdominal pain", "back pain",
            "fever", "chills", "nausea", "fatigue",
            "pressure in lower abdomen",
        ],
    },
    {
        "name": "Arthritis",
        "description": "Inflammation of one or more joints causing pain, stiffness, and swelling, with many types including osteoarthritis and rheumatoid arthritis.",
        "severity": "Moderate",
        "prevention": "Regular exercise|Maintain healthy weight|Protect joints|Balanced diet|Avoid repetitive stress on joints",
        "symptoms": [
            "joint pain", "joint swelling", "joint stiffness",
            "reduced range of motion", "redness around joints",
            "warmth around joints", "fatigue", "fever",
            "loss of appetite", "weight loss", "morning stiffness",
            "muscle weakness", "anemia", "numbness in hands",
            "dry eyes", "dry mouth",
        ],
    },
    {
        "name": "Depression",
        "description": "A common and serious mood disorder causing persistent feelings of sadness and loss of interest, affecting daily life.",
        "severity": "Moderate",
        "prevention": "Regular exercise|Social connections|Stress management|Adequate sleep|Limit alcohol|Seek therapy early",
        "symptoms": [
            "persistent sadness", "loss of interest", "fatigue",
            "sleep disturbance", "difficulty sleeping", "sleeping too much",
            "appetite changes", "weight loss", "weight gain",
            "difficulty concentrating", "feelings of worthlessness",
            "feelings of guilt", "irritability", "anxiety",
            "body pain", "headache", "social withdrawal",
            "loss of motivation", "slow movements", "suicidal thoughts",
        ],
    },
    {
        "name": "Hypothyroidism",
        "description": "A condition where the thyroid gland doesn't produce enough thyroid hormone, slowing down many bodily functions.",
        "severity": "Moderate",
        "prevention": "Adequate iodine intake|Regular thyroid screening|Avoid excessive soy and raw cruciferous vegetables|Monitor medications",
        "symptoms": [
            "fatigue", "weight gain", "cold intolerance", "cold hands",
            "cold feet", "constipation", "dry skin", "hair loss",
            "brittle nails", "slow heart rate", "depression",
            "muscle weakness", "joint pain", "muscle cramps",
            "puffy face", "hoarseness", "heavy menstrual periods",
            "difficulty concentrating", "memory problems", "elevated cholesterol",
        ],
    },
]


def build_csv(diseases: list[dict], output_path: str) -> None:
    # Collect every unique symptom across all diseases
    all_symptoms: list[str] = []
    seen: set[str] = set()
    for d in diseases:
        for s in d["symptoms"]:
            if s not in seen:
                all_symptoms.append(s)
                seen.add(s)

    rows = []
    for d in diseases:
        disease_symptoms = set(d["symptoms"])
        row: dict = {
            "name":        d["name"],
            "description": d["description"],
            "severity":    d["severity"],
            "prevention":  d["prevention"],
        }
        for symptom in all_symptoms:
            row[symptom] = 1 if symptom in disease_symptoms else 0
        rows.append(row)

    df = pd.DataFrame(rows)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)

    print(f"✅ Dataset saved → {output_path}")
    print(f"   {len(diseases)} diseases | {len(all_symptoms)} unique symptoms | {df.shape[0]} rows × {df.shape[1]} columns")


if __name__ == "__main__":
    build_csv(DISEASES, "Data/disease_dataset.csv")