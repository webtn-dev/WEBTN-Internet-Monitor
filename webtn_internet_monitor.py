# WEBTN Internet Monitor
# Copyright (c) 2026 Mr Google
# Free to use, modify and redistribute with attribution retained.
# Built for Windows 10/11. UI: French (default), Arabic, English.

import sys
import os
import re
import csv
import time
import socket
import subprocess
import concurrent.futures
import ipaddress
import json
from pathlib import Path
from datetime import datetime

from PySide6.QtCore import Qt, QThread, Signal, QTimer, QSettings, QLockFile
from PySide6.QtGui import QIcon, QAction, QFont, QPainter, QPen, QColor, QPainterPath
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QFrame, QListWidget, QListWidgetItem, QSystemTrayIcon,
    QMenu, QMessageBox, QComboBox, QProgressBar, QFileDialog, QTabWidget, QTableWidget, QTableWidgetItem, QInputDialog, QHeaderView, QCheckBox, QSpinBox, QGroupBox, QFormLayout
)

APP_NAME = "WEBTN Internet Monitor"
ORG_NAME = "WEBTN"
BASE_DIR = Path(os.getenv("LOCALAPPDATA", str(Path.home()))) / "WEBTN" / "InternetMonitor"
LOG_FILE = BASE_DIR / "connection_log.csv"
BASE_DIR.mkdir(parents=True, exist_ok=True)

LANG = "fr"
TEXTS = {'إيقاف المراقبة': ('Arrêter la surveillance', 'Stop monitoring'), 'استئناف المراقبة': ('Reprendre la surveillance', 'Resume monitoring'), 'لا يوجد اتصال شبكي محلي': ('Aucune connexion réseau locale', 'No local network connection'), 'تعذر تحديد عنوان الراوتر': ('Adresse du routeur introuvable', 'Router address not found'), 'الشبكة المحلية متاحة جزئياً لكن الراوتر لا يستجيب': ('Réseau local partiel, le routeur ne répond pas', 'Partial local network, router not responding'), 'الراوتر متاح لكن الإنترنت لا يستجيب': ('Routeur joignable, Internet ne répond pas', 'Router reachable, Internet not responding'), 'اتصال الإنترنت يعمل': ('La connexion Internet fonctionne', 'Internet connection is working'), 'غير معروف': ('Inconnu', 'Unknown'), 'غير متاح': ('Indisponible', 'Unavailable'), 'مراقبة ذكية لاتصال الإنترنت على جهازك': ('Surveillance de votre connexion Internet', 'Monitoring your Internet connection'), 'جارٍ الفحص…': ('Vérification…', 'Checking…'), 'حالة الاتصال': ('État de la connexion', 'Connection status'), 'جارٍ الفحص': ('Vérification', 'Checking'), 'زمن الاستجابة': ('Latence', 'Latency'), 'عنوان الراوتر': ('Adresse du routeur', 'Router address'), 'عنوان الجهاز': ('Adresse de cet appareil', "This device's address"), 'عدد الانقطاعات': ('Coupures', 'Outages'), 'مدة الانقطاع الحالية': ('Durée de la coupure', 'Current outage'), 'نسبة التوفر': ('Disponibilité', 'Availability'), 'متوسط الاستجابة': ('Latence moyenne', 'Average latency'), 'مسح السجل': ('Effacer le journal', 'Clear log'), 'سجل أحداث الاتصال': ('Journal des événements', 'Event log'), 'الإعدادات': ('Paramètres', 'Settings'), ' ثانية': (' s', ' s'), 'إظهار إشعارات سطح المكتب': ('Afficher les notifications', 'Show desktop notifications'), 'تشغيل تلقائي مع Windows': ('Démarrer avec Windows', 'Start with Windows'), 'فترة الفحص:': ('Intervalle :', 'Check interval:'), 'اللغة:': ('Langue :', 'Language:'), 'نسخة مجانية • لا تجمع بياناتك • سجل الأحداث محفوظ محلياً على جهازك': ('Gratuit • Aucune collecte de données • Journal enregistré localement', 'Free • No data collection • Log stored locally'), 'فحص الآن': ('Analyser maintenant', 'Scan now'), 'اسم الشبكة': ('Nom réseau', 'Hostname'), 'الاسم المخصص': ('Nom personnalisé', 'Custom name'), 'الموثوقية': ('Fiabilité', 'Confidence'), 'أول ظهور': ('Première détection', 'First seen'), 'آخر ظهور': ('Dernière détection', 'Last seen'), 'المراقبة': ('Surveillance', 'Monitor'), 'الأجهزة': ('Appareils', 'Devices'), 'الأجهزة المكتشفة': ('Appareils détectés', 'Devices found'), 'تعذر تحديد الشبكة النشطة': ('Réseau actif introuvable', 'Active network not found'), 'مؤكد (Ping)': ('Confirmé (Ping)', 'Confirmed (Ping)'), 'مرجّح (ARP)': ('Probable (ARP)', 'Likely (ARP)'), 'فشل الفحص': ("Échec de l'analyse", 'Scan failed'), 'جهاز جديد': ('Nouvel appareil', 'New device'), 'الاسم المخصص:': ('Nom personnalisé :', 'Custom name:'), 'فتح البرنامج': ('Ouvrir', 'Open'), 'إيقاف / استئناف المراقبة': ('Arrêter / reprendre', 'Stop / resume'), 'إنهاء البرنامج': ('Quitter', 'Exit'), 'احتمال ضعف الاتصال…': ('Connexion instable ?', 'Connection unstable?'), 'جارٍ التحقق': ('Vérification en cours', 'Verifying'), 'متصل بالإنترنت': ('Connecté', 'Connected'), 'عاد اتصال الإنترنت بنجاح': ('La connexion est rétablie', 'Connection restored'), 'الشبكة غير متصلة': ('Réseau déconnecté', 'Network disconnected'), 'لا يوجد اتصال شبكي على الجهاز': ("Cet appareil n'a pas de réseau", 'This device has no network'), 'مشكلة في الراوتر': ('Problème de routeur', 'Router problem'), 'تعذر الوصول إلى الراوتر والإنترنت': ('Routeur et Internet injoignables', 'Router and Internet unreachable'), 'انقطاع الإنترنت': ('Internet coupé', 'Internet down'), 'تعذر تحديد الراوتر': ('Routeur introuvable', 'Router not found'), 'تعذر تحديد البوابة الافتراضية': ('Passerelle par défaut introuvable', 'Default gateway not found'), 'حالة غير معروفة': ('État inconnu', 'Unknown state'), 'انقطاع': ('Coupure', 'Outage'), 'انقطاع الاتصال': ('Connexion perdue', 'Connection lost'), 'عودة الاتصال': ('Rétablissement', 'Reconnected'), 'عاد الإنترنت بعد': ('Internet rétabli après', 'Internet back after'), 'عاد الإنترنت': ('Internet rétabli', 'Internet is back'), 'مدة الانقطاع': ('Durée de la coupure', 'Outage duration'), 'متصل': ('Connecté', 'Connected'), 'الاتصال يعمل بصورة طبيعية': ('La connexion fonctionne normalement', 'The connection is working normally'), 'التاريخ والوقت': ('Date et heure', 'Date and time'), 'الحدث': ('Événement', 'Event'), 'التفاصيل': ('Détails', 'Details'), 'البرنامج ما زال يعمل في الخلفية.': ('Le programme reste actif en arrière-plan.', 'Still running in the background.'), 'البرنامج يعمل بالفعل، ابحث عنه قرب الساعة.': ("Déjà ouvert : voir près de l'horloge.", 'Already running: look near the clock.')}

def tr(text):
    if LANG == "ar" or text not in TEXTS:
        return text
    return TEXTS[text][0 if LANG == "fr" else 1]

def retr(text):
    for key, values in TEXTS.items():
        if text == key or text in values:
            return tr(key)
    return text

STYLE = """
QWidget { background:#0f172a; color:#e2e8f0; font-family:'Segoe UI','Tahoma'; font-size:10pt; }
QLabel, QCheckBox { background:transparent; }
QFrame#top, QFrame#card { background:#1e293b; border:1px solid #334155; border-radius:12px; }
QLabel#brand { font-size:18pt; font-weight:700; }
QLabel#sub, QLabel#muted { color:#94a3b8; }
QLabel#value { font-size:15pt; font-weight:700; }
QPushButton { background:#2563eb; color:white; border:0; border-radius:8px; padding:9px 18px; }
QPushButton:hover { background:#1d4ed8; }
QPushButton#secondary { background:#334155; }
QPushButton:disabled { background:#475569; color:#94a3b8; }
QListWidget, QTableWidget, QGroupBox, QComboBox, QSpinBox, QMenu, QComboBox QAbstractItemView { background:#1e293b; color:#e2e8f0; border:1px solid #334155; border-radius:8px; padding:4px; selection-background-color:#2563eb; }
QGroupBox { margin-top:18px; padding-top:14px; }
QGroupBox::title { subcontrol-origin:margin; left:12px; }
QHeaderView::section { background:#334155; border:0; padding:6px; }
QTabWidget::pane { border:0; }
QTabBar::tab { background:transparent; border:0; padding:9px 22px; color:#94a3b8; }
QTabBar::tab:selected { color:white; border-bottom:2px solid #3b82f6; }
"""

class LatencyChart(QWidget):
    def __init__(self):
        super().__init__()
        self.values = []
        self.setMinimumHeight(130)

    def add(self, value):
        self.values = (self.values + [value])[-60:]
        self.update()

    def paintEvent(self, _event):
        p = QPainter(self)
        w, h = self.width(), self.height()
        p.fillRect(self.rect(), QColor("#1e293b"))
        grades = {"ممتاز": "#22c55e", "مقبول": "#eab308", "بطيء": "#f97316", "مقطوع": "#ef4444"}

        def grade(v):
            return "مقطوع" if v is None else "ممتاز" if v < 80 else "مقبول" if v < 200 else "بطيء"

        now = grade(self.values[-1]) if self.values else None
        p.setPen(QColor(grades.get(now, "#94a3b8")))
        p.drawText(12, 22, tr("جودة الاتصال الآن") + ": " + (tr(now) if now else "—"))
        for i, (name, color) in enumerate(grades.items()):
            x = 12 + i * 130
            p.fillRect(x, h - 18, 10, 10, QColor(color))
            p.setPen(QColor("#cbd5e1"))
            p.drawText(x + 16, h - 8, tr(name))
        step, base = (w - 24) / 60, h - 28
        for i, v in enumerate(self.values):
            name = grade(v)
            share = {"ممتاز": 1.0, "مقبول": 0.7, "بطيء": 0.45, "مقطوع": 0.2}[name]
            height = int((base - 34) * share)
            p.fillRect(int(12 + i * step), base - height, max(2, int(step) - 3), height, QColor(grades[name]))

TEXTS.update({'جارٍ فحص الشبكة، يرجى الانتظار…': ('Analyse du réseau, patientez…', 'Scanning the network, please wait…'), 'ممتاز': ('Excellente', 'Excellent'), 'مقبول': ('Correcte', 'Fair'), 'بطيء': ('Lente', 'Slow'), 'مقطوع': ('Coupée', 'Offline'), 'جودة الاتصال الآن': ('Qualité actuelle', 'Current quality'), 'تصدير السجل': ('Exporter le journal', 'Export log'), 'كل شيء يعمل بشكل جيد': ('Tout fonctionne', 'Everything is working'), 'لا حاجة إلى أي إجراء.': ('Aucune action nécessaire.', 'No action needed.'), 'السبب المحتمل: الحاسوب غير متصل بالشبكة': ("Cause probable : ce PC n'est pas connecté au réseau", 'Likely cause: this PC is not connected to the network'), 'تحقق من Wi-Fi أو من كابل الشبكة، ثم من وضع الطيران.': ('Vérifiez le Wi-Fi ou le câble, puis le mode avion.', 'Check Wi-Fi or the cable, then airplane mode.'), 'السبب المحتمل: الراوتر لا يستجيب': ('Cause probable : le routeur ne répond pas', 'Likely cause: the router is not responding'), 'تأكد من أن الراوتر يعمل، وأعد تشغيله بعد فصله 30 ثانية.': ('Vérifiez que le routeur est allumé, débranchez-le 30 secondes.', 'Check the router is on; unplug it for 30 seconds.'), 'السبب المحتمل: العطل من جهة خط الإنترنت أو المزود': ("Cause probable : la ligne ou le fournisseur d'accès", 'Likely cause: the line or your provider'), 'افحص أضواء الراوتر وكابل الخط، وإن استمر العطل اتصل بالمزود.': ('Vérifiez les voyants et le câble, sinon appelez le fournisseur.', 'Check router lights and cable, otherwise call your provider.'), 'تعذر تحديد السبب': ('Cause indéterminée', 'Cause unknown'), 'أعد الاتصال بالشبكة وانتظر الفحص التالي.': ('Reconnectez-vous au réseau et attendez le prochain test.', 'Reconnect to the network and wait for the next check.')})
DIAGNOSIS = {'online': ('كل شيء يعمل بشكل جيد', 'لا حاجة إلى أي إجراء.'), 'disconnected': ('السبب المحتمل: الحاسوب غير متصل بالشبكة', 'تحقق من Wi-Fi أو من كابل الشبكة، ثم من وضع الطيران.'), 'router': ('السبب المحتمل: الراوتر لا يستجيب', 'تأكد من أن الراوتر يعمل، وأعد تشغيله بعد فصله 30 ثانية.'), 'internet': ('السبب المحتمل: العطل من جهة خط الإنترنت أو المزود', 'افحص أضواء الراوتر وكابل الخط، وإن استمر العطل اتصل بالمزود.'), 'router_unknown': ('تعذر تحديد السبب', 'أعد الاتصال بالشبكة وانتظر الفحص التالي.')}

def translate_phrase(text):
    whole = retr(text)
    if whole != text:
        return whole
    for key, values in sorted(TEXTS.items(), key=lambda kv: -len(kv[0])):
        for known in (key, *values):
            if text.startswith((known + " ", known + ":")):
                rest = text[len(known):].replace(" ثانية", " s")
                return tr(key) + rest
    return text

def translate_line(line):
    when, _, rest = line.partition("  |  ")
    kind, sep, message = rest.partition("  —  ")
    if not sep:
        return line
    return f"{when}  |  {translate_phrase(kind)}  —  {translate_phrase(message)}"

AUTHOR = "Mr Google | REZGUI A"
VERSION = "2.1"
SITEWEB = "webtn.ahlamontada.com"
CONTACT = "mailwebtn@gmail.com"

TEXTS.update({
    "حول البرنامج": ("À propos", "About"),
    "المطور": ("Développeur", "Developer"),
    "الإصدار": ("Version", "Version"),
    "الموقع": ("Site web", "Website"),
    "البريد الإلكتروني": ("E-mail", "Email"),
    "برنامج مجاني لمراقبة الإنترنت وأجهزة الشبكة. يمكن تعديله ونشره مع ذكر اسم المطور.": (
        "Logiciel gratuit de surveillance d'Internet et du réseau. Modification et partage autorisés en citant le développeur.",
        "Free Internet and network monitor. You may modify and share it if you credit the developer."),
})

def stamp():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("1.1.1.1", 80))
        return s.getsockname()[0]
    except OSError:
        return ""
    finally:
        s.close()

NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
DEVICES_FILE = BASE_DIR / "devices.json"

def powershell(script):
    try:
        return subprocess.check_output(
            ["powershell", "-NoProfile", "-NonInteractive", "-Command", script],
            text=True, errors="ignore", timeout=8, stdin=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL, creationflags=NO_WINDOW)
    except (OSError, subprocess.SubprocessError):
        return ""

def get_network():
    out = powershell(
        "$r=Get-NetRoute -DestinationPrefix '0.0.0.0/0' -EA 0|?{$_.NextHop -ne '0.0.0.0'}|"
        "sort {$_.RouteMetric+$_.InterfaceMetric}|select -first 1;"
        "if($r){$a=Get-NetIPAddress -InterfaceIndex $r.InterfaceIndex -AddressFamily IPv4|select -first 1;"
        "\"$($r.NextHop) $($a.IPAddress) $($a.PrefixLength) $($r.InterfaceIndex)\"}").split()
    try:
        return str(ipaddress.ip_address(out[0])), str(ipaddress.ip_address(out[1])), int(out[2]), int(out[3])
    except (IndexError, ValueError):
        return "", "", 24, 0

def ping_host(host, timeout_ms=700):
    if not host:
        return False
    try:
        result = subprocess.run(
            ["ping", "-n", "1", "-w", str(timeout_ms), host],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            timeout=1.5, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)
        )
        return result.returncode == 0 and b"TTL=" in result.stdout.upper()
    except Exception:
        return False

def tcp_probe(host, port=443, timeout=0.8):
    start = time.perf_counter()
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True, round((time.perf_counter() - start) * 1000)
    except OSError:
        return False, None

class ScanWorker(QThread):
    done = Signal(list, str)
    progress = Signal(int)

    def __init__(self):
        super().__init__()
        self._running = True

    def stop(self):
        self._running = False

    def run(self):
        try:
            gateway, ip, prefix, index = get_network()
            if not ip:
                self.done.emit([], tr("تعذر تحديد الشبكة النشطة"))
                return
            net = ipaddress.ip_network(f"{ip}/{max(prefix, 24)}", strict=False)

            def probe(host):
                return host if self._running and ping_host(host, 500) else None

            hosts = [str(h) for h in net.hosts()]
            replied = set()
            with concurrent.futures.ThreadPoolExecutor(max_workers=32) as pool:
                for count, host in enumerate(pool.map(probe, hosts), 1):
                    replied.add(host)
                    self.progress.emit(count * 100 // len(hosts))
            if not self._running:
                return
            rows = powershell(
                f"Get-NetNeighbor -InterfaceIndex {index} -AddressFamily IPv4 -EA 0|"
                "%{\"$($_.IPAddress) $($_.LinkLayerAddress) $($_.State)\"}")
            found = {}
            for line in rows.splitlines():
                parts = line.split()
                if len(parts) != 3:
                    continue
                host, mac, state = parts
                mac = mac.upper().replace(":", "-")
                address = ipaddress.ip_address(host)
                if address not in net or address in (net.network_address, net.broadcast_address):
                    continue
                if (not re.fullmatch(r"(?:[0-9A-F]{2}-){5}[0-9A-F]{2}", mac)
                        or mac == "00-00-00-00-00-00" or int(mac[:2], 16) & 1):
                    continue
                if host in replied:
                    found[host] = (mac, tr("مؤكد (Ping)"))
                elif state == "Reachable":
                    found[host] = (mac, tr("مرجّح (ARP)"))
            devices = []
            for host in sorted(found, key=ipaddress.ip_address):
                if not self._running:
                    return
                try:
                    name = socket.gethostbyaddr(host)[0]
                except OSError:
                    name = ""
                devices.append((host, found[host][0], name, found[host][1]))
            self.done.emit(devices, f'{tr("الأجهزة المكتشفة")}: {len(devices)} • {stamp()}')
        except Exception as error:
            self.done.emit([], f'{tr("فشل الفحص")}: {error}')

class MonitorWorker(QThread):
    result = Signal(dict)

    def __init__(self, interval=5):
        super().__init__()
        self.interval = max(3, int(interval))
        self._running = True

    def stop(self):
        self._running = False

    def run(self):
        network, checked = ("", "", 24, 0), 0.0
        while self._running:
            cycle_start = time.monotonic()
            if not network[0] or cycle_start - checked > 30:
                network, checked = get_network(), cycle_start
            gateway = network[0]
            local_ip = get_local_ip()

            with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
                f_router = pool.submit(ping_host, gateway)
                f_a = pool.submit(tcp_probe, "1.1.1.1")
                f_b = pool.submit(tcp_probe, "8.8.8.8")
                router_ok = f_router.result()
                a_ok, a_ms = f_a.result()
                b_ok, b_ms = f_b.result()

            internet_ok = a_ok or b_ok
            latencies = [x for x in (a_ms if a_ok else None, b_ms if b_ok else None) if x is not None]
            latency = min(latencies) if latencies else None

            if not local_ip:
                state = "disconnected"
                detail = tr("لا يوجد اتصال شبكي محلي")
            elif not gateway and not internet_ok:
                state = "router_unknown"
                detail = tr("تعذر تحديد عنوان الراوتر")
            elif not router_ok and not internet_ok:
                state = "router"
                detail = tr("الشبكة المحلية متاحة جزئياً لكن الراوتر لا يستجيب")
            elif not internet_ok:
                state = "internet"
                detail = tr("الراوتر متاح لكن الإنترنت لا يستجيب")
            else:
                state = "online"
                detail = tr("اتصال الإنترنت يعمل")

            self.result.emit({
                "time": stamp(), "state": state, "detail": detail,
                "gateway": gateway or tr("غير معروف"), "local_ip": local_ip or tr("غير متاح"),
                "router_ok": router_ok, "internet_ok": internet_ok,
                "latency": latency
            })

            elapsed = time.monotonic() - cycle_start
            remaining = max(0.1, self.interval - elapsed)
            end = time.monotonic() + remaining
            while self._running and time.monotonic() < end:
                self.msleep(100)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.settings = QSettings(ORG_NAME, "InternetMonitor")
        self.worker = None
        self.last_state = None
        self.pending_state = None
        self.pending_count = 0
        self.outage_started = None
        self.outage_count = 0
        self.total_outage_seconds = 0
        self.last_latency = None
        self.samples = self.good = 0
        self.interval = int(self.settings.value("interval", 5))
        self.start_with_windows = self.settings.value("startup", True, type=bool)
        self.notifications = self.settings.value("notifications", True, type=bool)
        self._build_ui()
        self._build_devices()
        self._build_tray()
        icon_file = Path(getattr(sys, "_MEIPASS", Path(__file__).parent)) / "icon.ico"
        if icon_file.exists():
            self.setWindowIcon(QIcon(str(icon_file)))
            self.tray.setIcon(QIcon(str(icon_file)))
        self._load_log()
        self._set_startup(self.start_with_windows)
        self.start_monitoring()

    def _build_ui(self):
        self.setWindowTitle(APP_NAME)
        self.setMinimumSize(760, 600)
        area = QApplication.primaryScreen().availableGeometry()
        self.setFixedSize(min(1000, area.width()), min(780, area.height() - 40))
        self.setLayoutDirection(Qt.RightToLeft if LANG == "ar" else Qt.LeftToRight)
        self.setStyleSheet(STYLE)
        central = QWidget()
        self.setCentralWidget(central)
        main = QVBoxLayout(central)
        main.setContentsMargins(20, 18, 20, 18)
        main.setSpacing(13)

        top = QFrame()
        top.setObjectName("top")
        tl = QHBoxLayout(top)
        tl.setContentsMargins(20, 17, 20, 17)
        title_box = QVBoxLayout()
        brand = QLabel("WEBTN Internet Monitor")
        brand.setObjectName("brand")
        sub = QLabel(tr("مراقبة ذكية لاتصال الإنترنت على جهازك"))
        sub.setObjectName("sub")
        title_box.addWidget(brand)
        title_box.addWidget(sub)
        tl.addLayout(title_box)
        tl.addStretch()
        self.status_badge = QLabel(tr("جارٍ الفحص…"))
        self.status_badge.setStyleSheet("background:#344a68;color:white;padding:8px 13px;border-radius:9px;font-weight:700;")
        tl.addWidget(self.status_badge)
        main.addWidget(top)

        grid = QGridLayout()
        grid.setSpacing(12)
        self._add_card(grid, 0, 0, tr("حالة الاتصال"), tr("جارٍ الفحص"), "status_value")
        self._add_card(grid, 0, 1, tr("زمن الاستجابة"), "— ms", "latency_value")
        self._add_card(grid, 0, 2, tr("عنوان الراوتر"), "—", "gateway_value")
        self._add_card(grid, 1, 0, tr("عنوان الجهاز"), "—", "ip_value")
        self._add_card(grid, 1, 1, tr("عدد الانقطاعات"), "0", "outages_value")
        self._add_card(grid, 1, 2, tr("مدة الانقطاع الحالية"), "—", "duration_value")
        self._add_card(grid, 0, 3, tr("نسبة التوفر"), "—", "uptime_value")
        self._add_card(grid, 1, 3, tr("متوسط الاستجابة"), "—", "average_value")
        main.addLayout(grid)

        self.chart = LatencyChart()
        main.addWidget(self.chart, 2)

        self.cause = QLabel("جارٍ الفحص")
        self.advice = QLabel("")
        for label in (self.cause, self.advice):
            label.setWordWrap(True)
            main.addWidget(label)
        self.cause.setObjectName("value")

        row = QHBoxLayout()
        export_btn = QPushButton(tr("تصدير السجل"))
        export_btn.clicked.connect(self.export_log)
        row.addWidget(export_btn)
        self.start_btn = QPushButton(tr("إيقاف المراقبة"))
        self.start_btn.clicked.connect(self.toggle_monitoring)
        row.addWidget(self.start_btn)
        clear_btn = QPushButton(tr("مسح السجل"))
        clear_btn.setObjectName("secondary")
        clear_btn.clicked.connect(self.clear_log)
        row.addWidget(clear_btn)
        row.addStretch()
        main.addLayout(row)

        log_title = QLabel(tr("سجل أحداث الاتصال"))
        main.addWidget(log_title)
        self.log_list = QListWidget()
        self.log_list.setMinimumHeight(90)
        main.addWidget(self.log_list, 1)

        settings_box = QGroupBox(tr("الإعدادات"))
        form = QFormLayout(settings_box)
        self.interval_spin = QSpinBox()
        self.interval_spin.setRange(3, 60)
        self.interval_spin.setValue(self.interval)
        self.interval_spin.setSuffix(tr(" ثانية"))
        self.interval_spin.valueChanged.connect(self.save_settings)
        self.notify_check = QCheckBox(tr("إظهار إشعارات سطح المكتب"))
        self.notify_check.setChecked(self.notifications)
        self.notify_check.stateChanged.connect(self.save_settings)
        self.startup_check = QCheckBox(tr("تشغيل تلقائي مع Windows"))
        self.startup_check.setChecked(self.start_with_windows)
        self.startup_check.stateChanged.connect(self.save_settings)
        form.addRow(tr("فترة الفحص:"), self.interval_spin)
        form.addRow(self.notify_check)
        form.addRow(self.startup_check)
        self.language = QComboBox()
        for code, label in (("fr", "Français"), ("ar", "العربية"), ("en", "English")):
            self.language.addItem(label, code)
        self.language.setCurrentIndex(self.language.findData(LANG))
        self.language.currentIndexChanged.connect(self.set_language)
        form.addRow(tr("اللغة:"), self.language)
        self.settings_page = QWidget()
        page_layout = QVBoxLayout(self.settings_page)
        page_layout.addWidget(settings_box)
        page_layout.addStretch()

        footer = QLabel(tr("نسخة مجانية • لا تجمع بياناتك • سجل الأحداث محفوظ محلياً على جهازك"))
        footer.setObjectName("muted")
        main.addWidget(footer)

    def _build_devices(self):
        self.scanner = None
        try:
            self.known = json.loads(DEVICES_FILE.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            self.known = {}
        page = QWidget()
        layout = QVBoxLayout(page)
        self.scan_btn = QPushButton(tr("فحص الآن"))
        self.scan_btn.clicked.connect(self.scan)
        self.scan_info = QLabel("")
        self.scan_bar = QProgressBar()
        self.scan_bar.hide()
        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels(
            ["IP", "MAC", tr("اسم الشبكة"), tr("الاسم المخصص"), tr("الموثوقية"), tr("أول ظهور"), tr("آخر ظهور")])
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.cellDoubleClicked.connect(self.rename_device)
        for widget in (self.scan_btn, self.scan_bar, self.scan_info, self.table):
            layout.addWidget(widget)
        tabs = QTabWidget()
        tabs.addTab(self.takeCentralWidget(), tr("المراقبة"))
        tabs.addTab(page, tr("الأجهزة"))
        tabs.addTab(self.settings_page, tr("الإعدادات"))
        about = QWidget()
        box = QVBoxLayout(about)
        box.addStretch()
        title = QLabel(APP_NAME)
        title.setObjectName("brand")
        rows = [title]
        for key, value in (("الإصدار", VERSION), ("المطور", AUTHOR), ("الموقع", SITEWEB), ("البريد الإلكتروني", CONTACT)):
            line = QWidget()
            row = QHBoxLayout(line)
            row.addStretch()
            row.addWidget(QLabel(tr(key)))
            row.addWidget(QLabel(value))
            row.addStretch()
            rows.append(line)
        text = QLabel(tr("برنامج مجاني لمراقبة الإنترنت وأجهزة الشبكة. يمكن تعديله ونشره مع ذكر اسم المطور."))
        text.setWordWrap(True)
        rows.append(text)
        for widget in rows:
            if isinstance(widget, QLabel):
                widget.setAlignment(Qt.AlignCenter)
            box.addWidget(widget)
        box.addStretch()
        tabs.addTab(about, tr("حول البرنامج"))
        self.tabs = tabs
        self.setCentralWidget(tabs)
        self.scan_timer = QTimer(self)
        self.scan_timer.timeout.connect(self.scan)
        self.scan_timer.start(30000)
        QTimer.singleShot(1000, self.scan)

    def scan(self):
        if self.scanner and self.scanner.isRunning():
            return
        self.scan_btn.setEnabled(False)
        self.scanner = ScanWorker()
        self.scanner.done.connect(self.show_devices)
        self.scanner.progress.connect(self.scan_bar.setValue)
        self.scan_bar.setValue(0)
        self.scan_bar.show()
        self.scan_info.setText(tr("جارٍ فحص الشبكة، يرجى الانتظار…"))
        self.scanner.start()

    def show_devices(self, devices, info):
        self.scan_btn.setEnabled(True)
        self.scan_bar.hide()
        self.scan_info.setText(info)
        first_scan = not self.known
        self.table.setRowCount(len(devices))
        for row, (ip, mac, host, trust) in enumerate(devices):
            if mac not in self.known:
                self.known[mac] = {"first": stamp(), "name": ""}
                if not first_scan:
                    self._add_event(tr("جهاز جديد"), f"{ip} ({mac})", "#16834b")
                    self._notify(tr("جهاز جديد"), f"{ip} ({mac})", QSystemTrayIcon.MessageIcon.Information)
            item = self.known[mac]
            item["last"] = stamp()
            values = (ip, mac, host or "—", item["name"] or "—", trust, item["first"], item["last"])
            for column, value in enumerate(values):
                self.table.setItem(row, column, QTableWidgetItem(value))
        self._save_devices()

    def rename_device(self, row, _column):
        mac = self.table.item(row, 1).text()
        name, ok = QInputDialog.getText(self, APP_NAME, tr("الاسم المخصص:"), text=self.known[mac]["name"])
        if ok:
            self.known[mac]["name"] = name.strip()
            for current in range(self.table.rowCount()):
                if self.table.item(current, 1).text() == mac:
                    self.table.item(current, 3).setText(name.strip() or "—")
            self._save_devices()

    def _save_devices(self):
        try:
            DEVICES_FILE.write_text(json.dumps(self.known, ensure_ascii=False), encoding="utf-8")
        except OSError:
            pass

    def shutdown(self):
        self.scan_timer.stop()
        workers = [w for w in (self.worker, self.scanner, *getattr(self, "old_workers", [])) if w]
        for worker in workers:
            worker.stop()
        for worker in workers:
            worker.wait()

    def set_language(self, *_):
        global LANG
        LANG = self.language.currentData()
        self.settings.setValue("language", LANG)
        direction = Qt.RightToLeft if LANG == "ar" else Qt.LeftToRight
        QApplication.instance().setLayoutDirection(direction)
        self.setLayoutDirection(direction)
        for widget in self.findChildren(QLabel) + self.findChildren(QPushButton) + self.findChildren(QCheckBox):
            widget.setText(retr(widget.text()))
        for box in self.findChildren(QGroupBox):
            box.setTitle(retr(box.title()))
        for action in self.tray.contextMenu().actions():
            action.setText(retr(action.text()))
        for i in range(self.tabs.count()):
            self.tabs.setTabText(i, retr(self.tabs.tabText(i)))
        for i in range(self.table.columnCount()):
            header = self.table.horizontalHeaderItem(i)
            header.setText(retr(header.text()))
        self.interval_spin.setSuffix(tr(" ثانية"))
        self.scan_info.clear()
        for i in range(self.log_list.count()):
            item = self.log_list.item(i)
            item.setText(translate_line(item.text()))
        for i in range(self.table.rowCount()):
            self.table.item(i, 4).setText(retr(self.table.item(i, 4).text()))
        self.chart.update()
        self.scan()

    def _add_card(self, grid, r, c, title, value, attr):
        frame = QFrame()
        frame.setProperty("class", "card")
        frame.setObjectName("card")
        lay = QVBoxLayout(frame)
        lay.setContentsMargins(14, 12, 14, 12)
        lab = QLabel(title)
        lab.setObjectName("muted")
        val = QLabel(value)
        val.setObjectName("value")
        lay.addWidget(lab)
        lay.addWidget(val)
        setattr(self, attr, val)
        grid.addWidget(frame, r, c)

    def _build_tray(self):
        self.tray = QSystemTrayIcon(self)
        self.tray.setToolTip(APP_NAME)
        self.tray.setIcon(self.style().standardIcon(self.style().StandardPixmap.SP_ComputerIcon))
        menu = QMenu()
        open_action = QAction(tr("فتح البرنامج"), self)
        open_action.triggered.connect(self.showNormal)
        menu.addAction(open_action)
        toggle_action = QAction(tr("إيقاف / استئناف المراقبة"), self)
        toggle_action.triggered.connect(self.toggle_monitoring)
        menu.addAction(toggle_action)
        menu.addSeparator()
        quit_action = QAction(tr("إنهاء البرنامج"), self)
        quit_action.triggered.connect(QApplication.quit)
        menu.addAction(quit_action)
        self.tray.setContextMenu(menu)
        self.tray.activated.connect(self._tray_activated)
        self.tray.show()

    def _tray_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.showNormal()
            self.raise_()
            self.activateWindow()

    def start_monitoring(self):
        if self.worker and self.worker.isRunning():
            return
        self.worker = MonitorWorker(self.interval)
        self.worker.result.connect(self.handle_result)
        self.worker.start()
        self.start_btn.setText(tr("إيقاف المراقبة"))

    def stop_monitoring(self):
        if self.worker and self.worker.isRunning():
            self.worker.stop()
            self.worker.result.disconnect(self.handle_result)
            self.old_workers = [w for w in getattr(self, "old_workers", []) if w.isRunning()] + [self.worker]
            self.worker = None
        self.start_btn.setText(tr("استئناف المراقبة"))

    def toggle_monitoring(self):
        if self.worker and self.worker.isRunning():
            self.stop_monitoring()
        else:
            self.start_monitoring()

    def handle_result(self, data):
        state = data["state"]
        self.chart.add(data["latency"])
        self.samples += 1
        self.good += bool(data["internet_ok"])
        self.uptime_value.setText(f"{100 * self.good / self.samples:.1f} %")
        ok = [v for v in self.chart.values if v is not None]
        self.average_value.setText(f"{sum(ok) / len(ok):.0f} ms" if ok else "—")
        if state != "online":
            if state == self.pending_state:
                self.pending_count += 1
            else:
                self.pending_state = state
                self.pending_count = 1
            if self.pending_count < 2:
                if self.last_state in (None, "online"):
                    self.status_badge.setText(tr("احتمال ضعف الاتصال…"))
                    self.status_value.setText(tr("جارٍ التحقق"))
                return
        else:
            self.pending_state = None
            self.pending_count = 0

        effective_state = state
        if effective_state != self.last_state:
            self._state_changed(effective_state, data)
            self.last_state = effective_state

        if data["latency"] is not None:
            self.last_latency = data["latency"]
            self.latency_value.setText(f'{data["latency"]} ms')
        self.gateway_value.setText(data["gateway"])
        self.ip_value.setText(data["local_ip"])
        if self.outage_started:
            seconds = int(time.time() - self.outage_started)
            self.duration_value.setText(self._duration(seconds))
        else:
            self.duration_value.setText("—")

    def _state_changed(self, state, data):
        labels = {
            "online": (tr("متصل بالإنترنت"), "#16834b", tr("عاد اتصال الإنترنت بنجاح")),
            "disconnected": (tr("الشبكة غير متصلة"), "#c43d4b", tr("لا يوجد اتصال شبكي على الجهاز")),
            "router": (tr("مشكلة في الراوتر"), "#c07819", tr("تعذر الوصول إلى الراوتر والإنترنت")),
            "internet": (tr("انقطاع الإنترنت"), "#c43d4b", tr("الراوتر متاح لكن الإنترنت لا يستجيب")),
            "router_unknown": (tr("تعذر تحديد الراوتر"), "#c07819", tr("تعذر تحديد البوابة الافتراضية"))
        }
        label, color, message = labels.get(state, (tr("حالة غير معروفة"), "#64748b", data["detail"]))
        self.status_value.setText(label)
        cause, advice = DIAGNOSIS.get(state, DIAGNOSIS["online"])
        self.cause.setText(tr(cause))
        self.advice.setText(tr(advice))
        if state != "online":
            QTimer.singleShot(0, self.scan)
        self.status_badge.setText(label)
        self.status_badge.setStyleSheet(f"background:{color};color:white;padding:8px 13px;border-radius:9px;font-weight:700;")
        if state != "online":
            if not self.outage_started:
                self.outage_started = time.time()
                self.outage_count += 1
                self.outages_value.setText(str(self.outage_count))
            self._add_event(tr("انقطاع"), message, "#c43d4b")
            self._notify(tr("انقطاع الاتصال"), message, QSystemTrayIcon.MessageIcon.Warning)
        else:
            if self.outage_started:
                duration = int(time.time() - self.outage_started)
                self.total_outage_seconds += duration
                self._add_event(tr("عودة الاتصال"), f'{tr("عاد الإنترنت بعد")} {self._duration(duration)}', "#16834b")
                self._notify(tr("عاد الإنترنت"), f'{tr("مدة الانقطاع")}: {self._duration(duration)}', QSystemTrayIcon.MessageIcon.Information)
                self.outage_started = None
                self.duration_value.setText("—")
            else:
                self._add_event(tr("متصل"), tr("الاتصال يعمل بصورة طبيعية"), "#16834b")
            self.outage_count = max(self.outage_count, int(self.outages_value.text()))

    def _notify(self, title, message, icon):
        if self.notifications and self.tray.isVisible():
            self.tray.showMessage(title, message, icon, 5000)

    def _add_event(self, kind, message, color):
        line = translate_line(f"{stamp()}  |  {kind}  —  {message}")
        item = QListWidgetItem(line)
        item.setForeground(Qt.GlobalColor.green if color == "#16834b" else Qt.GlobalColor.red)
        self.log_list.insertItem(0, item)
        while self.log_list.count() > 200:
            self.log_list.takeItem(self.log_list.count() - 1)
        new_file = not LOG_FILE.exists()
        try:
            with LOG_FILE.open("a", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f)
                if new_file:
                    writer.writerow([tr("التاريخ والوقت"), tr("الحدث"), tr("التفاصيل")])
                writer.writerow([stamp(), kind, message])
        except OSError:
            pass

    def _load_log(self):
        if not LOG_FILE.exists():
            return
        try:
            with LOG_FILE.open("r", encoding="utf-8-sig", newline="") as f:
                rows = list(csv.reader(f))
            for row in rows[-100:]:
                if len(row) >= 3 and row[0].startswith("20"):
                    self.log_list.insertItem(0, translate_line(f"{row[0]}  |  {row[1]}  —  {row[2]}"))
        except Exception:
            pass

    def clear_log(self):
        self.log_list.clear()
        try:
            LOG_FILE.unlink(missing_ok=True)
        except OSError:
            pass

    def export_log(self):
        path, _ = QFileDialog.getSaveFileName(self, APP_NAME, "webtn_log.csv", "CSV (*.csv)")
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f)
                writer.writerow([tr("التاريخ والوقت"), tr("الحدث"), tr("التفاصيل")])
                for i in range(self.log_list.count()):
                    when, _, rest = self.log_list.item(i).text().partition("  |  ")
                    writer.writerow([when, *rest.split("  —  ", 1)])
        except OSError as error:
            QMessageBox.warning(self, APP_NAME, str(error))

    def _duration(self, seconds):
        h, rem = divmod(max(0, seconds), 3600)
        m, sec = divmod(rem, 60)
        return f"{h:02}:{m:02}:{sec:02}"

    def save_settings(self, *_):
        self.interval = self.interval_spin.value()
        self.notifications = self.notify_check.isChecked()
        self.start_with_windows = self.startup_check.isChecked()
        self.settings.setValue("interval", self.interval)
        self.settings.setValue("notifications", self.notifications)
        self.settings.setValue("startup", self.start_with_windows)
        self._set_startup(self.start_with_windows)
        if self.worker:
            self.worker.interval = self.interval

    def _set_startup(self, enabled):
        if os.name != "nt":
            return
        try:
            import winreg
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                                 r"Software\Microsoft\Windows\CurrentVersion\Run",
                                 0, winreg.KEY_SET_VALUE)
            if enabled:
                if getattr(sys, "frozen", False):
                    command = f'"{sys.executable}" --background'
                else:
                    pythonw = Path(sys.executable).with_name("pythonw.exe")
                    command = f'"{pythonw}" "{Path(__file__).resolve()}" --background'
                winreg.SetValueEx(key, "WEBTNInternetMonitor", 0, winreg.REG_SZ, command)
            else:
                try:
                    winreg.DeleteValue(key, "WEBTNInternetMonitor")
                except FileNotFoundError:
                    pass
            winreg.CloseKey(key)
        except Exception:
            pass

    def closeEvent(self, event):
        event.ignore()
        if not QSystemTrayIcon.isSystemTrayAvailable():
            QApplication.quit()
        else:
            self.hide()
            self.tray.showMessage(APP_NAME, tr("البرنامج ما زال يعمل في الخلفية."), QSystemTrayIcon.MessageIcon.Information, 2500)

def main():
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setOrganizationName(ORG_NAME)
    app.setQuitOnLastWindowClosed(False)
    app.setFont(QFont("Segoe UI", 9))
    global LANG
    LANG = QSettings(ORG_NAME, "InternetMonitor").value("language", "fr")
    app.setLayoutDirection(Qt.RightToLeft if LANG == "ar" else Qt.LeftToRight)
    lock = QLockFile(str(BASE_DIR / "app.lock"))
    lock.setStaleLockTime(0)
    if not lock.tryLock(100):
        QMessageBox.information(None, APP_NAME, tr("البرنامج يعمل بالفعل، ابحث عنه قرب الساعة."))
        return
    window = MainWindow()
    app.aboutToQuit.connect(window.shutdown)
    if "--background" in sys.argv and QSystemTrayIcon.isSystemTrayAvailable():
        window.hide()
    else:
        window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()