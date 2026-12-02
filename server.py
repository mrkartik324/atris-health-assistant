# app.py
from flask import Flask, request, jsonify
from flask_cors import CORS

# Initialize the Flask application
app = Flask(__name__)
# Enable CORS to allow your frontend to communicate with this backend
CORS(app)

# --- KNOWLEDGE BASE ---
# In a real application, this should be in a separate JSON file or a database.
# This database contains the chatbot's knowledge about various conditions.
knowledge_base = [
    {
        "id": "common_cold",
        "keywords": ["sore throat", "runny nose", "cough", "sneezing", "mild fever"],
        "severity": "mild",
        "response": {
            "condition_guess": "Common Cold",
            "precautions": [
                "Get plenty of rest to help your body fight the infection.",
                "Stay hydrated by drinking water, juice, or warm lemon water.",
                "Use a humidifier to ease nasal congestion."
            ],
            "home_remedies": [
                "Gargle with warm salt water for a sore throat.",
                "Drink warm herbal tea with honey and lemon."
            ],
            "medicine_info": "Over-the-counter pain relievers like Paracetamol or Ibuprofen can help with fever and aches. **Always consult a pharmacist and read the label before taking any medication.**"
        }
    },
    {
        "id": "influenza",
        "keywords": ["high fever", "body aches", "fatigue", "headache", "chills", "dry cough"],
        "severity": "moderate",
        "response": {
            "condition_guess": "Influenza (Flu)",
            "precautions": [
                "Isolate yourself to prevent spreading the virus.",
                "Rest is crucial for recovery.",
                "Drink plenty of fluids to avoid dehydration."
            ],
            "home_remedies": [
                "Warm soups and broths can be soothing and hydrating."
            ],
            "medicine_info": "Antiviral drugs may be prescribed by a doctor. For symptom relief, consider OTC medications for fever and pain. **A doctor's consultation is highly recommended.**"
        }
    }
]

# --- RED FLAG SYMPTOMS ---
# These keywords will immediately trigger a "consult a doctor" message.
red_flag_symptoms = [
    "chest pain", "difficulty breathing", "shortness of breath", "severe headache",
    "uncontrolled bleeding", "numbness in face", "high fever over 103f", "fainting"
]

# --- API ENDPOINT ---
# This is the main endpoint that your frontend will send messages to.
@app.route('/chat', methods=['POST'])
def chat():
    """Handles incoming chat messages."""
    try:
        # Get the user's message from the incoming JSON request
        user_message = request.json['message'].lower()

        # 1. First, check for any red flag symptoms
        for symptom in red_flag_symptoms:
            if symptom in user_message:
                response = {
                    "text": f"The symptom you mentioned ('{symptom}') can be serious. It is strongly advised to consult a doctor immediately. In case of an emergency, please contact your local emergency services.",
                    "action": "seek_medical_help"
                }
                return jsonify(response)

        # 2. If no red flags, try to match keywords to the knowledge base
        matched_condition = None
        highest_match_count = 0

        for condition in knowledge_base:
            match_count = sum(1 for keyword in condition["keywords"] if keyword in user_message)
            if match_count > highest_match_count:
                highest_match_count = match_count
                matched_condition = condition

        # 3. Formulate the response based on the best match
        if matched_condition and highest_match_count > 0:
            # Found a relevant condition
            response_data = matched_condition['response']
            response_text = (
                f"Based on your symptoms, this might be related to a **{response_data['condition_guess']}**.\n\n"
                f"**Here are some general precautions:**\n"
                f"- {'\n- '.join(response_data['precautions'])}\n\n"
                f"**Possible home remedies:**\n"
                f"- {'\n- '.join(response_data['home_remedies'])}\n\n"
                f"**Regarding Medication:**\n{response_data['medicine_info']}\n\n"
                "**Disclaimer:** I am an AI assistant, not a medical professional. This is for informational purposes only."
            )
            response = {"text": response_text}
        else:
            # Could not find a match
            response = {
                "text": "I'm sorry, I couldn't fully understand your symptoms. Could you please describe them more clearly? Remember to consult a doctor for a proper diagnosis."
            }

        return jsonify(response)

    except Exception as e:
        # Handle potential errors, like missing 'message' key in the request
        return jsonify({"error": "An error occurred. Make sure you are sending a JSON with a 'message' key."}), 400

# --- MAIN EXECUTION ---
if __name__ == '__main__':
    # Runs the Flask server on your local machine
    # debug=True allows the server to auto-reload when you save the file
    app.run(host='0.0.0.0', port=5000, debug=True)