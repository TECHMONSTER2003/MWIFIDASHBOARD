# everest_api.py

import requests
import json
import urllib3

# Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def get_everest_data(username, password,filelocation,url):

    baseurl=url
    auth_endpoint = f"{baseurl}ux/api-token-auth/"
    
    headers = {
        "Content-Type": "application/json"
    }

    payload = {
        "username": username,
        "password": password,
        "grant_type": "password"
    }

    # Authenticate
    response = requests.post(auth_endpoint, headers=headers, json=payload, verify=False)

    if response.status_code == 200:
        data = response.json()
        api_token = data.get("token")

        data_endpoint = (
            f"{baseurl}ux/common/cmdb/profile?"
            "page=1&items_per_page=1000&asset_type=it-asset&get_down_since=1"
        )

        headers = {
            "Content-Type": "application/json",
            "Authorization": api_token
        }

        response = requests.get(data_endpoint, headers=headers, verify=False)
        data = response.json()

        # Save raw JSON for reference
        with open(filelocation, "w") as file:
            json.dump(data, file, indent=4)

        total_access_points = 0
        up_access_points = 0
        not_up_access_points = 0

        devices = data.get("results", [])

        for device in devices:
            if isinstance(device, dict):
                if device.get("device_type") == "Access Points":
                    if device.get("is_enabled"):
                        total_access_points += 1

                        status = (
                            device.get("common_info", {})
                            .get("operational_status", {})
                            .get("name")
                        )

                        if status == "UP":
                            up_access_points += 1
                        else:
                            not_up_access_points += 1
            else:
                print(f"Unexpected data format: {device}")

        return [total_access_points, up_access_points, not_up_access_points]

    else:
        print(
            f"Failed to authenticate. Status code: {response.status_code}, "
            f"Error: {response.text}"
        )
        return [0, 0, 0]


