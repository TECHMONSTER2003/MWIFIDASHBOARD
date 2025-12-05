# 🔭 Network Monitoring Dashboard (Flask + Python)

A real-time, automated network infrastructure monitoring dashboard built using **Python, Flask, JavaScript, and SNMP**. Designed for NOC environments to visualize device health, trigger alerts, automate screenshots, export data, and provide voice notifications.

This project blends old-school network fundamentals with modern automation. Practical, fast, and built for engineers who like their dashboards loud when things break.

---

## ✨ Key Features

* ✅ Real-time device up/down status monitoring
* ✅ SNMP polling support
* ✅ Voice alerts using Text-to-Speech
* ✅ Automatic dashboard screenshots
* ✅ Timed PDF report generation
* ✅ Auto-login and session handling
* ✅ Export monitoring data to Excel
* ✅ Alert sounds on fault detection
* ✅ Multi-dashboard support
* ✅ Clean UI with dynamic tiles

---

## 🧠 System Architecture

```
User Browser  →  Flask Web Server  →  Python Monitor Engine
                               →  Rest API Integration with Dashboards
                               →  SNMP Devices
                               →  Web Dashboards
```

The browser handles visualization. Flask routes act as the brain. Python handles polling, validation, exports, alerts, and automation.

---

## 🛠️ Tech Stack

| Layer      | Technology            |
| ---------- | --------------------- |
| Backend    | Python, Flask         |
| Frontend   | HTML, CSS, JavaScript |
| Monitoring | SNMP (pysnmp)         |
| Audio      | pyttsx3 / GTTS        |
| Export     | pandas, openpyxl      |
| Reports    | PIL, PYPDF2, etc      |

---

## 📂 Project Structure

```
project/
│
├── app.py                 # Flask main server
├── monitor.py             # Core monitoring engine
├── snmp_poll.py           # SNMP polling module
├── static/
│   ├── css/
│   ├── js/
│   └── audio/
├── templates/
│   └── index.html
├── exports/
├── reports/
├── screenshots/
├── requirements.txt
└── README.md
```

---

## ⚙️ Installation

### 0. Making in Progress, other files are Loading......

### 1. Clone Repository

```
git clone https://github.com/TECHMONSTER2003/MWIFIDASHBOARD
```

### 2. Create Virtual Environment

```
python -m venv venv
source venv/bin/activate   # Linux/Mac
venv\Scripts\activate      # Windows
```

### 3. Install Dependencies

```
python prechecks.py
```

---

## 🚀 How to Run

```
python app.py
```

Open browser at:

```
http://127.0.0.1:5000
```

---

## 🔐 Environment Configuration

Create a `.env` file:

```
USERNAME=admin
PASSWORD=securepassword
SNMP_COMMUNITY=public
TARGET_IP=10.0.0.1
```

---

## 📊 Dashboard Capabilities

* Tile-based monitoring layout
* Auto-refresh every 30 seconds
* Status color indicators
* Fault sound alerts
* Voice announcements for failures
* PDF generation every 3 hours
* Automatic session recovery

---

## 📁 Automated Reports

| Type        | Location        |
| ----------- | --------------- |
| Json       | `/exports/`     |
| PDF         | `/reports/`     |

---

## 🧪 Sample API Output

```json
{
  "device": "Aruba Central",
  "AP": {"TOTAL": 112, "UP": 109, "DOWN": 3}
}
```

---

## 🛡️ Security Notes

* No credentials should be hardcoded
* Use environment variables
* SNMP v2c only for lab use
* HTTPS recommended in production

---

## 🧯 Common Issues

| Issue                 | Fix                     |
| --------------------- | ----------------------- |
| SNMP timeout          | Check community string  |
| Dashboard not loading | Verify Flask service    |
| Audio not playing     | Enable browser autoplay |


---

## 🗺️ Roadmap

* Authentication system
* Role-based user access
* Mobile responsive UI
* Cloud deployment
* AI-based anomaly detection

---

## 🤝 Contributing

1. Sorry folks, this is a personal Project, However, feel free to use the code available for Airwave, Aruba Central and Meraki to automate your own thing!
---

## 📜 License

This project is licensed under the **MIT License**.

---

## 👨‍💻 Author

**Vijayendiran A G**
Wireless Network Engineer | Automation Enthusiast | Python Developer

---

## ⭐ Final Words

This dashboard exists because staring at dead APs on 10 different portals is a terrible way to live. Automate the boring. Let machines do the babysitting.

If it blinks, beeps, talks back, and exports proof — it belongs in this project!!!!!
