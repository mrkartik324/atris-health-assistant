# Atris: AI Health Assistant

Atris is a voice-enabled health assistant. You describe your symptoms, and it gives general health information: possible causes, precautions, home remedies, medicines and Ayurvedic suggestions. It can also fetch health topics from MedlinePlus and suggest hospitals in your city.

> **Medical disclaimer:** Atris is for **educational purposes only**. It is **not** a doctor and does **not** give a medical diagnosis. Always consult a qualified healthcare professional. In an emergency, call your local emergency number immediately.

## Features

- Voice replies using Google Text-to-Speech (gTTS)
- Symptom detection with spelling-mistake tolerance (fuzzy matching)
- **One symptom:** causes, precautions, home remedies, medicines and Ayurvedic remedies from a local knowledge base
- **Several symptoms:** disease prediction from `disease_db.csv`
- Health topic summaries from the [MedlinePlus](https://medlineplus.gov/) web service
- Nearby hospital suggestions through [OpenStreetMap Nominatim](https://nominatim.org/)
- Optional Flask REST API (`server.py`) with red-flag symptom detection (chest pain, difficulty breathing, etc.)
- Consent step before any health questions

## Project Structure

```
atris-health-assistant/
├── ATRIS.py            # Main terminal assistant (voice + text)
├── server.py           # Flask chatbot API (web backend)
├── symptom_kb.json     # Symptom knowledge base
├── disease_db.csv      # Disease database used for prediction
├── requirements.txt    # Python dependencies
├── .gitignore
└── README.md
```

## Requirements

- Python 3.10 or newer (3.12 recommended)
- Internet connection (voice, MedlinePlus and hospital search need it)
- Speakers or headphones

## Installation

```bash
# 1. Clone the repository
git clone https://github.com/YOUR-USERNAME/atris-health-assistant.git
cd atris-health-assistant

# 2. Create and activate a virtual environment
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS / Linux:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt
```

## Usage

### Terminal assistant

```bash
python ATRIS.py
```

Atris asks for your name, age, gender and consent, then asks about your symptoms. Type `quit` or `exit` at any time to leave.

### Flask API

```bash
python server.py
```

Send a message to the running server:

```bash
curl -X POST http://localhost:5000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "I have a sore throat and runny nose"}'
```

Response:

```json
{ "text": "Based on your symptoms, this might be related to a **Common Cold**..." }
```

## Data File Formats

**`symptom_kb.json`**

```json
{
  "fever": {
    "causes": ["Infection", "Heat exhaustion"],
    "precautions": ["Rest", "Drink fluids"],
    "home_remedies": ["Tulsi tea", "Cool compress"]
  }
}
```

**`disease_db.csv`** columns:

`disease, symptoms, description, precautions, medicines, ayurvedic_remedies, home_remedies`

The `symptoms` column holds comma-separated symptom names, for example `fever,cough,headache`.

## External Services Used

| Service | Purpose | API key needed |
| --- | --- | --- |
| MedlinePlus Web Service (NLM) | Health topic summaries | No |
| OpenStreetMap Nominatim | Hospital search | No |
| Google Text-to-Speech (gTTS) | Voice output | No |

No API keys are used in this project. Never commit passwords, tokens or `.env` files to the repository.

## Privacy Notice

- Text that Atris speaks is sent to Google's text-to-speech service.
- Your symptom text is sent to MedlinePlus, and your city name is sent to Nominatim.
- Do not enter real names, phone numbers or other private details.
- Atris does not store your data on disk.

## Limitations

- Disease prediction is a simple symptom-overlap match, not a clinical tool.
- The knowledge base is small and should be reviewed by a medical professional before real-world use.
- Hospital results come from OpenStreetMap and may be incomplete.

## Contributing

Pull requests are welcome. Please open an issue first to discuss large changes.

## License

Released under the MIT License.

## Author

**Your Name**
GitHub: [@mrkartik324](https://github.com/mrkartik324)
