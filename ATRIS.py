#!/usr/bin/env python3

"""

AI Health Assistant — Terminal-based + NLP + Local KB + MedlinePlus + Disease Prediction + Hospital Lookup

- Single symptom: local info

- Multiple symptoms: predict disease from disease_db.csv

- Hospital suggestions based on user city

"""



import os

import sys

import json

import uuid

import difflib

import requests

import re

import pandas as pd

from gtts import gTTS

from playsound import playsound

from xml.etree import ElementTree as ET



# ---------------- Config ----------------

SYMPTOM_KB_PATH = "symptom_kb.json"

DISEASE_DB_PATH = "disease_db.csv"

MEDLINEPLUS_SEARCH = "https://wsearch.nlm.nih.gov/ws/query"

HOSPITAL_SEARCH_API = "https://nominatim.openstreetmap.org/search"



# ---------------- Utilities ----------------

def safe_print(*args, **kwargs):

    print(*args, **kwargs)

    sys.stdout.flush()



def tts_speak(text, lang="en"):

    safe_print("ASSISTANT:", text)

    if not text.strip():

        return

    try:

        tts = gTTS(text=text, lang=lang, slow=False)

        fname = f"temp_{uuid.uuid4().hex}.mp3"

        tts.save(fname)

        playsound(fname)

        os.remove(fname)

    except Exception as e:

        safe_print("TTS error:", e)



def clean_html(text):

    if not text:

        return ""

    return re.sub(r"<.*?>", "", text)



# ---------------- Load KB ----------------

if not os.path.exists(SYMPTOM_KB_PATH):

    safe_print(f"ERROR: {SYMPTOM_KB_PATH} not found.")

    sys.exit(1)



with open(SYMPTOM_KB_PATH, "r", encoding="utf-8") as f:

    SYMPTOM_KB = json.load(f)



SYMPTOM_KEYS = list(SYMPTOM_KB.keys())



# Load disease DB

if not os.path.exists(DISEASE_DB_PATH):

    safe_print(f"ERROR: {DISEASE_DB_PATH} not found.")

    sys.exit(1)



DISEASE_DB = pd.read_csv(DISEASE_DB_PATH)



# ---------------- Symptom Extraction ----------------

def extract_symptoms(text):

    text = (text or "").lower()

    candidates = [t.strip() for t in re.findall(r"[a-zA-Z]+", text)]

    matched = []

    for cand in candidates:

        if cand in SYMPTOM_KEYS:

            matched.append(cand)

        else:

            close = difflib.get_close_matches(cand, SYMPTOM_KEYS, n=1, cutoff=0.8)

            if close:

                matched.append(close[0])

    return list(set(matched))



# ---------------- Disease Prediction ----------------

def predict_disease(symptom_list):

    symptom_list = [s.lower() for s in symptom_list]

    best_match = None

    max_overlap = 0



    for _, row in DISEASE_DB.iterrows():

        disease_symptoms = [s.strip().lower() for s in row["symptoms"].split(",")]

        overlap = len(set(symptom_list) & set(disease_symptoms))

        if overlap > max_overlap:

            max_overlap = overlap

            best_match = row



    return best_match if max_overlap > 0 else None



# ---------------- Compose Replies ----------------

def compose_reply(symptom_list):

    lines=[]

    if len(symptom_list) == 1:

        # Single symptom

        s = symptom_list[0]

        entry = SYMPTOM_KB.get(s, {})

        lines.append(f"Symptom: {s.capitalize()}")

        if entry.get("causes"): lines.append("Possible causes: " + "; ".join(entry["causes"]))

        if entry.get("precautions"): lines.append("Precautions: " + "; ".join(entry["precautions"]))

        if entry.get("home_remedies"): lines.append("Home remedies: " + "; ".join(entry["home_remedies"]))



        # Medicines

        medicines = []

        s_lower = s.lower()

        if "cold" in s_lower:

            medicines += ["Acetaminophen or Ibuprofen", "Decongestants", "Antihistamines"]

        elif "fever" in s_lower:

            medicines += ["Paracetamol", "Ibuprofen"]

        elif "headache" in s_lower:

            medicines += ["Acetaminophen", "Ibuprofen"]

        elif "cough" in s_lower:

            medicines += ["Cough suppressants", "Expectorants"]

        elif "sore throat" in s_lower:

            medicines += ["Lozenges", "Ibuprofen"]



        if medicines: lines.append("Medicines: " + "; ".join(medicines))



        # Ayurvedic suggestions

        ayurvedic = []

        if "fever" in s_lower: ayurvedic.append("Turmeric milk; Ginger tea")

        if "headache" in s_lower: ayurvedic.append("Peppermint oil; Ashwagandha")

        if "cough" in s_lower: ayurvedic.append("Honey with warm water; Tulsi")

        if ayurvedic: lines.append("Ayurvedic remedies: " + "; ".join(ayurvedic))



    else:

        # Multiple symptoms: predict disease

        disease = predict_disease(symptom_list)

        if disease is not None:

            lines.append(f"Disease: {disease['disease']}")

            lines.append(f"Description: {disease['description']}")

            lines.append(f"Precautions: {disease['precautions']}")

            lines.append(f"Medicines: {disease['medicines']}")

            lines.append(f"Ayurvedic remedies: {disease['ayurvedic_remedies']}")

            lines.append(f"Home remedies: {disease['home_remedies']}")

        else:

            lines.append("No matching disease found for the given symptoms.")



    return lines



# ---------------- MedlinePlus Search ----------------

def medlineplus_search(query, max_results=2):

    try:

        params = {"db":"healthTopics","term":query}

        r = requests.get(MEDLINEPLUS_SEARCH, params=params, timeout=10)

        r.raise_for_status()

        results=[]

        root = ET.fromstring(r.text)

        for doc in root.findall(".//document")[:max_results]:

            title = doc.findtext("content[@name='title']", "")

            snippet = doc.findtext("content[@name='snippet']", "")

            link = doc.findtext("content[@name='url']", "")

            snippet_clean = clean_html(snippet)

            if len(snippet_clean) > 200: snippet_clean = snippet_clean[:200].rstrip() + "..."

            results.append({

                "title": clean_html(title),

                "snippet": snippet_clean,

                "link": link

            })

        return results

    except Exception as e:

        safe_print("MedlinePlus search error:", e)

        return []



# ---------------- Hospital Search ----------------

def fetch_hospitals(city, limit=5):

    try:

        params = {"q": f"hospital in {city}", "format":"json", "limit":limit}

        r = requests.get(HOSPITAL_SEARCH_API, params=params, timeout=10, headers={"User-Agent":"health-assistant"})

        r.raise_for_status()

        data = r.json()

        hospitals = [item["display_name"] for item in data[:limit]]

        return hospitals

    except Exception as e:

        safe_print("Error fetching hospital list:", e)

        return []



# ---------------- Main Assistant ----------------

class AIHealthAssistant:

    def __init__(self):

        self.state = {}



    def speak(self, text):

        tts_speak(text)



    def ask_and_get(self, prompt):

        self.speak(prompt)

        ans = input("You: ")

        if ans.lower() in ("quit","exit"):

            self.speak("Exiting. Take care!")

            sys.exit(0)

        self.speak(f"You said: {ans}")

        return ans



    def run(self):

        try:

            name = self.ask_and_get("Hello, I am Atris. What is your name?")

            self.state['name'] = name.strip() or "User"

            age = self.ask_and_get(f"Thank you, {self.state['name']}. Could you tell me your age?")

            self.state['age'] = age.strip()

            gender = self.ask_and_get("And what is your gender?")

            self.state['gender'] = gender.strip()

            consent = self.ask_and_get("Do you consent to proceed with health-related questions? (yes/no)")

            if consent.lower() not in ("yes","y","haan","हो"):

                self.speak("No problem. You can come back anytime.")

                return



            symptoms_text = self.ask_and_get("Please describe the symptoms you are experiencing in detail.")

            duration = self.ask_and_get("How long have you had these symptoms? (e.g., 2 days)")

            self.state['symptoms'] = symptoms_text

            self.state['duration'] = duration



            matched = extract_symptoms(symptoms_text)

            if not matched:

                clar = self.ask_and_get("I couldn't clearly identify symptoms. Could you list the main symptom words?")

                matched = extract_symptoms(clar)



            reply_lines = compose_reply(matched)

            for line in reply_lines:

                self.speak(line)



            self.speak("Checking MedlinePlus for general health info...")

            mp_results = medlineplus_search(symptoms_text or " ".join(matched))

            if mp_results:

                for r in mp_results:

                    self.speak(f"Topic: {r.get('title','')}")

                    if r.get('snippet'): self.speak("Summary: " + r.get('snippet',''))

                    if r.get('link'): safe_print("Read more:", r.get('link'))

            else:

                self.speak("No MedlinePlus topics found.")



            # Ask for hospital

            want_hospital = self.ask_and_get("Do you want hospital suggestions in your city? (yes/no)")

            if want_hospital.lower() in ("yes","y","haan","हो"):

                city = self.ask_and_get("Please enter your city or area:")

                hospitals = fetch_hospitals(city)

                if hospitals:

                    self.speak(f"Here are some hospitals in {city}:")

                    for h in hospitals:

                        self.speak(h)

                else:

                    self.speak("No hospitals found for that city.")



            # Final exit message

            self.speak("Thank you for using Atris. You can type 'quit' or 'exit' anytime to leave the chatbot.")



        except Exception as e:

            safe_print("Error occurred:", e)



# ---------------- CLI Entry ----------------

def main():

    assistant = AIHealthAssistant()

    assistant.run()



if __name__ == "__main__":

    main()

