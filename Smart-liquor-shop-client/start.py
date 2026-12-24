import subprocess
import sys
import requests
from config import API_BASE_URL


def ensure_requests():
    try:
        import requests
    except ImportError:
        print("📦 'requests' not found. Installing...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "requests"])
        print("✅ requests installed")


def check_python():
    print("🔍 Checking Python...")
    print("Python version:", sys.version)


def install_requirements():
    print("📦 Installing requirements...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Requirements installed")
    except Exception as e:
        print("❌ Failed to install requirements:", e)


# 🔥 UPDATED API CHECK
def check_api():
    print("🌐 Checking API connection...")

    try:
        url = f"{API_BASE_URL}/api/bills/1"
        print(f"[CHECK] {url}")

        response = requests.get(url, timeout=3)

        print("✅ API reachable:", response.status_code)
        return True

    except Exception as e:
        print("❌ API not reachable:", e)
        print("⚠️ App will NOT start until backend is available")
        return False


def start_app():
    print("🚀 Starting application...\n")
    subprocess.call([sys.executable, "app.py"])


if __name__ == "__main__":
    print("==== Smart Liquor Client Startup ====\n")

    check_python()
    ensure_requests()
    install_requirements()

    if not check_api():
        print("\n❌ Startup aborted due to API failure")
        input("Press ENTER to exit...")
        sys.exit(1)

    input("\nPress ENTER to start app...")

    start_app()