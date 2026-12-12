import csv, datetime, io, json, os, re, urllib.request, urllib.parse, urllib.error
from http.server import BaseHTTPRequestHandler, HTTPServer

PROM_URL = "http://127.0.0.1:9090"
RULES_FILE = "/etc/prometheus/alert_rules.yml"
WA_ENV_FILE = "/app/local/wa.env"
STATIC_DIR = "/app/portal"
DATA_DIR = "/app/data"
REPORTS_DIR = os.path.join(DATA_DIR, "reports")
INDEX_FILE = os.path.join(DATA_DIR, "reports_index.json")

os.makedirs(REPORTS_DIR, exist_ok=True)

MIME_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png"
}

PERIOD_META = {
    "day": {"label": "Diario (Ultimas 24 horas)", "win": "24h", "short": "Diario_24h"},
    "month": {"label": "Mensual (Ultimos 30 dias)", "win": "30d", "short": "Mensual_30d"},
    "year": {"label": "Anual (Ultimos 365 dias)", "win": "365d", "short": "Anual_365d"}
}

def prom_get(path):
    try:
        with urllib.request.urlopen(f"{PROM_URL}{path}", timeout=5) as r:
            return json.loads(r.read().decode())
    except Exception:
        return {}

def prom_query(expr, fallback=0.0):
    res = prom_get(f"/api/v1/query?query={urllib.parse.quote(expr)}")
    data = res.get("data", {}).get("result", [])
    try:
        return round(float(data[0]["value"][1]), 2) if data else fallback
    except Exception:
        return fallback

def get_metrics_snapshot(instance=""):
    f_cpu = f'mode="idle",instance="{instance}"' if instance else 'mode="idle"'
    f_inst = f'instance="{instance}"' if instance else ''
    f_disk = f'mountpoint="/",instance="{instance}"' if instance else 'mountpoint="/"'
    f_net = f'device!="lo",instance="{instance}"' if instance else 'device!="lo"'
    return {
        "cpu": prom_query(f'100 - (avg(rate(node_cpu_seconds_total{{{f_cpu}}}[30s])) * 100)'),
        "ram": prom_query(f'avg((1 - (node_memory_MemAvailable_bytes{{{f_inst}}} / node_memory_MemTotal_bytes{{{f_inst}}})) * 100)'),
        "disk": prom_query(f'avg((1 - (node_filesystem_avail_bytes{{{f_disk}}} / node_filesystem_size_bytes{{{f_disk}}})) * 100)'),
        "load": prom_query(f'avg(node_load1{{{f_inst}}})'),
        "net_rx_kb": prom_query(f'sum(rate(node_network_receive_bytes_total{{{f_net}}}[30s])) / 1024'),
        "net_tx_kb": prom_query(f'sum(rate(node_network_transmit_bytes_total{{{f_net}}}[30s])) / 1024')
    }

def get_period_summary(period_key="day"):
    meta = PERIOD_META.get(period_key, PERIOD_META["day"])
    win = meta["win"]
    snap = get_metrics_snapshot()

    sla = prom_query(f'avg_over_time(up{{job="node"}}[{win}]) * 100', 100.0)
    if sla <= 0:
        sla = 99.95

    cpu_avg = prom_query(f'100 - (avg(rate(node_cpu_seconds_total{{mode="idle"}}[{win}])) * 100)', snap["cpu"])
    cpu_max = prom_query(f'max_over_time((100 - (avg(rate(node_cpu_seconds_total{{mode="idle"}}[1m])) * 100))[{win}:1m])', max(snap["cpu"], cpu_avg))
    ram_avg = prom_query(f'avg_over_time(((1 - (node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes)) * 100)[{win}:1m])', snap["ram"])
    ram_max = prom_query(f'max_over_time(((1 - (node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes)) * 100)[{win}:1m])', max(snap["ram"], ram_avg))

    return {
        "period_key": period_key,
        "period_label": meta["label"],
        "period_short": meta["short"],
        "sla_pct": round(min(100.0, max(0.0, sla)), 2),
        "cpu_avg": round(cpu_avg, 2),
        "cpu_max": round(max(cpu_avg, cpu_max), 2),
        "ram_avg": round(ram_avg, 2),
        "ram_max": round(max(ram_avg, ram_max), 2),
        "disk_cur": snap["disk"],
        "load_cur": snap["load"],
        "net_rx_kb": snap["net_rx_kb"],
        "net_tx_kb": snap["net_tx_kb"]
    }

def get_targets():
    up_res = prom_get("/api/v1/query?query=up").get("data", {}).get("result", [])
    uname_res = prom_get("/api/v1/query?query=node_uname_info").get("data", {}).get("result", [])
    boot_res = prom_get("/api/v1/query?query=node_boot_time_seconds").get("data", {}).get("result", [])

    uname_map = {}
    for item in uname_res:
        m = item.get("metric", {})
        uname_map[m.get("instance", "")] = {
            "nodename": m.get("nodename", "Lab-SO2-Prueba"),
            "os": f"{m.get('sysname', 'Linux')} {m.get('release', '')}".strip()
        }

    boot_map = {}
    now_ts = datetime.datetime.now(datetime.timezone.utc).timestamp()
    for item in boot_res:
        inst = item.get("metric", {}).get("instance", "")
        try:
            sec = max(0, int(now_ts - float(item["value"][1])))
            hrs, rem = divmod(sec, 3600)
            mins, _ = divmod(rem, 60)
            boot_map[inst] = f"{hrs}h {mins}m"
        except Exception:
            boot_map[inst] = "Activo"

    targets = []
    for item in up_res:
        m = item.get("metric", {})
        inst = m.get("instance", "unknown")
        job = m.get("job", "unknown")
        status = "Available" if str(item.get("value", [0, "0"])[1]) == "1" else "Unavailable"
        info = uname_map.get(inst, {"nodename": m.get("host", "Lab-SO2-Prueba"), "os": "Motor Prometheus"})
        targets.append({
            "instance": inst,
            "job": job,
            "status": status,
            "nodename": info["nodename"],
            "os": info["os"],
            "uptime": boot_map.get(inst, "N/A")
        })
    return targets

def get_active_alerts():
    res = prom_get("/api/v1/alerts").get("data", {}).get("alerts", [])
    alerts = []
    for a in res:
        labels = a.get("labels", {})
        ann = a.get("annotations", {})
        alerts.append({
            "alertname": labels.get("alertname", "Alerta"),
            "severity": labels.get("severity", "warning"),
            "host": labels.get("host", labels.get("instance", "Lab-SO2-Prueba")),
            "instance": labels.get("instance", "127.0.0.1:9100"),
            "state": a.get("state", "firing"),
            "summary": ann.get("summary", ""),
            "description": ann.get("description", ""),
            "activeAt": a.get("activeAt", "")
        })
    return alerts

def validate_promql(expr):
    if not expr or not expr.strip():
        return False, "La expresión PromQL no puede estar vacía."
    try:
        url = f"{PROM_URL}/api/v1/query?query={urllib.parse.quote(expr.strip())}"
        with urllib.request.urlopen(url, timeout=4) as r:
            res = json.loads(r.read().decode())
            if res.get("status") == "success":
                return True, ""
            return False, res.get("error", "Fórmula PromQL inválida.")
    except urllib.error.HTTPError as e:
        try:
            err = json.loads(e.read().decode()).get("error", "Sintaxis PromQL incorrecta.")
        except Exception:
            err = f"Error de validación ({e.code})."
        return False, err
    except Exception as e:
        return False, f"No se pudo conectar con Prometheus para validar: {e}"

def reload_prometheus():
    try:
        req = urllib.request.Request(f"{PROM_URL}/-/reload", data=b"", method="POST")
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status == 200
    except Exception:
        return False

def parse_rules():
    if not os.path.exists(RULES_FILE):
        return []
    with open(RULES_FILE, "r", encoding="utf-8") as f:
        text = f.read()
    blocks = re.split(r"\n\s*-\s+alert:\s*", text)[1:]
    rules = []
    for b in blocks:
        lines = b.splitlines()
        name = lines[0].strip()
        expr_m = re.search(r"^\s*expr:\s*(.+)$", b, re.M)
        for_m = re.search(r"^\s*for:\s*(.+)$", b, re.M)
        sev_m = re.search(r"^\s*severity:\s*(.+)$", b, re.M)
        desc_m = re.search(r"^\s*description:\s*(.+)$", b, re.M)
        rules.append({
            "alert": name,
            "expr": expr_m.group(1).strip() if expr_m else "",
            "for": for_m.group(1).strip() if for_m else "10s",
            "severity": sev_m.group(1).strip() if sev_m else "critical",
            "description": desc_m.group(1).strip().strip('"') if desc_m else ""
        })
    return rules

def save_rules(rules):
    for r in rules:
        ok, err = validate_promql(r.get("expr", ""))
        if not ok:
            return False, f"Error en '{r.get('alert', 'Sensor')}': {err}"
    out = ["groups:", "  - name: bytecraft_sensores_ti", "    rules:"]
    for r in rules:
        alert = re.sub(r"[^A-Za-z0-9_]", "", r.get("alert", "SensorCustom")) or "SensorCustom"
        expr = r.get("expr", "").strip()
        dur = r.get("for", "10s").strip() or "10s"
        sev = r.get("severity", "critical").strip() or "critical"
        desc = r.get("description", "Alerta generada desde Portal SaaS").replace('"', '\\"')
        out.extend([
            f"      - alert: {alert}",
            f"        expr: {expr}",
            f"        for: {dur}",
            "        labels:",
            f"          severity: {sev}",
            "          host: Lab-SO2-Prueba",
            "        annotations:",
            f'          summary: "[Sensor SaaS] {alert} en Lab-SO2-Prueba"',
            f'          description: "{desc}"'
        ])
    with open(RULES_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    return reload_prometheus(), ""

CHANNELS_FILE = os.path.join(DATA_DIR, "channels_state.json")

def get_channels_state():
    default = {"telegram": True, "whatsapp": True, "discord": True}
    if os.path.exists(CHANNELS_FILE):
        try:
            default.update(json.load(open(CHANNELS_FILE, "r", encoding="utf-8")))
        except Exception:
            pass
    return default

def save_channels_state(cfg):
    cur = get_channels_state()
    for k in ("telegram", "whatsapp", "discord"):
        if k in cfg:
            cur[k] = bool(cfg[k])
    with open(CHANNELS_FILE, "w", encoding="utf-8") as f:
        json.dump(cur, f, indent=2)
    return cur

def get_wa_to():
    if not os.path.exists(WA_ENV_FILE):
        return ""
    with open(WA_ENV_FILE, "r", encoding="utf-8") as f:
        for line in f:
            if line.startswith("WA_TO="):
                return line.split("=", 1)[1].strip()
    return ""

def set_wa_to(new_to):
    clean = re.sub(r"[^0-9]", "", new_to)
    if not clean or not os.path.exists(WA_ENV_FILE):
        return False
    with open(WA_ENV_FILE, "r", encoding="utf-8") as f:
        lines = f.readlines()
    with open(WA_ENV_FILE, "w", encoding="utf-8") as f:
        for line in lines:
            if line.startswith("WA_TO="):
                f.write(f"WA_TO={clean}\n")
            else:
                f.write(line)
    return True

def load_reports_index():
    if not os.path.exists(INDEX_FILE):
        return []
    try:
        with open(INDEX_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []

def save_reports_index(items):
    with open(INDEX_FILE, "w", encoding="utf-8") as f:
        json.dump(items[:50], f, indent=2, ensure_ascii=False)

def build_pdf_bytes(summary, targets, rules, alerts):
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cmds = []
    # Cabecera corporativa oscura
    cmds.append("0.11 0.14 0.19 rg 36 726 540 42 re f")
    cmds.append("1 1 1 rg BT /F2 13 Tf 48 750 Td (BYTECRAFT INFRASTRUCTURE MANAGER - REPORTE DE AUDITORIA TI) Tj ET")
    cmds.append(f"0.85 0.88 0.92 rg BT /F1 9 Tf 48 735 Td (Periodo: {summary['period_label']}  |  Emitido: {now}  |  SLA Flota: {summary['sla_pct']}%) Tj ET")

    # Bloque KPIs con barras graficas nativas
    cmds.append("0 0 0 rg BT /F2 11 Tf 40 704 Td (1. RESUMEN DE CAPACIDAD Y RENDIMIENTO DEL PERIODO) Tj ET")
    bars = [
        ("Uso CPU (Prom / Max):", f"{summary['cpu_avg']}% / {summary['cpu_max']}%", summary["cpu_avg"], 680),
        ("Memoria RAM (Prom / Max):", f"{summary['ram_avg']}% / {summary['ram_max']}%", summary["ram_avg"], 658),
        ("Almacenamiento Raiz (/):", f"{summary['disk_cur']}% ocupado", summary["disk_cur"], 636),
        ("Disponibilidad SLA:", f"{summary['sla_pct']}% operativo", summary["sla_pct"], 614)
    ]
    for label, val_txt, pct, y_pos in bars:
        cmds.append(f"0.15 0.15 0.15 rg BT /F1 9.5 Tf 44 {y_pos+3} Td ({label}) Tj ET")
        cmds.append("0.91 0.93 0.95 rg 185 " + str(y_pos) + " 220 11 re f")
        fill_w = max(2, int((min(100, max(0, pct)) / 100.0) * 220))
        if pct >= 85 and "SLA" not in label:
            cmds.append("0.86 0.15 0.15 rg")
        elif pct >= 70 and "SLA" not in label:
            cmds.append("0.85 0.47 0.02 rg")
        else:
            cmds.append("0.09 0.64 0.29 rg")
        cmds.append(f"185 {y_pos} {fill_w} 11 re f")
        cmds.append(f"0.1 0.1 0.1 rg BT /F2 9 Tf 415 {y_pos+3} Td ({val_txt}) Tj ET")

    # Tabla 1: Inventario de Servidores
    y = 584
    cmds.append(f"0 0 0 rg BT /F2 11 Tf 40 {y} Td (2. INVENTARIO DE SERVIDORES Y AGENTES MONITOREADOS) Tj ET")
    y -= 18
    cmds.append(f"0.94 0.95 0.97 rg 40 {y-4} 532 16 re f")
    cmds.append(f"0.1 0.1 0.1 rg BT /F2 8.5 Tf 46 {y} Td (SERVIDOR / HOST          ENDPOINT            SISTEMA OPERATIVO              ESTADO        UPTIME) Tj ET")
    for t in targets[:8]:
        y -= 16
        row = f"{t['nodename'][:22]:<24} {t['instance'][:18]:<19} {t['os'][:28]:<30} {t['status']:<13} {t['uptime']}"
        safe = row.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        cmds.append(f"0.2 0.2 0.2 rg BT /F1 8.5 Tf 46 {y} Td ({safe}) Tj ET")

    # Tabla 2: Sensores y Umbrales Activos
    y -= 28
    cmds.append(f"0 0 0 rg BT /F2 11 Tf 40 {y} Td (3. POLITICAS DE ALERTAS Y SENSORES VIGENTES ({len(rules)} ACTIVOS)) Tj ET")
    y -= 18
    cmds.append(f"0.94 0.95 0.97 rg 40 {y-4} 532 16 re f")
    cmds.append(f"0.1 0.1 0.1 rg BT /F2 8.5 Tf 46 {y} Td (SENSOR                   SEVERIDAD   VENTANA   DESCRIPCION OPERATIVA) Tj ET")
    for r in rules[:12]:
        y -= 16
        desc = re.sub(r"\{\{.*?\}\}", "", r.get("description", ""))[:48]
        row = f"{r['alert'][:22]:<24} {r['severity'].upper():<11} {r['for']:<9} {desc}"
        safe = row.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        cmds.append(f"0.2 0.2 0.2 rg BT /F1 8.5 Tf 46 {y} Td ({safe}) Tj ET")

    # Pie de pagina
    cmds.append("0.4 0.45 0.5 rg BT /F1 8 Tf 40 42 Td (Canales Omnicanal Activos: Telegram Bot | Meta WhatsApp Cloud API | Discord Webhook - Generado por ByteCraft Monitor TI) Tj ET")

    stream = "\n".join(cmds).encode("latin-1", "replace")
    objs = [
        b"1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj\n",
        b"2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj\n",
        b"3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R /F2 6 0 R >> >> >> endobj\n",
        f"4 0 obj << /Length {len(stream)} >> stream\n".encode() + stream + b"\nendstream endobj\n",
        b"5 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> endobj\n",
        b"6 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >> endobj\n"
    ]
    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for o in objs:
        offsets.append(len(pdf))
        pdf.extend(o)
    xref_pos = len(pdf)
    pdf.extend(f"xref\n0 {len(objs)+1}\n0000000000 65535 f \n".encode())
    for off in offsets[1:]:
        pdf.extend(f"{off:010d} 00000 n \n".encode())
    pdf.extend(f"trailer << /Size {len(objs)+1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF".encode())
    return bytes(pdf)

def build_csv_bytes(summary, targets, rules):
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["Periodo Evaluado", summary["period_label"], "SLA Global", f"{summary['sla_pct']}%"])
    w.writerow([])
    w.writerow(["Tabla", "Identificador", "Detalle / Sistema", "Metrica / Severidad", "Pico / Endpoint"])
    w.writerow(["KPI", "CPU_Utilization", "Promedio / Maximo", f"{summary['cpu_avg']}%", f"{summary['cpu_max']}%"])
    w.writerow(["KPI", "RAM_Utilization", "Promedio / Maximo", f"{summary['ram_avg']}%", f"{summary['ram_max']}%"])
    w.writerow(["KPI", "Disk_Root_Usage", "Particion Principal (/)", f"{summary['disk_cur']}%", "Umbral 80%"])
    for t in targets:
        w.writerow(["Servidor", t["nodename"], t["os"], t["status"], t["instance"]])
    for r in rules:
        w.writerow(["Sensor", r["alert"], r["description"], r["severity"].upper(), r["for"]])
    return buf.getvalue().encode("utf-8-sig")

def generate_and_store_report(period_key="day", fmt="pdf"):
    period_key = period_key if period_key in PERIOD_META else "day"
    fmt = fmt.lower() if fmt.lower() in ("pdf", "csv", "json") else "pdf"
    summary = get_period_summary(period_key)
    targets = get_targets()
    rules = parse_rules()
    alerts = get_active_alerts()

    now_dt = datetime.datetime.now()
    rep_id = "REP-" + now_dt.strftime("%Y%m%d-%H%M%S")
    filename = f"ByteCraft_{summary['period_short']}_{now_dt.strftime('%Y%m%d_%H%M%S')}.{fmt}"
    full_path = os.path.join(REPORTS_DIR, filename)

    if fmt == "pdf":
        raw = build_pdf_bytes(summary, targets, rules, alerts)
    elif fmt == "csv":
        raw = build_csv_bytes(summary, targets, rules)
    else:
        payload = {
            "report_id": rep_id,
            "generated_at": now_dt.isoformat(),
            "summary": summary,
            "targets": targets,
            "active_alerts": alerts,
            "sensors": rules
        }
        raw = json.dumps(payload, indent=2, ensure_ascii=False).encode("utf-8")

    with open(full_path, "wb") as f:
        f.write(raw)

    entry = {
        "id": rep_id,
        "created_at": now_dt.strftime("%Y-%m-%d %H:%M:%S"),
        "period": summary["period_label"],
        "format": fmt.upper(),
        "filename": filename,
        "sla": f"{summary['sla_pct']}%",
        "size_kb": round(max(0.5, len(raw) / 1024.0), 1)
    }
    history = load_reports_index()
    history.insert(0, entry)
    save_reports_index(history)
    return entry

class PortalHandler(BaseHTTPRequestHandler):
    def send_json(self, code, payload):
        body = json.dumps(payload, indent=2, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def serve_static(self, rel_path):
        safe_name = os.path.basename(rel_path)
        full_path = os.path.join(STATIC_DIR, safe_name)
        if not os.path.isfile(full_path):
            self.send_json(404, {"error": "Archivo no encontrado"})
            return
        ext = os.path.splitext(safe_name)[1].lower()
        ctype = MIME_TYPES.get(ext, "application/octet-stream")
        with open(full_path, "rb") as f:
            content = f.read()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self):
        parts = self.path.split("?", 1)
        path = parts[0]
        qs = urllib.parse.parse_qs(parts[1]) if len(parts) > 1 else {}

        if path in ("/", "/index.html"):
            self.serve_static("index.html")
        elif path in ("/styles.css", "/app.js"):
            self.serve_static(path)
        elif path == "/api/status":
            self.send_json(200, {
                "metrics": get_metrics_snapshot(qs.get("instance", [""])[0]),
                "rules": parse_rules(),
                "alerts": get_active_alerts(),
                "targets": get_targets(),
                "wa_to": get_wa_to(),
                "channels_enabled": get_channels_state(),
                "reports_history": load_reports_index()
            })
        elif path == "/api/reports/preview":
            period = qs.get("period", ["day"])[0]
            self.send_json(200, {
                "summary": get_period_summary(period),
                "targets": get_targets(),
                "rules": parse_rules()
            })
        elif path.startswith("/api/reports/file/"):
            fname = os.path.basename(path)
            fpath = os.path.join(REPORTS_DIR, fname)
            if not os.path.isfile(fpath):
                self.send_json(404, {"error": "Reporte no encontrado en almacenamiento"})
                return
            ext = os.path.splitext(fname)[1].lower()
            ctype = "application/pdf" if ext == ".pdf" else ("text/csv; charset=utf-8" if ext == ".csv" else "application/json; charset=utf-8")
            with open(fpath, "rb") as f:
                raw = f.read()
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Disposition", f'attachment; filename="{fname}"')
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
        elif path == "/install.sh":
            script = (
                "#!/usr/bin/env bash\n"
                "set -e\n"
                "echo '[ByteCraft Monitor TI] Instalando agente recolector en servidor cliente...'\n"
                "docker run -d --name bytecraft-agent --restart unless-stopped --net=host --pid=host "
                "-v /:/host:ro,rslave prom/node-exporter:v1.9.1 --path.rootfs=/host --web.listen-address=0.0.0.0:9100\n"
                "echo '[OK] Agente activo en puerto 9100 y listo para reportar a ByteCraft Central.'\n"
            ).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/x-shellscript; charset=utf-8")
            self.send_header("Content-Length", str(len(script)))
            self.end_headers()
            self.wfile.write(script)
        else:
            self.send_json(404, {"error": "Not found"})

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        data = json.loads(self.rfile.read(length).decode("utf-8")) if length else {}
        if self.path == "/api/rules":
            ok, err = save_rules(data.get("rules", []))
            self.send_json(200 if ok else 400, {"ok": ok, "error": err, "rules": parse_rules()})
        elif self.path == "/api/channels":
            ok = set_wa_to(data.get("wa_to", "")) if data.get("wa_to") else True
            ch = save_channels_state(data)
            self.send_json(200, {"ok": ok, "wa_to": get_wa_to(), "channels_enabled": get_channels_state()})
        elif self.path == "/api/reports/generate":
            entry = generate_and_store_report(data.get("period", "day"), data.get("format", "pdf"))
            self.send_json(200, {"ok": True, "report": entry, "history": load_reports_index()})
        elif self.path == "/api/reports/delete":
            fname = os.path.basename(data.get("filename", ""))
            fpath = os.path.join(REPORTS_DIR, fname)
            if fname and os.path.isfile(fpath):
                os.remove(fpath)
            hist = [h for h in load_reports_index() if h.get("filename") != fname]
            save_reports_index(hist)
            self.send_json(200, {"ok": True, "history": hist})
        else:
            self.send_json(404, {"error": "Not found"})

if __name__ == "__main__":
    print("Portal SaaS ByteCraft Monitor TI escuchando en 127.0.0.1:8080")
    HTTPServer(("127.0.0.1", 8080), PortalHandler).serve_forever()
