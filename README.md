# Food Freshness Detector (Gas + ML)

Real-time food freshness monitoring using an MQ135 gas sensor, a DHT11 temperature/humidity sensor and a machine learning model. An Arduino UNO reads the sensors, a Flask backend classifies freshness, and a web dashboard shows live readings and alerts.

## How it works
1. **Arduino UNO** reads MQ135 (gas), DHT11 (temperature, humidity), shows values on an LCD and sends `gas,temperature,humidity` over serial every 2 seconds.
2. **bridge.py** forwards each reading to the Flask backend.
3. **Feature engineering** (`features.py`): rolling mean and standard deviation of gas, short-term change (delta), rolling temperature and humidity.
4. **Random Forest model** (`train_model.py`) classifies each reading as fresh or spoiled.
5. **Alert logic** (`app.py`): an alert fires only after 3 consecutive readings with spoiled probability of 70% or more, which reduces false alarms.
6. **Dashboard** (`templates/index.html`) shows status, spoiled probability, sensor values and a live gas chart.

## Tools
Python, Flask, scikit-learn, Pandas, Arduino (C++), HTML, CSS, JavaScript, Chart.js

## Project structure
```
arduino/freshness_sensor/freshness_sensor.ino   Arduino sketch
collect_data.py     record labelled readings to data/sensor_data.csv
features.py         feature engineering (shared by training and the app)
train_model.py      train and evaluate the model
app.py              Flask backend and API
bridge.py           serial (Arduino) to Flask forwarder
templates/index.html  dashboard
```

## Setup
```
pip install -r requirements.txt
```
1. Upload the `.ino` sketch to the Arduino (wiring is in the comments at the top of the file).
2. Record data: `python collect_data.py --port COM3 --label fresh --minutes 10` (repeat for `spoiled`, several sessions each).
3. Train: `python train_model.py`
4. Run the app: `python app.py`, then open http://127.0.0.1:5000
5. In a second terminal: `python bridge.py --port COM3`

## Results
- Dataset size: [fill from train_model.py output]
- Model: Random Forest
- Accuracy: [fill from train_model.py output]

## Future work
Blynk mobile notifications, WiFi (ESP) transmission, more food types and more spoilage stages.
