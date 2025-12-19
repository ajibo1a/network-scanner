import os
import platform
import subprocess
import json
from datetime import datetime

# Try to import the speedtest module
try:
    import speedtest
except ImportError:
    speedtest = None


RESULTS_FILE = "network_results.json"


def get_ssid():
    """
    Try to detect the current Wi-Fi SSID on Windows, macOS, or Linux.
    Returns a string like "MyWifi" or "Unknown".
    """
    system = platform.system().lower()

    try:
        if system == "windows":
            # Uses: netsh wlan show interfaces
            output = subprocess.check_output(
                ["netsh", "wlan", "show", "interfaces"],
                stderr=subprocess.DEVNULL,
                encoding="utf-8",
                errors="ignore"
            )
            for line in output.splitlines():
                # Line usually looks like: "    SSID                   : MyWifi"
                if "SSID" in line and "BSSID" not in line:
                    parts = line.split(":", 1)
                    if len(parts) == 2:
                        return parts[1].strip()

        elif system == "darwin":
            # macOS - use the airport command
            # You might need to adjust the path on some systems
            airport_path = "/System/Library/PrivateFrameworks/Apple80211.framework/Versions/Current/Resources/airport"
            output = subprocess.check_output(
                [airport_path, "-I"],
                stderr=subprocess.DEVNULL,
                encoding="utf-8",
                errors="ignore"
            )
            for line in output.splitlines():
                line = line.strip()
                if line.startswith("SSID:"):
                    return line.split(":", 1)[1].strip()

        elif system == "linux":
            # Try iwgetid first
            try:
                output = subprocess.check_output(
                    ["iwgetid", "-r"],
                    stderr=subprocess.DEVNULL,
                    encoding="utf-8",
                    errors="ignore"
                ).strip()
                if output:
                    return output
            except Exception:
                pass

            # Fallback to nmcli if iwgetid is not available
            try:
                output = subprocess.check_output(
                    ["nmcli", "-t", "-f", "active,ssid", "dev", "wifi"],
                    stderr=subprocess.DEVNULL,
                    encoding="utf-8",
                    errors="ignore"
                )
                for line in output.splitlines():
                    if line.startswith("yes:"):
                        return line.split(":", 1)[1].strip()
            except Exception:
                pass

    except Exception:
        pass

    return "Unknown"


def run_speed_test():
    """
    Runs a speed test using the speedtest module.
    Returns (download_mbps, upload_mbps, ping_ms) or None on failure.
    """
    if speedtest is None:
        print("The 'speedtest' Python module is not installed.")
        print("Install it with: pip install speedtest-cli")
        return None

    try:
        print("Finding best server...")
        st = speedtest.Speedtest()
        st.get_best_server()

        print("Running download test...")
        download_bps = st.download()

        print("Running upload test...")
        upload_bps = st.upload()

        ping_ms = st.results.ping

        download_mbps = download_bps / 1_000_000
        upload_mbps = upload_bps / 1_000_000

        return round(download_mbps, 2), round(upload_mbps, 2), round(ping_ms, 2)
    except Exception as e:
        print("Speed test failed:", e)
        return None


def load_results():
    """
    Load previous results from JSON file.
    Returns a list of result dictionaries.
    """
    if not os.path.exists(RESULTS_FILE):
        return []

    try:
        with open(RESULTS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, list):
                return data
            return []
    except Exception:
        return []


def save_results(results):
    """
    Save a list of result dictionaries to the JSON file.
    """
    try:
        with open(RESULTS_FILE, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=4)
    except Exception as e:
        print("Failed to save results:", e)


def run_full_test():
    """
    Runs the full test:
      - Get SSID
      - Run speed test
      - Show and store results
    """
    print("\nRunning network test...\n")

    ssid = get_ssid()
    print(f"Detected SSID: {ssid}")

    result = run_speed_test()
    if result is None:
        print("Could not complete speed test.")
        return

    download_mbps, upload_mbps, ping_ms = result

    print("\nTest Results:")
    print(f"  SSID: {ssid}")
    print(f"  Download: {download_mbps} Mbps")
    print(f"  Upload:   {upload_mbps} Mbps")
    print(f"  Ping:     {ping_ms} ms")

    # Create entry
    entry = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "ssid": ssid,
        "download_mbps": download_mbps,
        "upload_mbps": upload_mbps,
        "ping_ms": ping_ms
    }

    # Save entry
    results = load_results()
    results.append(entry)
    save_results(results)

    print("\nResult saved.\n")


def show_history():
    """
    Show all saved network test results.
    """
    results = load_results()
    if not results:
        print("\nNo saved results yet.\n")
        return

    print("\nSaved Network Test Results:\n")
    for i, entry in enumerate(results, start=1):
        print(f"Test {i}:")
        print(f"  Time:     {entry.get('timestamp', 'Unknown')}")
        print(f"  SSID:     {entry.get('ssid', 'Unknown')}")
        print(f"  Download: {entry.get('download_mbps', '?')} Mbps")
        print(f"  Upload:   {entry.get('upload_mbps', '?')} Mbps")
        print(f"  Ping:     {entry.get('ping_ms', '?')} ms")
        print()


def print_menu():
    print("Network Inspector")
    print("-----------------")
    print("1. Run new network test")
    print("2. View saved results")
    print("3. Exit")


def main():
    while True:
        print_menu()
        choice = input("Choose an option (1-3): ").strip()

        if choice == "1":
            run_full_test()
        elif choice == "2":
            show_history()
        elif choice == "3":
            print("Goodbye.")
            break
        else:
            print("Invalid choice. Please enter 1, 2, or 3.\n")


if __name__ == "__main__":
    main()
