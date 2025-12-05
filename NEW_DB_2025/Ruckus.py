import requests
import json

# Disable SSL warnings for self-signed certs
requests.packages.urllib3.disable_warnings()

def fetch_smartzone_ap_summary(base_url, username, password, output_json):
    session = requests.Session()
    session.verify = False

    # URLs
    ap_list_url = f"{base_url}/aps"
    ap_summary_url = f"{base_url}/aps/{{mac}}/operational/summary"
    login_url = f"{base_url}/session"

    # ----- LOGIN -----
    #print("Logging in to SmartZone...")
    payload = {"username": username, "password": password}
    resp = session.post(login_url, json=payload)

    if resp.status_code != 200:
        raise Exception(f"Login failed: {resp.text}")

    #print("Login successful.")

    # ----- FETCH AP LIST -----
    #print("Fetching AP list...")
    resp = session.get(ap_list_url, params={"listSize": "500"})
    resp.raise_for_status()

    data = resp.json()
    macs = [ap["mac"] for ap in data.get("list", [])]
    #print(f"Found {len(macs)} APs.")

    # ----- FETCH EACH AP STATUS -----
    results = []

    for mac in macs:
        url = ap_summary_url.format(mac=mac)
        r = session.get(url)

        if r.status_code != 200:
            print(f"Error fetching AP {mac}: {r.status_code}")
            continue

        summary = r.json()

        results.append({
            "mac": mac,
            "name": summary.get("name", mac),
            "connectionState": summary.get("connectionState", "Unknown").lower()
        })

    # ----- SAVE TO JSON -----
    with open(output_json, "w") as f:
        json.dump(results, f, indent=4)

    print(f"Saved AP summary to: {output_json}")

    # ----- FINAL SUMMARY -----
    total = len(results)
    up = sum(1 for ap in results if ap["connectionState"] == "connect")
    down = sum(1 for ap in results if ap["connectionState"] != "connect")
    summary_list = [total, up, down]
    return summary_list
