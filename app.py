from flask import Flask, request, jsonify
from flask_cors import CORS

from inference import run_inference
from itinerary import generate_itinerary   # NEW import

app = Flask(__name__)
CORS(app)

# -------------------------------
# AI RECOMMENDATION ENDPOINT
# -------------------------------
@app.route("/recommend", methods=["POST"])
def recommend():
    user_data = request.json
    result = run_inference(user_data)
    return jsonify(result)

# -------------------------------
# ITINERARY GENERATION ENDPOINT
# -------------------------------
@app.route("/itinerary", methods=["POST"])
def itinerary_api():
    data = request.get_json()

    place = data.get("place")
    days = int(data.get("days", 3))
    members = int(data.get("members", 1))
    ages = data.get("ages", "")

    result = generate_itinerary(place, days, members, ages)

    return jsonify(result)

# -------------------------------
# APP RUN
# -------------------------------
if __name__ == "__main__":
    app.run(debug=True)
