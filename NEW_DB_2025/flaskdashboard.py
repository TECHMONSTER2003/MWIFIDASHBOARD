from flask import Flask, render_template_string, jsonify
import json
import Airwave
import Meraki_ssl
import Everest
import Ruckus
import ArubaCentral
import Cisco9800
import threading
import time
from collections import defaultdict
import subprocess

app = Flask(__name__)

dummy_data = {
    "Cisco (Air India)": {
        "AP": {"TOTAL": 0, "UP": 0, "DOWN": 0},
        "ISE": {"TOTAL": 0, "UP": 0, "DOWN": 0}
    },
    "Aruba Central (Air India)": {
        "AP": {"TOTAL": 0, "UP": 0, "DOWN": 0},
        "CPPM": {"TOTAL": 0, "UP": 0, "DOWN": 0}
    },
    "Aruba Central (Wipro)": {
        "AP": {"TOTAL": 0, "UP": 0, "DOWN": 0},
        "SW": {"TOTAL": 0, "UP": 0, "DOWN": 0},
        "CPPM": {"TOTAL": 0, "UP": 0, "DOWN": 0}
    },
    "Meraki (Shoppers' Stop)": {
        "AP": {"TOTAL": 0, "UP": 0, "DOWN": 0},
        "SW": {"TOTAL": 0, "UP": 0, "DOWN": 0}
    },
    "Ruckus (Shoppers' Stop)": {
        "AP": {"TOTAL": 0, "UP": 0, "DOWN": 0}
    },
    "Aruba Airwave (Sify)": {
        "AP": {"TOTAL": 0, "UP": 0, "DOWN": 0},
        "SW": {"TOTAL": 0, "UP": 0, "DOWN": 0},
        "CPPM": {"TOTAL": 0, "UP": 0, "DOWN": 0}
    },
    "Aruba Airwave (M-WiFi)": {
        "AP": {"TOTAL": 0, "UP": 0, "DOWN": 0},
        "SW": {"TOTAL": 0, "UP": 0, "DOWN": 0},
        "CPPM": {"TOTAL": 0, "UP": 0, "DOWN": 0}
    },
    "Everest (GFL)": {
        "AP": {"TOTAL": 0, "UP": 0, "DOWN": 0}
    },
    "Everest (Arcesium)": {
        "AP": {"TOTAL": 0, "UP": 0, "DOWN": 0}
    }
}

def ping_host(ip):
    try:
        result = subprocess.run(
            ["ping", "-n", "1", "-w", "1000", ip],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        return result.returncode == 0
    except:
        return False

def calculate_from_meraki_json(output_file,mode):

    # Load JSON from file
    with open(output_file, "r") as f:
        response = json.load(f)

    # Counters
    total_devices = 0
    status_counts = {'online': 0, 'offline': 0, 'dormant': 0}
    product_type_counts = defaultdict(int)

    ap_status_counts = {'online': 0, 'offline': 0, 'dormant': 0}
    switch_status_counts = {'online': 0, 'offline': 0, 'dormant': 0}

    # Process devices
    total_devices = len(response)

    for device in response:
        status = device.get('status', '').lower()
        product = device.get('productType', 'Unknown')

        # Generic status count
        if status in status_counts:
            status_counts[status] += 1

        # Product type count
        product_type_counts[product] += 1

        # AP and Switch logic
        lower_product = product.lower()

        if lower_product == "wireless":
            if status in ap_status_counts:
                ap_status_counts[status] += 1

        elif lower_product == "switch":
            if status in switch_status_counts:
                switch_status_counts[status] += 1

    # If a mode is requested, return ONLY that data
    if mode:
        mode = mode.upper()
        if mode == "AP":
            counts = ap_status_counts
        elif mode == "SW":
            counts = switch_status_counts
        else:
            raise ValueError("Mode must be 'AP' or 'SW'")

        total = counts['online'] + counts['offline'] + counts['dormant']
        up = counts['online']
        down = counts['offline'] + counts['dormant']

        return {
            "TOTAL": total,
            "UP": up,
            "DOWN": down
        }

def calculate_from_airwave_json(output_file, mode):
    with open(output_file, "r") as f:
        devices = json.load(f)

    ap_tot = ap_up = ap_down = 0
    sw_tot = sw_up = sw_down = 0
    cppm_tot = cppm_up = cppm_down = 0

    for d in devices:
        is_up_val = d.get("is_up", "false")
        planned_val = d.get("planned_maintenance_mode", "false")
        dev_type = d.get("device_category", "unknown")
        model = d.get("model", "unknown")

        up = (is_up_val == "true") or (planned_val == "true")

        # APs
        if dev_type in ["thin_ap", "controller"]:
            ap_tot += 1
            ap_up += up
            ap_down += not up

        # ClearPass
        elif dev_type == "other" and model == "ClearPass Policy Manager":
            cppm_tot += 1
            cppm_up += up
            cppm_down += not up

        # Switches
        elif dev_type in ["switch", "other"]:
            sw_tot += 1
            sw_up += up
            sw_down += not up

    if mode == "ap":
        return [ap_tot, ap_up, ap_down]
    elif mode == "sw":
        return [sw_tot, sw_up, sw_down]
    else:
        return [cppm_tot, cppm_up, cppm_down]

def get_central_summary(json_file):
    with open(json_file, "r") as f:
        data = json.load(f)
    aps = data.get("aps", [])
    total = len(aps)
    up = 0
    down = 0
    for ap in aps:
        status = str(ap.get("status", "")).strip().lower()
        if status == "up":
            up += 1
        else:
            down += 1
    return [total, up, down]

live_data = dummy_data.copy()   # start with dummy, real data comes later

def data_refresh_loop():
    global live_data
    while True:
        try:
            
            #SIFY AW
            print("Fetching latest Sify Airwave data...")
            aw_list = Airwave.fetch_airwave_ap_status(
                #pur cred Here
                "NEW_DB_2025\\raw_json\\SIFY_Airwave.json",
            )
            ap_stats = calculate_from_airwave_json("NEW_DB_2025\\raw_json\\SIFY_Airwave.json", mode="ap")
            sw_stats   = calculate_from_airwave_json("NEW_DB_2025\\raw_json\\SIFY_Airwave.json", mode="sw")
            cppm_stats = calculate_from_airwave_json("NEW_DB_2025\\raw_json\\SIFY_Airwave.json", mode="cppm")
            live_data["Aruba Airwave (Sify)"] = {
                "AP":   dict(zip(["TOTAL", "UP", "DOWN"], ap_stats)),
                "SW":   dict(zip(["TOTAL", "UP", "DOWN"], sw_stats)),
                "CPPM": dict(zip(["TOTAL", "UP", "DOWN"], cppm_stats))
            }

            #COMMONAIRWAVE 
            print("Fetching latest M-WiFi Airwave data...")
            aw_list = Airwave.fetch_airwave_ap_status(
                #put Cred Here
                "NEW_DB_2025\\raw_json\\COMM_Airwave.json",
            )
            ap_stats = calculate_from_airwave_json("NEW_DB_2025\\raw_json\\COMM_Airwave.json", mode="ap")
            sw_stats   = calculate_from_airwave_json("NEW_DB_2025\\raw_json\\COMM_Airwave.json", mode="sw")
            cppm_stats = calculate_from_airwave_json("NEW_DB_2025\\raw_json\\COMM_Airwave.json", mode="cppm")
            live_data["Aruba Airwave (M-WiFi)"] = {
                "AP":   dict(zip(["TOTAL", "UP", "DOWN"], ap_stats)),
                "SW":   dict(zip(["TOTAL", "UP", "DOWN"], sw_stats)),
                "CPPM": dict(zip(["TOTAL", "UP", "DOWN"], cppm_stats))
            }         

            #GFL EVEREST
            print("Fetching latest GFL EVEREST data...")
            #put cred in function Call
            result = Everest.get_everest_data("NEW_DB_2025\\raw_json\\GFL_Everest.json" , "https://mnsnoc.sify.net:9090/")
            live_data["Everest (GFL)"]["AP"] = {
                "TOTAL": result[0],
                "UP": result[1],
                "DOWN": result[2]
            }

            #ARCESIUM EVEREST
            print("Fetching latest ARCESIUM EVEREST data...")
            #put cred in function Call
            result = Everest.get_everest_data("NEW_DB_2025\\raw_json\\ARCESIUM_Everest.json" , "https://mnsnoc.sify.net:9090/")
            live_data["Everest (Arcesium)"]["AP"] = {
                "TOTAL": result[0],
                "UP": result[1],
                "DOWN": result[2]
            }

            #MERAKI
            print("Fetching Latest Meraki Data")
            result = Meraki_ssl.fetch_meraki_device_status(api_key="xx", output_json="NEW_DB_2025\\raw_json\\SSL_Meraki.json")              
            ap_stats = calculate_from_meraki_json("NEW_DB_2025\\raw_json\\SSL_Meraki.json", mode="AP")
            sw_stats = calculate_from_meraki_json("NEW_DB_2025\\raw_json\\SSL_Meraki.json", mode="SW")
            live_data["Meraki (Shoppers' Stop)"] = {
                "AP": ap_stats,
                "SW": sw_stats
            }

            #WIPRO ARUBA CENTRAL
            print("Fetching Latest WIPRO Aruba Central Data")
            result = ArubaCentral.fetch_aruba_devices("Wipro_Aruba_Central","NEW_DB_2025\\raw_json\\WIPRO_Aruba_Central.json")
            result = get_central_summary("NEW_DB_2025\\raw_json\\WIPRO_Aruba_Central.json")
            live_data["Aruba Central (Wipro)"]["AP"] = {
                "TOTAL": result[0],
                "UP": result[1],
                "DOWN": result[2]
            }
            #WIPRO_CPPM STATUS
            if (ping_host("langateway")):
                #CPPM STATUS
                cppm_ip = ["ip1", "ip2", "ip3"]  # put CPPM IPs here    
                total = len(cppm_ip)
                up = 0
                down = 0

                for ip in cppm_ip:
                    if ping_host(ip):
                        up += 1
                    else:
                        down += 1

                live_data["Aruba Central (Wipro)"]["CPPM"] = {
                    "TOTAL": total,
                    "UP": up,
                    "DOWN": down
                }
            else:
                print("LAN Unavailable for CPPM Stats")
                live_data["Aruba Central (Wipro)"]["CPPM"] = {
                    "TOTAL": 0,
                    "UP": 0,
                    "DOWN": 0
                }

            #AI ARUBA CENTRAL , CPPM, ISE, CISCO AP
            
            if(ping_host("WLC Gatewayip")):
                print("Fetching Latest AI Aruba Central Data")
                result = ArubaCentral.fetch_aruba_devices("AI_Aruba_Central","NEW_DB_2025\\raw_json\\AI_Aruba_Central.json")
                result = get_central_summary("NEW_DB_2025\\raw_json\\AI_Aruba_Central.json")
                live_data["Aruba Central (Air India)"]["AP"] = {
                    "TOTAL": result[0],
                    "UP": result[1],
                    "DOWN": result[2]
                }
                #CPPM STATUS
                print("Fetching Latest AI CPPM Data")
                cppm_ip = ["ips"]  # put CPPM IPs here
                total = len(cppm_ip)
                up = 0
                down = 0

                for ip in cppm_ip:
                    if ping_host(ip):
                        up += 1
                    else:
                        down += 1

                live_data["Aruba Central (Air India)"]["CPPM"] = {
                    "TOTAL": total,
                    "UP": up,
                    "DOWN": down
                }
 
                #CISCO AP STATUS
                print("Fetching Latest Cisco 9800 WLC AP Data via SNMP")
                cisco_ap_snmp = Cisco9800.get_snmpdata()
                if cisco_ap_snmp is not None:
                    cisco_ap_snmp = int(cisco_ap_snmp)
                    total_aps = 221  
                    up_aps = cisco_ap_snmp
                    down_aps = total_aps - up_aps

                    live_data["Cisco (Air India)"]["AP"] = {
                        "TOTAL": total_aps,
                        "UP": up_aps,
                        "DOWN": down_aps
                    }

                #ISE STATUS
                ise_ip = ["ip1", "ip2"]  # put ISE IPs here
                total = len(ise_ip)
                up = 0
                down = 0

                for ip in ise_ip:
                    if ping_host(ip):
                        up += 1
                    else:
                        down += 1

                live_data["Cisco (Air India)"]["ISE"] = {
                    "TOTAL": total,
                    "UP": up,
                    "DOWN": down
                }

            else:
                print("Aruba Central (Air India) is not reachable.")
                live_data["Aruba Central (Air India)"]["AP"] = {
                    "TOTAL": 0,
                    "UP": 0,
                    "DOWN": 0
                }
                live_data["Aruba Central (Air India)"]["CPPM"] = {
                    "TOTAL": 0,
                    "UP": 0,
                    "DOWN": 0
                } 
                live_data["Cisco (Air India)"]["AP"] = {
                    "TOTAL": 0,
                    "UP": 0,
                    "DOWN": 0
                }
                live_data["Cisco (Air India)"]["ISE"] = {
                    "TOTAL": 0,
                    "UP": 0,
                    "DOWN": 0
                }

            #RUCKUS
            print("Fetching Latest Ruckus Data")
            if (ping_host("221.135.104.1")):
                result = Ruckus.fetch_smartzone_ap_summary(
                    #put cred here in func call
                    output_json="NEW_DB_2025/raw_json/SSL_Ruckus.json"
                )
                if result is None:
                    print("Failed to fetch Ruckus data.")
                    live_data["Ruckus (Shoppers' Stop)"]["AP"] = {
                        "TOTAL": 0,
                        "UP": 0,
                        "DOWN": 0
                    }
                
                else:
                    live_data["Ruckus (Shoppers' Stop)"]["AP"] = {
                        "TOTAL": result[0],
                        "UP": result[1],
                        "DOWN": result[2]
                    }
            else:
                print("Ruckus SmartZone is not reachable.")
                live_data["Ruckus (Shoppers' Stop)"]["AP"] = {
                    "TOTAL": 0,
                    "UP": 0,
                    "DOWN": 0
                }

            print("status updated successfully waiting 5 minutes for next update...")
                        
        except Exception as e:
            print("Error refreshing data:", e)

        time.sleep(300)  # 300 seconds = 5 minutes

TILE_ORDER = [
    "Cisco (Air India)",
    "Aruba Central (Air India)",
    "Aruba Central (Wipro)",
    "Meraki (Shoppers' Stop)",
    "Ruckus (Shoppers' Stop)",
    "Aruba Airwave (Sify)",
    "Aruba Airwave (M-WiFi)",
    "Everest (GFL)",
    "Everest (Arcesium)"
]

HTML_TEMPLATE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>SIFY MWIFI</title>
  <meta http-equiv="refresh" content="20">
  <!-- Tailwind runtime (inline via CDN) -->
  <script src="https://cdn.tailwindcss.com"></script>

  <style>
    /* Small extra inline styling to keep cards consistent */
    .card { min-height: 140px; }
  </style>
</head>
<body class="bg-green-200 p-6 antialiased">
  <div class="max-w-6xl mx-auto">
    <header class="mb-4">
      <h1 class="text-2xl font-semibold">SIFY - MWIFI - DASHBOARD </h1>
      <p class="text-sm text-slate-600 mt-1">All Customer (AP / SW counts).</p>
    </header>

    <!-- Grid: 3 columns x 3 -->
    <main class="grid grid-cols-1 sm:grid-cols-3 gap-4">
      {% for key in tile_order %}
      {% set tile = data.get(key, {}) %}
      <div class="card p-4 rounded-2xl shadow-sm border bg-white hover:shadow-md transition cursor-pointer" data-key="{{ key|e }}">
        <div class="flex items-center justify-between">
          <h2 class="text-lg font-medium">{{ key }}</h2>
        </div>

        <div class="mt-3 space-y-2">
          {% if tile.AP is defined %}
          <div class="flex items-center justify-between">
            <div class="text-sm font-semibold">AP</div>
            <div class="text-sm">
              <span class="mr-2">T: <span class="font-medium">{{ tile.AP.TOTAL }}</span></span>
              <span class="mr-2">U: <span class="font-medium text-green-600">{{ tile.AP.UP }}</span></span>
              <span>D: <span class="font-medium text-rose-600">{{ tile.AP.DOWN }}</span></span>
            </div>
          </div>
          {% endif %}

          {% if tile.SW is defined %}
          <div class="flex items-center justify-between">
            <div class="text-sm font-semibold">SW</div>
            <div class="text-sm">
              <span class="mr-2">T: <span class="font-medium">{{ tile.SW.TOTAL }}</span></span>
              <span class="mr-2">U: <span class="font-medium text-green-600">{{ tile.SW.UP }}</span></span>
              <span>D: <span class="font-medium text-rose-600">{{ tile.SW.DOWN }}</span></span>
            </div>
          </div>
          {% endif %}

          <!-- If tile has other keys, render them generically -->
          {% for subk, subv in tile.items() if subk not in ['AP','SW'] %}
          <div class="flex items-center justify-between text-sm">
            <div class="font-semibold">{{ subk }}</div>
            <div>
              T: <span class="font-medium">{{ subv.TOTAL }}</span>
              U: <span class="font-medium text-green-600">{{ subv.UP }}</span>
              D: <span class="font-medium text-rose-600">{{ subv.DOWN }}</span>
            </div>
          </div>
          {% endfor %}
        </div>
      </div>
      {% endfor %}
    </main>

  </script>
</body>
</html>
"""

@app.route("/")
def index():
    json_text = json.dumps(live_data, indent=2)
    return render_template_string(HTML_TEMPLATE, data=live_data, tile_order=TILE_ORDER, json_text=json_text)


if __name__ == "__main__":
    t = threading.Thread(target=data_refresh_loop, daemon=True)
    t.start()
    app.run(debug=True, use_reloader = False, host="0.0.0.0", port=5000)
