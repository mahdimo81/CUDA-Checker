import platform
import subprocess
import json
import re
import os
import sys
  
# --------------------------
# Load CUDA compatibility DB
# --------------------------
def resource_path(relative_path):
    """
    Returns the absolute path to a resource, works for dev + PyInstaller EXE.
    """
    if hasattr(sys, '_MEIPASS'):
        # When running as .exe, files are unpacked to _MEIPASS
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)


def load_cuda_db(path="cuda_table.json"):
    # Use resource_path to find JSON whether running normally or as EXE
    json_path = resource_path(path)

    if not os.path.exists(json_path):
        print("⚠️ CUDA database (JSON) not found!")
        return []

    try:
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data.get("cuda_toolkits", [])
    except Exception as e:
        print(f"⚠️ Failed to load JSON: {e}")
        return []

# --------------------------
# OS Info
# --------------------------
def get_os_info():
    os_name = platform.system()
    os_version = platform.release()
    return os_name, os_version


# --------------------------
# Run CMD
# --------------------------
def run_cmd(cmd):
    try:
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                             text=True, shell=True)
        if res.returncode == 0:
            return res.stdout.strip()
        return None
    except:
        return None


# --------------------------
# Detect CUDA installation + version
# --------------------------
def get_cuda_version():
    # 1) Check nvcc (Toolkit)
    nvcc_out = run_cmd("nvcc --version")
    if nvcc_out:
        match = re.search(r"release (\d+\.\d+)", nvcc_out)
        if match:
            return {
                "installed": True,
                "method": "nvcc",
                "version": match.group(1)
            }

    # 2) Check nvidia-smi (Runtime CUDA)
    smi_out = run_cmd("nvidia-smi")
    if smi_out:
        match = re.search(r"CUDA Version:\s+(\d+\.\d+)", smi_out)
        if match:
            return {
                "installed": True,
                "method": "nvidia-smi",
                "version": match.group(1)
            }

    return {
        "installed": False,
        "method": None,
        "version": None
    }


# --------------------------
# GPU Detection
# --------------------------
def get_gpu_info():
    # NVIDIA
    nvidia_out = run_cmd("nvidia-smi --query-gpu=name,driver_version --format=csv,noheader")
    if nvidia_out:
        try:
            name, driver = [x.strip() for x in nvidia_out.split(",")]
            return {
                "gpu_vendor": "NVIDIA",
                "gpu_name": name,
                "driver_version": driver
            }
        except:
            pass

    os_name = platform.system()

    # Linux fallback
    if os_name == "Linux":
        lspci_out = run_cmd("lspci -mm | grep -i 'VGA\\|3D'")
        if lspci_out:
            return {
                "gpu_vendor": "Unknown",
                "gpu_name": lspci_out,
                "driver_version": "Unknown"
            }

    # Windows fallback
    if os_name == "Windows":
        win_out = run_cmd("wmic path win32_VideoController get Name,DriverVersion /format:list")
        if win_out:
            name_match = re.search(r"Name=(.*)", win_out)
            driver_match = re.search(r"DriverVersion=(.*)", win_out)
            return {
                "gpu_vendor": "Unknown",
                "gpu_name": name_match.group(1).strip() if name_match else "Unknown",
                "driver_version": driver_match.group(1).strip() if driver_match else "Unknown",
            }

    return {
        "gpu_vendor": "Unknown",
        "gpu_name": "Unknown",
        "driver_version": "Unknown"
    }


# --------------------------
# Compare driver version
# --------------------------
def parse_driver(v):
    if not v or v == "Unknown":
        return None
    nums = re.findall(r"\d+", v)
    return tuple(map(int, nums)) if nums else None


# --------------------------
# Determine best CUDA version from JSON
# --------------------------
def detect_best_cuda(driver_version, os_name, cuda_db):
    driver_tuple = parse_driver(driver_version)
    if not driver_tuple:
        return "Unknown (driver not detected)"

    driver_key = "linux_min_driver" if os_name == "Linux" else "windows_min_driver"

    compatible = []

    for item in cuda_db:
        min_driver = item.get(driver_key)
        if not min_driver:
            continue

        min_d = parse_driver(min_driver)

        if not min_d:
            continue

        if driver_tuple >= min_d:
            compatible.append(item)

    if compatible:
        return compatible[0]["version"]

    highest = max(
        [parse_driver(i.get(driver_key)) for i in cuda_db if i.get(driver_key)],
        default=None
    )

    if highest and driver_tuple > highest:
        return "Your driver is newer than the latest CUDA entry in your JSON. Add more records."

    return "No compatible CUDA version found"


# --------------------------
# Pretty Output
# --------------------------
def print_pretty(os_info, gpu_info, cuda_info, suggested_cuda):
    os_name, os_version = os_info

    print("\n" + "=" * 78)
    print("💻  SYSTEM INFORMATION SUMMARY".center(60))
    print("=" * 78)

    print(f"🖥️  Operating System : {os_name} {os_version}")
    print("-" * 78)

    print(f"🎮 GPU Vendor        : {gpu_info['gpu_vendor']}")
    print(f"🔧 GPU Model         : {gpu_info['gpu_name']}")
    print(f"📦 Driver Version    : {gpu_info['driver_version']}")
    print("-" * 78)

    if cuda_info["installed"]:
        print(f"🚀 CUDA Installed     : YES")
        print(f"📘 CUDA Version       : {cuda_info['version']} (via {cuda_info['method']})")
    else:
        print(f"🚫 CUDA Installed     : NO")
    print("-" * 78)

    print(f"✨ Suggested CUDA Version : {suggested_cuda}")
    print("-" * 78)
    print("CUDA  Table  : https://docs.nvidia.com/cuda/cuda-toolkit-release-notes/index.html")
    print("CUDA  Archive: https://developer.nvidia.com/cuda-toolkit-archive")
    
    print("cuDNN Archive: https://developer.nvidia.com/rdp/cudnn-archive")
    print("=" * 78 + "\n")


# --------------------------
# MAIN
# --------------------------
def main():
    cuda_db = load_cuda_db()
    os_info = get_os_info()
    gpu_info = get_gpu_info()
    cuda_info = get_cuda_version()

    suggested = detect_best_cuda(
        gpu_info["driver_version"],
        os_info[0],
        cuda_db
    )

    print_pretty(os_info, gpu_info, cuda_info, suggested)
    print(input("Press Enter to exit."))

if __name__ == "__main__":
    main()
