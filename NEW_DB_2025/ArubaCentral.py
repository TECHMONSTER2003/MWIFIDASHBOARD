import requests
import json
import os
import urllib3

# Disable SSL warnings (Aruba Central sometimes uses weird cert chains)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Hardcoded config file path
CONFIG_PATH = r"NEW_DB_2025\config\config.json"

def load_config():
    with open(CONFIG_PATH, "r") as f:
        return json.load(f)
def save_config(cfg):
    with open(CONFIG_PATH, "w") as f:
        json.dump(cfg, f, indent=2)


def refresh_aruba_token(base_url, client_id, client_secret, refresh_token, full_config):
    url = f"{base_url}/oauth2/token"

    payload = {
        "grant_type": "refresh_token",
        "client_id": client_id,
        "client_secret": client_secret,
        "refresh_token": refresh_token
    }

    response = requests.post(url, json=payload, verify=False)
    data = response.json()

    if "access_token" in data and "refresh_token" in data:
        new_access = data["access_token"]
        new_refresh = data["refresh_token"]

        print("New access token generated:", new_access)

        # Update JSON file
        full_config["Wipro_Aruba_Central"]["API_Token"] = new_access
        full_config["Wipro_Aruba_Central"]["Refresh_Token"] = new_refresh
        save_config(full_config)

        return new_access, new_refresh

    print("Token refresh failed:", data)
    return None, None

def fetch_aruba_devices(config_section_name, json_outfile):

    cfg = load_config()

    if config_section_name not in cfg:
        return {"error": "Config section not found in JSON"}

    section = cfg[config_section_name]

    base_url = section["Base_URL"]
    client_id = section["Client_ID"]
    client_secret = section["Client_Secret"]
    access_token = section["API_Token"]
    refresh_token = section["Refresh_Token"]

    # API Endpoint
    def api_call(token):
        url = f"{base_url}/monitoring/v2/aps?limit=600"
        headers = {"Authorization": f"Bearer {token}"}
        return requests.get(url, headers=headers, verify=False)

    # First API call
    response = api_call(access_token)
    #print(response.json())
    with open (json_outfile, 'w') as f:
        json.dump(response.json(),f,indent = 4) 
    # Token expired?
    if response.status_code in (401, 403):
        print("Access token expired → refreshing token...")

        new_access, new_refresh = refresh_aruba_token(
            base_url, client_id, client_secret, refresh_token, cfg
        )
        if not new_access:
            return {"error": "Could not refresh token"}
        # retry with new token
        response = api_call(new_access)
    # Return actual data
    try:
        return response.json()
    except Exception:
        return {"error": "Invalid JSON response from Aruba Central"}
