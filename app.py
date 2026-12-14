"""Flask backend: receives sensor readings, predicts freshness, serves the dashboard.

Run:  python app.py      then open  http://127.0.0.1:5000
Send readings with bridge.py (Arduino) or any POST to /api/reading."""
from collections import deque
from datetime import datetime

import joblib
import pandas as pd
from flask import Flask, jsonify, render_template, request

from features import FEATURES, add_features

MODEL_PATH = "model/freshness_model.joblib"
SPOILED_LABEL = "spoiled"      # label name used when you collected data
PROBA_THRESHOLD = 0.70         # spoiled probability needed to count a reading as "spoiled"
CONSECUTIVE_NEEDED = 3         # alert only after this many spoiled readings in a row
BUFFER_SIZE = 20

app = Flask(__name__)
model = joblib.load(MODEL_PATH)

buffer = deque(maxlen=BUFFER_SIZE)    # recent raw readings (for rolling features)
history = deque(maxlen=100)           # recent results for the dashboard chart
state = {"consecutive_spoiled": 0}


def predict_latest():
    df = add_features(pd.DataFrame(list(buffer)))
    row = df[FEATURES].iloc[[-1]]
    proba = model.predict_proba(row)[0]
    classes = list(model.classes_)
    spoiled_prob = proba[classes.index(SPOILED_LABEL)] if SPOILED_LABEL in classes else 0.0
    label = classes[int(proba.argmax())]
    return label, float(spoiled_prob)


@app.route("/")
def dashboard():
    return render_template("index.html")


@app.route("/api/reading", methods=["POST"])
def receive_reading():
    data = request.get_json(force=True)
    try:
        reading = {
            "gas": float(data["gas"]),
            "temperature": float(data["temperature"]),
            "humidity": float(data["humidity"]),
        }
    except (KeyError, ValueError, TypeError):
        return jsonify({"error": "send JSON with gas, temperature, humidity"}), 400

    buffer.append(reading)
    label, spoiled_prob = predict_latest()

    # Consecutive-sample logic: avoids false alarms from a single noisy reading
    if spoiled_prob >= PROBA_THRESHOLD:
        state["consecutive_spoiled"] += 1
    else:
        state["consecutive_spoiled"] = 0
    alert = state["consecutive_spoiled"] >= CONSECUTIVE_NEEDED

    result = {
        **reading,
        "label": label,
        "spoiled_probability": round(spoiled_prob, 3),
        "alert": alert,
        "time": datetime.now().strftime("%H:%M:%S"),
    }
    history.append(result)
    return jsonify(result)


@app.route("/api/history")
def get_history():
    return jsonify(list(history))


if __name__ == "__main__":
    app.run(debug=True)
