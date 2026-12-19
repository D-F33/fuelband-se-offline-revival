#!/usr/bin/env python3
"""Self-contained local dummy API for retired Nike+ Connect / FuelBand SE setup.

This only reproduces the minimum local responses needed by the old Windows
Nike+ Connect first-sync flow. It does not emulate Nike cloud services,
friends, history, challenges, or the mobile app backend.

Run from an elevated terminal so it can bind 80/443:

    python scripts/run_dummy.py
"""
import pathlib
import ssl
import threading

from flask import Flask, Request, jsonify, request
from werkzeug.serving import make_server

ROOT = pathlib.Path(__file__).resolve().parents[1]
CERT_PATH = ROOT / "certs" / "local.crt"
KEY_PATH = ROOT / "certs" / "local.key"

DEVICE_ID = "42424242424242"
SERIAL = "4242424242424242"

app = Flask(__name__)
_events = [
    {
        "id": 1,
        "type": "setup_complete",
        "dailyGoal": 2000,
        "band_name": "FuelBand",
    }
]

# The old dummy implementation called request.get_json() on empty/non-JSON
# bodies without silent=True, which produced 415/400 on ack-event routes.
_orig_get_json = Request.get_json


@app.before_request
def _silent_json_body():
    request.get_json = lambda silent=False: _orig_get_json(request, silent=True)


@app.route("/v1.0/device/imprint", methods=["POST"])
def imprint():
    return jsonify(
        {
            "id": DEVICE_ID,
            "serial": SERIAL,
            "band_color": "GREEN",
            "firmware_version": "A0.46.2296a",
            "software_version": "A0.46.2296a",
        }
    )


@app.route("/v1.0/device/onetimetoken")
def onetimetoken():
    return jsonify({"token": "ABCDEF", "deviceId": DEVICE_ID})


@app.route("/plus/setup/<token>")
def setup(token):
    return jsonify(
        {
            "success": True,
            "token": token,
            "deviceId": DEVICE_ID,
            "events": _events,
        }
    )


@app.route("/events/connect/<device_id>")
def events(device_id):
    return jsonify({"deviceId": device_id, "events": _events})


@app.route("/events/connect/<device_id>/ack/<int:event_id>")
def ack_event(device_id, event_id):
    global _events
    _events = [event for event in _events if event.get("id") != event_id]
    return jsonify({"deviceId": device_id, "acked": event_id})


@app.route("/map/getAccessToken")
def access_token():
    return jsonify({"accessToken": "local-dummy-token", "tokenType": "bearer"})


@app.route("/me/account")
def account():
    return jsonify({"id": "local-user", "nickname": "Doubao", "email": "local@example.invalid"})


@app.route("/v1.0/me/profile")
def profile():
    return jsonify(
        {
            "firstName": "John",
            "lastName": "Doe",
            "email": "john.doe@example.invalid",
            "weight": 70,
            "height": 180,
            "sex": "M",
            "dailyGoal": 2000,
            "timezone": "UTC",
        }
    )


@app.route("/v1.0/me/device/<device_id>")
def device_info(device_id):
    return jsonify(
        {
            "id": device_id,
            "serial": SERIAL,
            "firmwareVersion": "A0.46.2296a",
            "protocolVersion": 6,
            "bandName": "FuelBand",
        }
    )


@app.route("/v1.0/me/device/<device_id>/settings")
@app.route("/v1.0/me/device/<device_id>/settings/<pref>")
def device_settings(device_id, pref=None):
    payload = {
        "deviceId": device_id,
        "settings": {
            "band_name": "FuelBand",
            "dailyGoal": 2000,
            "moveReminder": False,
            "clock": 1,
            "units": "metric",
        },
    }
    if pref:
        payload["preference"] = pref
    return jsonify(payload)


@app.route("/v1.0/me/challenge/dailygoal/list")
def daily_goal_list():
    start = request.args.get("startTime", "0")
    end = request.args.get("endTime", "0")
    return jsonify(
        {
            "startTime": start,
            "endTime": end,
            "dailyGoals": [{"date": "local", "goal": 2000}],
        }
    )


@app.route("/v1.0/me/challenge", methods=["GET", "POST"])
def challenge():
    return jsonify({"success": True, "dailyGoal": 2000})


@app.route("/v1.0/me/activities/summary/daily/<day>")
def daily_summary(day):
    return jsonify(
        {
            "day": day,
            "fuel": 0,
            "steps": 0,
            "calories": 0,
            "distance": 0,
        }
    )


@app.route("/v1.0/me/sync/lasttimestamp")
def last_timestamp():
    return jsonify({"lastTimestamp": 0})


@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def catch_all(path):
    return jsonify({"success": True, "path": path})


def _serve(port: int, context=None):
    server = make_server("0.0.0.0", port, app, ssl_context=context)
    print(f"dummy API on {'https' if context else 'http'}://0.0.0.0:{port}", flush=True)
    server.serve_forever()


def main():
    if not CERT_PATH.exists() or not KEY_PATH.exists():
        raise SystemExit("Missing certificate. Run scripts/make_local_cert.py first.")

    tls_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    # Old Nike+ Connect links an old OpenSSL build; TLS 1.0/1.1 and legacy
    # ciphers are required for the local compatibility flow.
    tls_context.minimum_version = ssl.TLSVersion.TLSv1
    tls_context.maximum_version = ssl.TLSVersion.TLSv1_2
    try:
        tls_context.set_ciphers("DEFAULT:@SECLEVEL=0")
    except ssl.SSLError:
        pass
    tls_context.load_cert_chain(certfile=str(CERT_PATH), keyfile=str(KEY_PATH))

    for port in (80, 3000):
        threading.Thread(target=_serve, args=(port,), daemon=True).start()
    threading.Thread(target=_serve, args=(443, tls_context), daemon=True).start()

    print("Press Ctrl+C to stop.", flush=True)
    threading.Event().wait()


if __name__ == "__main__":
    main()
