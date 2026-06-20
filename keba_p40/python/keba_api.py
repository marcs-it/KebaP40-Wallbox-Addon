import requests
import time
import json
import urllib3
urllib3.disable_warnings()

REQUEST_TIMEOUT = 4       # KEBA braucht manchmal >3s
REQUEST_RETRIES = 2       # Wiederholungen

class KebaAPI:
    def __init__(self, cfg, status_callback=None):
        self.cfg = cfg
        self.status = status_callback
        # Validierung
        required = ["wallbox_ip", "wallbox_id", "username", "password"]
        for key in required:
            if not cfg.get(key):
                raise ValueError(f"Missing required config value: {key}")
        self.base = f"https://{cfg['wallbox_ip']}:8443/v2"
        self.access_token = None
        self.refresh_token = None
        self.load_tokens()

    # ---------------------------------------------------------
    # TOKEN HANDLING
    # ---------------------------------------------------------
    def load_tokens(self):
        try:
            with open("/config/wallbox/tokens.json", "r") as f:
                data = json.load(f)
                self.access_token = data.get("accessToken")
                self.refresh_token = data.get("refreshToken")
        except:
            self.log("No tokens.json found, will login fresh")

    def save_tokens(self):
        with open("/config/wallbox/tokens.json", "w") as f:
            json.dump({
                "accessToken": self.access_token,
                "refreshToken": self.refresh_token
            }, f)

    # ---------------------------------------------------------
    # INTERNAL REQUEST WRAPPER (stabil, KEBA‑freundlich)
    # ---------------------------------------------------------
    def _request(self, method, url, **kwargs):
        for attempt in range(REQUEST_RETRIES):
            try:
                r = requests.request(
                    method,
                    url,
                    verify=False,
                    timeout=REQUEST_TIMEOUT,
                    **kwargs
                )
                return r
            except Exception as e:
                self.log(f"Request error ({method} {url}): {e}")
                time.sleep(0.5)

        # WICHTIG:
        # Niemals None zurückgeben → sonst verschwinden Sensoren
        return FakeResponse({"error": "request_failed"}, 599)

    # ---------------------------------------------------------
    # LOGIN / REFRESH
    # ---------------------------------------------------------
    def login(self):
        self.log("Performing LOGIN…")
        url = f"{self.base}/jwt/login"
        payload = {
            "username": self.cfg["username"],
            "password": self.cfg["password"]
        }

        r = self._request("POST", url, json=payload)
        if r.status_code != 200:
            self.log("LOGIN FAILED:", r.text)
            time.sleep(2)
            return self.login()

        data = r.json()
        if "accessToken" not in data:
            self.log("LOGIN ERROR: No accessToken in response:", data)
            time.sleep(2)
            return self.login()

        self.access_token = data["accessToken"]
        self.refresh_token = data["refreshToken"]
        self.save_tokens()
        self.log("LOGIN OK")

    def refresh(self):
        if not self.refresh_token:
            self.log("No refresh token → LOGIN required")
            return self.login()

        self.log("Refreshing access token…")
        url = f"{self.base}/jwt/refresh"
        headers = {"Authorization": f"Bearer {self.refresh_token}"}

        r = self._request("POST", url, headers=headers)
        if r.status_code != 200:
            self.log("REFRESH FAILED:", r.text)
            return self.login()

        data = r.json()
        if "accessToken" not in data:
            self.log("REFRESH ERROR: No accessToken in response:", data)
            return self.login()

        self.access_token = data["accessToken"]
        self.save_tokens()
        self.log("REFRESH OK")

    # ---------------------------------------------------------
    # GET (stabil, KEBA‑freundlich)
    # ---------------------------------------------------------
    def get(self, endpoint):
        if not self.access_token:
            self.login()

        url = f"{self.base}/{endpoint}"
        headers = {"Authorization": f"Bearer {self.access_token}"}

        r = self._request("GET", url, headers=headers)

        # Token abgelaufen?
        if r.status_code == 401:
            self.log("401 → Access token expired, refreshing…")
            self.refresh()
            headers = {"Authorization": f"Bearer {self.access_token}"}
            r = self._request("GET", url, headers=headers)

        # KEBA liefert IMMER JSON → wir auch
        try:
            return r.json()
        except:
            self.log("JSON decode error on GET", endpoint)
            return {"error": "json_decode_failed"}

    # ---------------------------------------------------------
    # POST / PUT
    # ---------------------------------------------------------
    def set_phases(self, wallbox_id, phases):
        if phases not in [1, 3]:
            self.log("Invalid phase count:", phases)
            return False

        url = f"{self.base}/wallboxes/{wallbox_id}/phase-toggle?numberOfPhases={phases}"
        headers = {"Authorization": f"Bearer {self.access_token}"}

        r = self._request("POST", url, json={}, headers=headers)

        if r.status_code == 401:
            self.refresh()
            headers = {"Authorization": f"Bearer {self.access_token}"}
            r = self._request("POST", url, json={}, headers=headers)

        self.log("Phase toggle response:", r.text)
        return r.status_code == 200

    def start_charging(self, wallbox_id):
        url = f"{self.base}/wallboxes/{wallbox_id}/start-charging"
        headers = {"Authorization": f"Bearer {self.access_token}"}

        r = self._request("POST", url, json={}, headers=headers)

        if r.status_code == 401:
            self.refresh()
            headers = {"Authorization": f"Bearer {self.access_token}"}
            r = self._request("POST", url, json={}, headers=headers)

        self.log("Start charging response:", r.text)
        return r.status_code == 200

    def stop_charging(self, wallbox_id):
        url = f"{self.base}/wallboxes/{wallbox_id}/stop-charging"
        headers = {"Authorization": f"Bearer {self.access_token}"}

        r = self._request("POST", url, json={}, headers=headers)

        if r.status_code == 401:
            self.refresh()
            headers = {"Authorization": f"Bearer {self.access_token}"}
            r = self._request("POST", url, json={}, headers=headers)

        self.log("Stop charging response:", r.text)
        return r.status_code == 200

    def set_availability(self, wallbox_id, available: bool):
        url = f"{self.base}/wallboxes/{wallbox_id}/change-availability"
        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }
        payload = {"available": "true" if available else "false"}

        r = self._request("POST", url, json=payload, headers=headers)

        if r.status_code == 401:
            self.refresh()
            headers = {"Authorization": f"Bearer {self.access_token}",
                       "Content-Type": "application/json"}
            r = self._request("POST", url, json=payload, headers=headers)

        self.log("Availability response:", r.text)
        return r.status_code == 200


    def set_price(self, price):
        url = f"{self.base}/configs/system/"
        headers = {"Authorization": f"Bearer {self.access_token}"}
        payload = {"configs": [{"key": "price", "value": price}]}

        r = self._request("PUT", url, json=payload, headers=headers)

        if r.status_code == 401:
            self.refresh()
            headers = {"Authorization": f"Bearer {self.access_token}"}
            r = self._request("PUT", url, json=payload, headers=headers)

        self.log("Set price response:", r.text)
        return r.status_code == 200

    def set_lmgmt(self, key, value):
        url = f"{self.base}/configs/lmgmt"
        headers = {"Authorization": f"Bearer {self.access_token}"}
        payload = {"configs": [{"key": key, "value": value}]}

        r = self._request("PUT", url, json=payload, headers=headers)

        if r.status_code == 401:
            self.refresh()
            headers = {"Authorization": f"Bearer {self.access_token}"}
            r = self._request("PUT", url, json=payload, headers=headers)

        self.log("LMGMT response:", r.text)
        return r.status_code == 200

    def get_lmgmt(self, prop):
        return self.get(f"configs/lmgmt/{prop}")
    
    def reboot_wallbox(self, wallbox_id):
        # Neuer globaler System-Reboot-Endpunkt
        url = f"{self.base}/systems/reboot"
        headers = {"Authorization": f"Bearer {self.access_token}"}

        r = self._request("POST", url, json={}, headers=headers)

        # Token abgelaufen?
        if r.status_code == 401:
            self.refresh()
            headers = {"Authorization": f"Bearer {self.access_token}"}
            r = self._request("POST", url, json={}, headers=headers)

        # KEBA gibt 202 ACCEPTED zurück → also OK
        self.log("System reboot response:", r.text)
        return r.status_code in [200, 202]

    def unlock_wallbox(self, wallbox_id):
        url = f"{self.base}/wallboxes/{wallbox_id}/unlock"
        headers = {"Authorization": f"Bearer {self.access_token}"}

        r = self._request("POST", url, json={}, headers=headers)

        if r.status_code == 401:
            self.refresh()
            headers = {"Authorization": f"Bearer {self.access_token}"}
            r = self._request("POST", url, json={}, headers=headers)

        self.log("Unlock response:", r.text)
        return r.status_code == 200


    # ---------------------------------------------------------
    # LOGGING
    # ---------------------------------------------------------
    def log(self, *msg):
        text = " ".join(str(m) for m in msg)
        if self.status:
            self.status(text)
        else:
            print(text)


# ---------------------------------------------------------
# FakeResponse → verhindert None‑Rückgaben
# ---------------------------------------------------------
class FakeResponse:
    def __init__(self, json_data, status_code):
        self._json = json_data
        self.status_code = status_code
        self.text = str(json_data)

    def json(self):
        return self._json
