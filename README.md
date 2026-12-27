# WEBTN Internet Monitor

![CI](https://github.com/webtn-dev/WEBTN-Internet-Monitor/actions/workflows/validate.yml/badge.svg?branch=main)

**WEBTN Internet Monitor** is a lightweight Windows desktop utility for monitoring local network and internet connectivity, recording connection events, and discovering devices visible on the local network.

برنامج مجاني لمراقبة اتصال الإنترنت والشبكة المحلية على Windows 10 وWindows 11، مع تنبيهات وسجل محلي للأحداث.

## Features

- Continuous connectivity checks for the local gateway and external internet endpoints.
- Connection state and latency monitoring with a rolling latency graph.
- Desktop notifications and system-tray operation.
- Local event history stored as a CSV file.
- Local network device discovery with confidence indicators.
- Arabic, French, and English interface text.
- Optional launch with Windows and configurable monitoring interval.
- No account, cloud service, or telemetry collection is required by the application.

## Requirements

- Windows 10 or Windows 11.
- Python 3.11 or newer.
- Dependencies listed in [requirements.txt](./requirements.txt).

## Run from source

Open PowerShell in the repository directory:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python webtn_internet_monitor.py
```

If PowerShell blocks environment activation, run the application with the virtual environment interpreter directly:

```powershell
.\.venv\Scripts\python.exe webtn_internet_monitor.py
```

## Build the Windows executable

Run:

```text
build_exe.bat
```

The script installs the declared dependencies and builds a standalone executable with PyInstaller. The resulting file is:

```text
dist\WEBTN Internet Monitor.exe
```

You can also build manually:

```powershell
py -m PyInstaller --noconfirm --clean --onefile --windowed --icon icon.ico --add-data "icon.ico;." --name "WEBTN Internet Monitor" webtn_internet_monitor.py
```

## Local data and privacy

The application stores its connection history locally:

```text
%LOCALAPPDATA%\WEBTN\InternetMonitor\connection_log.csv
```

The application does not require an account. Network checks and device discovery operate from the user's computer. Device discovery can identify devices visible to the local network, but names and confidence values depend on router responses and operating-system facilities.

Do not publish exported logs without reviewing them first. They may contain local IP addresses, device names, and timestamps.

## Validation

GitHub Actions validates Python syntax and checks that the declared dependencies can be installed. This automated check is not a substitute for testing the graphical application on a real Windows desktop.

Run a local syntax check:

```powershell
py -m compileall -q webtn_internet_monitor.py
```

## Troubleshooting

- **No gateway detected:** confirm that Windows has an active network connection and a default gateway.
- **Gateway responds but internet does not:** check the router, ISP connection, DNS, and external endpoint availability.
- **Device names are missing:** some devices and routers do not expose hostnames; this does not necessarily indicate a scan failure.
- **Executable is blocked:** download or build the program only from a source you trust. Windows SmartScreen may warn about unsigned executables.

## Project information

- Project: [WEBTN-Internet-Monitor](https://github.com/webtn-dev/WEBTN-Internet-Monitor)
- Forum: https://webtn.ahlamontada.com/
- Maintainer attribution: **Mr Google**
- Version declared in the application: **2.1**

See [RIGHTS.md](./RIGHTS.md) for the project code terms.
