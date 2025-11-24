# CUDA Checker

CLI utility that inspects your machine and reports the essentials for installing NVIDIA CUDA: OS details, GPU model, installed drivers/toolkits, and the highest CUDA release that is compatible with your current driver according to a local lookup table (`cuda_table.json`). The repo also includes a PyInstaller-friendly entry point so you can ship the checker as a portable Windows executable.

## Features

- Detects OS name/version, GPU vendor/model, driver version, and CUDA toolkit/runtime (via `nvcc` and `nvidia-smi`).
- Looks up the recommended CUDA toolkit version that best matches your current NVIDIA driver.
- Ships with an editable JSON database you can update as NVIDIA releases new toolkits.
- Supports both Python script usage and a single-file Windows `.exe` build (PyInstaller).

## Requirements

- Python 3.8+ (for `main.py` and `main_executable.py`).
- NVIDIA driver utilities available on `PATH` (`nvidia-smi`, optional `nvcc` if the CUDA toolkit is installed).
- `cuda_table.json` in the working directory (or bundled via PyInstaller) containing the CUDA ↔ driver compatibility data.

## Quick Start (Python Script)

```bash
git clone https://github.com/mahdimo81/CUDA-Checker
cd CUDA-Checker
python main.py
```

The script prints your system summary and waits for Enter before closing so you can read the output when launched from Explorer.

## Windows Executable

1. Install PyInstaller (once):
   ```bash
   pip install pyinstaller
   ```
2. Build the single-file executable:
   ```bash
   pyinstaller --onefile --add-data "cuda_table.json;." main_executable.py
   ```
   The `--add-data` flag keeps the JSON compatibility table alongside the binary when running as an `.exe`.
3. Run the generated `dist/main_executable.exe`.

## Updating the CUDA Table

- `cuda_table.json` stores an array under the `cuda_toolkits` key.
- Each entry needs:
  - `version`: friendly string, e.g. `"CUDA 12.6 GA"`.
  - `linux_min_driver` / `windows_min_driver`: minimum driver versions that support that toolkit (set `null` if unknown).
- Newer entries should appear first so the checker recommends the most recent compatible release.
- Source driver requirements from the official CUDA release notes:
  - https://docs.nvidia.com/cuda/cuda-toolkit-release-notes/index.html
  - https://developer.nvidia.com/cuda-toolkit-archive

## Sample Output

```
==============================================================================
💻  SYSTEM INFORMATION SUMMARY
==============================================================================
🖥️  Operating System : Windows 11
----------------------------------------------------------------------------
🎮 GPU Vendor        : NVIDIA
🔧 GPU Model         : GeForce RTX 4090
📦 Driver Version    : 552.44
----------------------------------------------------------------------------
🚀 CUDA Installed     : YES
📘 CUDA Version       : 12.6 (via nvcc)
----------------------------------------------------------------------------
✨ Suggested CUDA Version : CUDA 12.6 GA
----------------------------------------------------------------------------
CUDA  Table  : https://docs.nvidia.com/cuda/cuda-toolkit-release-notes/index.html
CUDA  Archive: https://developer.nvidia.com/cuda-toolkit-archive
cuDNN Archive: https://developer.nvidia.com/rdp/cudnn-archive
==============================================================================
```

## Troubleshooting

- **`⚠️ CUDA database (JSON) not found!`** – ensure `cuda_table.json` is next to the script or bundled with the executable.
- **No GPU detected** – verify `nvidia-smi` runs in your shell; update NVIDIA drivers if needed.
- **Suggested version says “add more records.”** – your driver is newer than the newest entry in `cuda_table.json`; add the new CUDA release info to the JSON.

## Contributing

Issues and pull requests to expand the compatibility table or improve detection logic are welcome. Describe your environment and include sample output when reporting bugs.

