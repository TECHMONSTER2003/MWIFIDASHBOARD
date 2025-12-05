import requests
import xml.etree.ElementTree as ET
import json

requests.packages.urllib3.disable_warnings()   # Ignore HTTPS warnings


def fetch_airwave_ap_status(username, password, hostname, output_file):

    login_url = f"https://{hostname}/LOGIN"
    ap_list_url = f"https://{hostname}/ap_list.xml"

    session = requests.Session()

    login_response = session.post(
        login_url,
        data={
            "destination": "/index.html",
            "credential_0": username,
            "credential_1": password
        },
        verify=False
    )

    if "x-biscotti" not in login_response.headers:
        print("Login failed. No token obtained.")
        return

    token = login_response.headers["x-biscotti"]

    headers = {
        "Content-Type": "application/xml",
        "X-BISCOTTI": token
    }

    ap_list_response = session.get(ap_list_url, headers=headers, verify=False)
    root = ET.fromstring(ap_list_response.content)

    devices = []

    
    for ap in root.findall(".//ap"):
        
        is_up_val = ap.find("is_up").text.lower() if ap.find("is_up") is not None else "false"
        planned_val = ap.find("planned_maintenance_mode").text.lower() if ap.find("planned_maintenance_mode") is not None else "false"
        model_val = ap.find("model").text.lower() if ap.find("model") is not None else "unknown"
        dev_type = ap.find("device_category").text if ap.find("device_category") is not None else "unknown"

        # Build JSON
        device_info = {
            "id": ap.get("id"),
            "controller_id": ap.find("controller_id").text if ap.find("controller_id") is not None else None,
            "device_category": dev_type,
            "firmware": ap.find("firmware").text if ap.find("firmware") is not None else None,
            "folder": ap.find("folder").text if ap.find("folder") is not None else None,
            "group": ap.find("group").text if ap.find("group") is not None else None,
            "is_remote_ap": ap.find("is_remote_ap").text if ap.find("is_remote_ap") is not None else None,
            "is_up": is_up_val,
            "lan_ip": ap.find("lan_ip").text if ap.find("lan_ip") is not None else None,
            "lan_mac": ap.find("lan_mac").text if ap.find("lan_mac") is not None else None,
            "last_contacted": ap.find("last_contacted").text if ap.find("last_contacted") is not None else None,
            "last_reboot": ap.find("last_reboot").text if ap.find("last_reboot") is not None else None,
            "mesh_mode": ap.find("mesh_mode").text if ap.find("mesh_mode") is not None else None,
            "mfgr": ap.find("mfgr").text if ap.find("mfgr") is not None else None,
            "model": ap.find("model").text if ap.find("model") is not None else None,
            "monitor_only": ap.find("monitor_only").text if ap.find("monitor_only") is not None else None,
            "name": ap.find("name").text if ap.find("name") is not None else None,
            "operating_mode": ap.find("operating_mode").text if ap.find("operating_mode") is not None else None,
            "planned_maintenance_mode": ap.find("planned_maintenance_mode").text if ap.find("planned_maintenance_mode") is not None else None,
            "reboot_count": ap.find("reboot_count").text if ap.find("reboot_count") is not None else None,
            "remote_lan_ip": ap.find("remote_lan_ip").text if ap.find("remote_lan_ip") is not None else None,
            "remote_outer_ip": ap.find("remote_outer_ip").text if ap.find("remote_outer_ip") is not None else None,
            "serial_number": ap.find("serial_number").text if ap.find("serial_number") is not None else None,
            "snmp_uptime": ap.find("snmp_uptime").text if ap.find("snmp_uptime") is not None else None,
            "ssid": [ssid.text for ssid in ap.findall(".//ssid")] if ap.findall(".//ssid") else [],
            "syscontact": ap.find("syscontact").text if ap.find("syscontact") is not None else None,
            "syslocation": ap.find("syslocation").text if ap.find("syslocation") is not None else None,
            "upstream_device_id": ap.find("upstream_device_id").text if ap.find("upstream_device_id") is not None else None,
            "upstream_port_index": ap.find("upstream_port_index").text if ap.find("upstream_port_index") is not None else None
        }

        devices.append(device_info)

    # Save JSON
    with open(output_file, "w") as file:
        json.dump(devices, file, indent=4)

    



