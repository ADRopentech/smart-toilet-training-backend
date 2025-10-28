#from flask import Flask
import numpy as np
import pandas as pd
from flask import Flask, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

def time_index(start: str, periods: str, freq: str = 'T'):
    return pd.date_range(start = start, periods = periods, freq = freq)

def generate_operating_status(periods: int, cycle_on: int, cycle_off: int):
    
    pattern = np.array([1]*cycle_on + [0]*cycle_off)
    repeats = (periods + len(pattern) - 1) // len(pattern)
    arr = np.tile(pattern, repeats)[:periods]
    return arr.astype(int)

def generate_water_tank_level(periods: int, cycle_on: int, cycle_off: int):

    pattern = np.array([1]*cycle_on + [0]*cycle_off)
    repeats = (periods + len(pattern) - 1) // len(pattern)
    arr = np.tile(pattern, repeats)[:periods]
    return arr.astype(int)

def generate_toilet_usage(periods, cycle_on, cycle_off):

    pattern = np.array([1]*cycle_on + [0]*cycle_off)
    repeats = (periods + len(pattern) - 1) // len(pattern)
    arr = np.tile(pattern, repeats)[:periods]
    return arr.astype(int)

def generate_temperatures(periods, base1 = 20.0, base2 = 21.0, slope1 = 0.01, slope2 = 0.005):

    t = np.arange(periods)
    temp1 = base1 + slope1 * t
    temp2 = base2 + slope2 * t
    return temp1, temp2

def generate_energy_consumption(status, temp1, temp2, base_energy=5.0, coeff_temp=0.1):
    avg_temp = (temp1+temp2)/2.0
    energy_when_on = base_energy + coeff_temp*avg_temp
    energy = status * energy_when_on
    return energy

def build_dataframe(time_index, operating_status, water_tank_level, toilet_usage, temp1, temp2 , energy_consumption):
    df = pd.DataFrame({
        "operating_status": operating_status,
        "water_tank_level": water_tank_level,
        "toilet_usage": toilet_usage,
        "torr_temp1": temp1,
        "torr_temp2": temp2,
        "energy_consumption": energy_consumption
    }, index = time_index)

    df.index.name = "timestamp"

    return df

start = "2025-10-04 00:00:00"
periods = 24 * 4
freq = "15T"
cycle_on = 3
cycle_off = 1

times = time_index(start, periods, freq)
operating_status = generate_operating_status(periods, cycle_on, cycle_off)
water_tank_level = generate_water_tank_level(periods, cycle_on, cycle_off)
toilet_usage = generate_toilet_usage(periods, cycle_on, cycle_off)
torr_temp1, torr_temp2 = generate_temperatures(periods)
energy_consumption = generate_energy_consumption(operating_status, torr_temp1, torr_temp2)

df = build_dataframe(times, operating_status, water_tank_level, toilet_usage, torr_temp1, torr_temp2, energy_consumption)

# Operating status API
@app.route("/api/operating_status")
def operating_status_api():

    series = df["operating_status"]

    labels = [ts.isoformat() for ts in series.index.to_pydatetime()]

    values = [int(v) for v in series.values]

    return jsonify({"labels": labels, "values": values})

@app.route("/api/operating_status_latest")
def operating_status_latest_api():

    latest = df["operating_status"].iloc[-1]
    return jsonify({"label": df.index[-1].isoformat(), "value": int(latest)})

# Water tank level API
@app.route("/api/water_tank_level")
def water_tank_level_api():
    series = df["water_tank_level"]

    labels = [ts.isoformat() for ts in series.index.to_pydatetime()]

    values = [int(v) for v in series.values]

    return jsonify({"labels": labels, "values": values})

@app.route("/api/water_tank_level_latest")
def water_tank_level_latest_api():
    latest = df["water_tank_level"].iloc[-1]
    return jsonify({"label": df.index[-1].isoformat(), "value": int(latest)})

# Toilet usage API
@app.route("/api/toilet_usage")
def toilet_usage_api():
    series = df["toilet_usage"]

    labels = [ts.isoformat() for ts in series.index.to_pydatetime()]

    values = [int(v) for v in series.values]

    return jsonify({"labels": labels, "values": values})

@app.route("/api/toilet_usage_latest")
def toilet_usage_latest_api():
    latest = df["toilet_usage"].iloc[-1]
    return jsonify({"label": df.index[-1].isoformat(), "value": int(latest)})

# Torrefraction temperature API
@app.route("/api/torr_temperatures")
def torr_temperatures_api():
    series1 = df["torr_temp1"]
    series2 = df["torr_temp2"]

    labels = [ts.isoformat() for ts in series1.index.to_pydatetime()]

    values1 = [float(v) for v in series1.values]
    values2 = [float(v) for v in series2.values]

    return jsonify({"labels": labels, "values1": values1, "values2": values2})

@app.route("/api/torr_temperatures_latest")
def torr_temperatures_latest_api():
    latest1 = df["torr_temp1"].iloc[-1]
    latest2 = df["torr_temp2"].iloc[-1]
    return jsonify({"label": df.index[-1].isoformat(), "value1": float(latest1), "value2": float(latest2)})

# Energy consumption API
@app.route("/api/energy_consumption")
def energy_consumption_api():
    series = df["energy_consumption"]

    labels = [ts.isoformat() for ts in series.index.to_pydatetime()]

    values = [float(v) for v in series.values]

    return jsonify({"labels": labels, "values": values})

@app.route("/api/energy_consumption_latest")
def energy_consumption_latest_api():
    latest = df["energy_consumption"].iloc[-1]
    return jsonify({"label": df.index[-1].isoformat(), "value": float(latest)})

if __name__ == "__main__":

    app.run(debug = True, port = 5000)


    