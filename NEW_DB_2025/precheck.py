import subprocess
import sys
import pyttsx3

engine = pyttsx3.init()

# --------------------
#  PING CHECKS
# --------------------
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


# --------------------
#  PACKAGE CHECKS
# --------------------
def ensure_package(package_name, import_name=None):
    """
    package_name  -> pip package name
    import_name   -> python import name (if different)
    """
    try:
        __import__(import_name or package_name)
        return True
    except ImportError:
        print(f"Missing package: {package_name}. Installing...")

        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package_name])
            __import__(import_name or package_name)
            print(f"Successfully installed {package_name}.")
            return True
        except Exception as e:
            print(f"Failed to install {package_name}: {e}")
            engine.say(f"Package {package_name} could not be installed.")
            engine.runAndWait()
            return False


# --------------------
#  MASTER PRECHECK
# --------------------
def network_and_library_precheck():
    lan_ip = ""
    gp_ip = "" #any vpn to be configured here

    lan_ok = ping_host(lan_ip)
    gp_ok = ping_host(gp_ip)

    if not lan_ok:
        engine.say("Warning. You are not connected to the office LAN.")
        engine.runAndWait()
        return False

    if not gp_ok:
        engine.say("Warning. Global Protect VPN is not connected.")
        engine.runAndWait()
        return False

    # ---------------------------
    # REQUIRED PACKAGES
    # ---------------------------
    required_packages = {
        "meraki": "meraki",
        "json": "json",
        "pycentral": "pycentral",
        "requests": "requests",
        "pandas": "pandas",
        "pyttsx3": "pyttsx3",
        "plyer": "plyer",
        "openpyxl": "openpyxl",
        "paramiko": "paramiko",
        "netmiko": "netmiko",
        "fabric": "fabric",
        "pysnmp": "pysnmp",
        "flask": "flask",
        "asyncio": "asyncio",
        "fpdf": "fpdf",
        "flask_login": "flask_login",
        "flask_wtf": "flask_wtf",
        "flask_bcrypt": "flask_bcrypt",
        "wtforms": "wtforms"
    }

    for pkg, imp in required_packages.items():
        if not ensure_package(pkg, imp):
            return False

    return True


# --------------------
# USAGE
# --------------------
if network_and_library_precheck():
    print("All prerequisites satisfied. Starting dashboard...")
else:
    print("Prechecks failed. Fix issues and run again.")
