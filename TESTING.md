# Runtime smoke test

Run from PowerShell in the repository folder:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\test-runtime.ps1
```

The script launches the application in Qt offscreen mode, redirects its application data to a temporary directory, verifies that the process remains active during the startup window, then terminates the test process and removes temporary data.

To test a packaged build:

```powershell
.\scripts\test-runtime.ps1 -ExecutablePath ".\dist\WEBTN Internet Monitor.exe"
```

This is a startup smoke test, not a substitute for manual checks of the visible interface, tray menu, notifications, network diagnostics, device discovery, Windows startup registration, or long-duration monitoring.
