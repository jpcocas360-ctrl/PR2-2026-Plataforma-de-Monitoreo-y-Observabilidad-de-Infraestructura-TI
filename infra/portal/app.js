let state = {
  metrics: { cpu: 0, ram: 0, disk: 0, load: 0, net_rx_kb: 0, net_tx_kb: 0 },
  rules: [],
  alerts: [],
  targets: [],
  wa_to: '',
  reports_history: []
};
let editIndex = -1;
let alarmFilter = 'all';
let selectedPeriod = 'day';
let selectedInstance = '';
let historyCpu = [];
let historyRam = [];

const SENSOR_CATALOG = [
  {
    alert: 'CPUAlta',
    title: 'Saturación de Procesador (CPU > 85%)',
    desc: 'Detecta procesos bloqueados o picos sostenidos de cómputo mayores al 85%.',
    expr: '100 * (1 - avg by (instance, host) (rate(node_cpu_seconds_total{job="node",mode="idle"}[30s]))) > 85',
    for: '10s',
    severity: 'critical'
  },
  {
    alert: 'MemoriaRAMAlta',
    title: 'Agotamiento de Memoria RAM (> 85%)',
    desc: 'Alerta antes de que el servidor entre en swap o cierre servicios por falta de RAM.',
    expr: '(1 - (node_memory_MemAvailable_bytes{job="node"} / node_memory_MemTotal_bytes{job="node"})) * 100 > 85',
    for: '10s',
    severity: 'critical'
  },
  {
    alert: 'DiscoRaizLleno',
    title: 'Almacenamiento Crítico en Disco (> 80%)',
    desc: 'Previene caídas de bases de datos y logs llenos en la partición principal (/).',
    expr: '(1 - (node_filesystem_avail_bytes{job="node",mountpoint="/"} / node_filesystem_size_bytes{job="node",mountpoint="/"})) * 100 > 80',
    for: '10s',
    severity: 'warning'
  },
  {
    alert: 'CargaSistemaAlta',
    title: 'Cola de Procesos Elevada (Load > 2.0)',
    desc: 'Identifica cuellos de botella en CPU o espera de E/S en máquinas virtuales.',
    expr: 'node_load1{job="node"} > 2.0',
    for: '10s',
    severity: 'warning'
  },
  {
    alert: 'TraficoRedAlto',
    title: 'Tráfico de Red Anómalo (> 5 MB/s)',
    desc: 'Detecta transferencias masivas, descargas no autorizadas o saturación de ancho de banda.',
    expr: 'rate(node_network_receive_bytes_total{job="node",device!="lo"}[30s]) + rate(node_network_transmit_bytes_total{job="node",device!="lo"}[30s]) > 5242880',
    for: '10s',
    severity: 'warning'
  },
  {
    alert: 'ErroresPaquetesRed',
    title: 'Inestabilidad y Descarte de Paquetes de Red',
    desc: 'Avisa cuando las interfaces de red presentan pérdidas o errores de transmisión.',
    expr: 'rate(node_network_receive_drop_total{job="node",device!="lo"}[1m]) + rate(node_network_transmit_drop_total{job="node",device!="lo"}[1m]) > 1',
    for: '30s',
    severity: 'warning'
  }
];

function switchView(viewId, btnEl) {
  document.querySelectorAll('.uwe-view').forEach(v => v.classList.remove('active'));
  document.querySelectorAll('.uwe-tab').forEach(t => t.classList.remove('active'));
  document.getElementById('view-' + viewId).classList.add('active');
  if (btnEl) btnEl.classList.add('active');
  const names = {
    overview: 'Resumen Operativo de Infraestructura',
    monitors: 'Mapa Topológico e Inventario de Agentes Conectados',
    alarms: 'Gestión de Incidentes, Catálogo y Umbrales',
    reports: 'Centro de Reportes Históricos, Auditoría SLA y Bóveda',
    settings: 'Canales de Notificación y Despliegue de Agentes'
  };
  document.getElementById('uwe-breadcrumb').textContent = names[viewId] || '';
  if (viewId === 'overview') drawChart();
  if (viewId === 'reports') loadReportPreview();
}

function setAlarmFilter(sev, chipEl) {
  alarmFilter = sev;
  document.querySelectorAll('#alarm-chips .chip').forEach(c => c.classList.remove('active'));
  if (chipEl) chipEl.classList.add('active');
  renderAlarmsTable();
}

function showError(msg) {
  const el = document.getElementById('rule-error');
  if (!msg) { el.style.display = 'none'; el.textContent = ''; return; }
  el.textContent = msg;
  el.style.display = 'block';
}

function barColor(pct) {
  if (pct >= 85) return '#dc2626';
  if (pct >= 70) return '#d97706';
  return '#16a34a';
}

async function loadAll() {
  try {
    const q = selectedInstance ? `?instance=${encodeURIComponent(selectedInstance)}` : '';
    const r = await fetch('/api/status' + q);
    state = await r.json();
    historyCpu.push(state.metrics.cpu);
    historyRam.push(state.metrics.ram);
    if (historyCpu.length > 24) { historyCpu.shift(); historyRam.shift(); }

    syncHostSelector();
    renderOverview();
    renderTopologyMap();
    renderMonitors();
    renderAlarmsTable();
    renderCatalog();
    renderRulesTable();
    renderReportsHistory();
    syncChannelCheckboxes();
    if (document.activeElement.id !== 'wa-to') {
      document.getElementById('wa-to').value = state.wa_to || '';
    }
    document.getElementById('last-sync').textContent = 'Sincronizado: ' + new Date().toLocaleTimeString();
  } catch (e) {
    document.getElementById('last-sync').textContent = 'Reconectando con motor de métricas...';
  }
}

function renderOverview() {
  const m = state.metrics;
  const critCount = state.alerts.filter(a => a.severity === 'critical' && a.state === 'firing').length;
  const warnCount = state.alerts.filter(a => a.severity !== 'critical' && a.state === 'firing').length;
  const upTargets = state.targets.filter(t => t.status === 'Available').length;

  document.getElementById('cnt-crit').textContent = critCount;
  document.getElementById('cnt-warn').textContent = warnCount;
  document.getElementById('cnt-clear').textContent = upTargets;
  document.getElementById('cnt-rules').textContent = state.rules.length;

  document.getElementById('val-cpu').textContent = m.cpu + ' %';
  document.getElementById('bar-cpu').style.width = Math.min(100, m.cpu) + '%';
  document.getElementById('bar-cpu').style.background = barColor(m.cpu);

  document.getElementById('val-ram').textContent = m.ram + ' %';
  document.getElementById('bar-ram').style.width = Math.min(100, m.ram) + '%';
  document.getElementById('bar-ram').style.background = barColor(m.ram);

  document.getElementById('val-disk').textContent = m.disk + ' %';
  document.getElementById('bar-disk').style.width = Math.min(100, m.disk) + '%';
  document.getElementById('bar-disk').style.background = barColor(m.disk);

  document.getElementById('val-load').textContent = m.load;
  document.getElementById('val-net').textContent = `RX: ${m.net_rx_kb} KB/s | TX: ${m.net_tx_kb} KB/s`;
  drawChart();
}

function drawChart() {
  const canvas = document.getElementById('liveChart');
  if (!canvas || !canvas.offsetWidth) return;
  canvas.width = canvas.offsetWidth;
  const ctx = canvas.getContext('2d');
  const w = canvas.width, h = canvas.height;
  ctx.clearRect(0, 0, w, h);

  ctx.strokeStyle = '#e5e7eb';
  ctx.lineWidth = 1;
  [0.25, 0.5, 0.75].forEach(p => {
    ctx.beginPath(); ctx.moveTo(0, h * p); ctx.lineTo(w, h * p); ctx.stroke();
  });

  function plot(arr, color) {
    if (arr.length < 2) return;
    ctx.strokeStyle = color;
    ctx.lineWidth = 2.2;
    ctx.beginPath();
    arr.forEach((val, idx) => {
      const x = (idx / (Math.max(arr.length - 1, 1))) * (w - 10) + 5;
      const y = h - (Math.min(100, Math.max(0, val)) / 100) * (h - 12) - 6;
      if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    });
    ctx.stroke();
  }
  plot(historyRam, '#2563eb');
  plot(historyCpu, '#e85d2a');
}

function renderTopologyMap() {
  const box = document.getElementById('topology-map');
  if (!box) return;
  const targets = state.targets.length ? state.targets : [{ nodename: 'Lab-SO2-Prueba', instance: '127.0.0.1:9100', status: 'Available' }];
  const w = 760, h = 165;
  const cx = w / 2, cy = 38;
  let linesSvg = '';
  let nodesSvg = '';

  targets.forEach((t, idx) => {
    const step = w / (targets.length + 1);
    const nx = step * (idx + 1);
    const ny = 122;
    const isUp = t.status === 'Available';
    const strokeCol = isUp ? '#16a34a' : '#dc2626';
    linesSvg += `<line x1="${cx}" y1="${cy + 18}" x2="${nx}" y2="${ny - 20}" stroke="${strokeCol}" stroke-width="2.2" stroke-dasharray="${isUp ? '0' : '4,4'}" />`;
    nodesSvg += `
      <g transform="translate(${nx - 85}, ${ny - 20})">
        <rect width="170" height="44" rx="7" fill="#ffffff" stroke="${strokeCol}" stroke-width="2"/>
        <circle cx="14" cy="15" r="5" fill="${strokeCol}"/>
        <text x="25" y="19" font-size="11" font-weight="bold" fill="#111827">${t.nodename.slice(0, 18)}</text>
        <text x="25" y="34" font-size="9.5" fill="#6b7280">${t.instance}</text>
      </g>
    `;
  });

  box.innerHTML = `
    <svg viewBox="0 0 ${w} ${h}" style="width:100%;max-height:175px;display:block;">
      ${linesSvg}
      <g transform="translate(${cx - 105}, ${cy - 20})">
        <rect width="210" height="40" rx="8" fill="#1f252e" stroke="#e85d2a" stroke-width="2"/>
        <text x="105" y="17" text-anchor="middle" font-size="11" font-weight="bold" fill="#ffffff">ByteCraft Core Server</text>
        <text x="105" y="31" text-anchor="middle" font-size="9" fill="#9ca3af">Prometheus + Omnichannel Engine</text>
      </g>
      ${nodesSvg}
    </svg>
  `;
}

function renderMonitors() {
  const tb = document.getElementById('targets-body');
  if (!state.targets.length) {
    tb.innerHTML = '<tr><td colspan="6">No se detectaron agentes conectados.</td></tr>';
    return;
  }
  tb.innerHTML = state.targets.map(t => `
    <tr>
      <td><span class="badge-sev ${t.status === 'Available' ? 'sev-ok' : 'sev-critical'}">${t.status === 'Available' ? 'En Línea' : 'Sin Respuesta'}</span></td>
      <td><strong>${t.nodename}</strong></td>
      <td><code>${t.instance}</code></td>
      <td>${t.job}</td>
      <td>${t.os}</td>
      <td>${t.uptime}</td>
    </tr>
  `).join('');
}

function renderAlarmsTable() {
  const tb = document.getElementById('alarms-body');
  const filtered = state.alerts.filter(a => alarmFilter === 'all' || a.severity === alarmFilter);
  if (!filtered.length) {
    tb.innerHTML = `<tr><td colspan="5" style="color:#15803d;font-weight:600;">Operación Normal — Sin incidentes activos en esta categoría.</td></tr>`;
    return;
  }
  tb.innerHTML = filtered.map(a => `
    <tr>
      <td><span class="badge-sev ${a.severity === 'critical' ? 'sev-critical' : 'sev-warning'}">${a.severity}</span></td>
      <td><strong>${a.alertname}</strong></td>
      <td>${a.description || a.summary}</td>
      <td>${a.host}</td>
      <td><code>${a.instance}</code></td>
    </tr>
  `).join('');
}

function renderCatalog() {
  const grid = document.getElementById('catalog-grid');
  const activeNames = new Set(state.rules.map(r => r.alert));
  grid.innerHTML = SENSOR_CATALOG.map((item, idx) => {
    const isInstalled = activeNames.has(item.alert);
    return `
      <div class="sensor-pack ${isInstalled ? 'installed' : ''}">
        <div>
          <div class="pack-head">
            <span class="pack-title">${item.title}</span>
            <span class="badge-sev ${item.severity === 'critical' ? 'sev-critical' : 'sev-warning'}">${item.severity}</span>
          </div>
          <div class="pack-desc" style="margin-top:6px;">${item.desc}</div>
        </div>
        <div class="pack-actions">
          ${isInstalled
            ? `<span style="font-size:0.78rem;font-weight:700;color:#15803d;">✓ Activo en toda la flota</span>`
            : `<button class="btn-sm save" style="padding:5px 10px;" onclick="activatePreset(${idx}, false)">+ Activar por Defecto</button>
               <button class="btn-sm" onclick="activatePreset(${idx}, true)">Personalizar</button>`
          }
        </div>
      </div>
    `;
  }).join('');
}

async function activatePreset(catIdx, customize) {
  const item = SENSOR_CATALOG[catIdx];
  if (customize) {
    editIndex = -1;
    document.getElementById('editor-title').textContent = 'Personalizar Sensor del Catálogo';
    document.getElementById('r-name').value = item.alert;
    document.getElementById('r-desc').value = item.desc;
    document.getElementById('r-for').value = item.for;
    document.getElementById('r-sev').value = item.severity;
    document.getElementById('r-expr').value = item.expr;
    document.getElementById('advanced-editor').style.display = 'block';
    document.getElementById('advanced-editor').scrollIntoView({ behavior: 'smooth' });
    return;
  }
  const backup = [...state.rules];
  state.rules.push({
    alert: item.alert,
    expr: item.expr,
    for: item.for,
    severity: item.severity,
    description: item.desc
  });
  const ok = await syncRules();
  if (!ok) state.rules = backup;
}

function renderRulesTable() {
  const tb = document.getElementById('rules-body');
  const descMap = {};
  SENSOR_CATALOG.forEach(c => { descMap[c.alert] = c.desc; });

  tb.innerHTML = state.rules.map((r, i) => {
    const cleanDesc = (r.description && !r.description.includes('{{')) ? r.description : (descMap[r.alert] || 'Monitoreo continuo de umbral.');
    return `
      <tr>
        <td><strong>${r.alert}</strong></td>
        <td style="color:#374151;">${cleanDesc}</td>
        <td>${r.for}</td>
        <td><span class="badge-sev ${r.severity === 'critical' ? 'sev-critical' : 'sev-warning'}">${r.severity}</span></td>
        <td>
          <button class="btn-sm edit" onclick="startEdit(${i})">Configurar</button>
          <button class="btn-sm del" onclick="delRule(${i})">Quitar</button>
        </td>
      </tr>
    `;
  }).join('');
}

function toggleAdvancedForm() {
  cancelEdit();
  document.getElementById('editor-title').textContent = 'Crear Nuevo Sensor Personalizado';
  document.getElementById('advanced-editor').style.display = 'block';
}

function startEdit(idx) {
  showError('');
  editIndex = idx;
  const r = state.rules[idx];
  document.getElementById('editor-title').textContent = 'Configurar Sensor: ' + r.alert;
  document.getElementById('r-name').value = r.alert;
  document.getElementById('r-desc').value = r.description || '';
  document.getElementById('r-for').value = r.for;
  document.getElementById('r-sev').value = r.severity;
  document.getElementById('r-expr').value = r.expr;
  document.getElementById('advanced-editor').style.display = 'block';
  document.getElementById('advanced-editor').scrollIntoView({ behavior: 'smooth' });
}

function cancelEdit() {
  showError('');
  editIndex = -1;
  document.getElementById('r-name').value = '';
  document.getElementById('r-desc').value = '';
  document.getElementById('r-expr').value = '';
  document.getElementById('r-for').value = '10s';
  document.getElementById('advanced-editor').style.display = 'none';
}

async function saveRule() {
  showError('');
  const alert = document.getElementById('r-name').value.trim();
  const description = document.getElementById('r-desc').value.trim() || 'Regla personalizada de infraestructura.';
  const expr = document.getElementById('r-expr').value.trim();
  const dur = document.getElementById('r-for').value.trim() || '10s';
  const severity = document.getElementById('r-sev').value;

  if (!/^[A-Za-z][A-Za-z0-9_]*$/.test(alert)) {
    showError('El código debe iniciar con letra y usar solo letras, números o guion bajo.');
    return;
  }
  if (!/^\d+(s|m|h)$/.test(dur)) {
    showError('Ventana inválida. Usa formato como 10s, 30s o 5m.');
    return;
  }
  if (!expr) {
    showError('La expresión técnica no puede estar vacía.');
    return;
  }
  const backup = [...state.rules];
  const obj = { alert, expr, for: dur, severity, description };
  if (editIndex >= 0) state.rules[editIndex] = obj;
  else state.rules.push(obj);

  const ok = await syncRules();
  if (ok) cancelEdit();
  else state.rules = backup;
}

async function delRule(idx) {
  if (editIndex === idx) cancelEdit();
  const backup = [...state.rules];
  state.rules.splice(idx, 1);
  const ok = await syncRules();
  if (!ok) state.rules = backup;
}

async function syncRules() {
  const r = await fetch('/api/rules', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ rules: state.rules })
  });
  const d = await r.json();
  if (!r.ok || !d.ok) {
    showError(d.error || 'El motor de métricas rechazó la sintaxis de la regla.');
    return false;
  }
  state.rules = d.rules;
  renderCatalog();
  renderRulesTable();
  return true;
}

function selectPeriod(periodKey, chipEl) {
  selectedPeriod = periodKey;
  document.querySelectorAll('#period-chips .chip').forEach(c => c.classList.remove('active'));
  if (chipEl) chipEl.classList.add('active');
  loadReportPreview();
}

async function loadReportPreview() {
  const tb = document.getElementById('report-preview-body');
  if (!tb) return;
  const r = await fetch(`/api/reports/preview?period=${selectedPeriod}`);
  const d = await r.json();
  const s = d.summary;
  document.getElementById('preview-period-label').textContent = s.period_label;
  const rows = [
    ['Disponibilidad Global de Flota (SLA)', s.sla_pct + ' %', 'Objetivo >= 99.5%', s.sla_pct >= 99.0 ? 'Cumple SLA' : 'Degradado'],
    ['Uso de Procesador (CPU)', `Promedio: ${s.cpu_avg}%`, `Pico: ${s.cpu_max}%`, s.cpu_avg < 85 ? 'Óptimo' : 'Saturado'],
    ['Uso de Memoria RAM', `Promedio: ${s.ram_avg}%`, `Pico: ${s.ram_max}%`, s.ram_avg < 85 ? 'Óptimo' : 'Saturado'],
    ['Almacenamiento Raíz (/)', `Actual: ${s.disk_cur}%`, 'Umbral: 80%', s.disk_cur < 80 ? 'Óptimo' : 'Advertencia'],
    ['Tráfico de Red Combinado', `RX: ${s.net_rx_kb} KB/s`, `TX: ${s.net_tx_kb} KB/s`, 'Estable']
  ];
  tb.innerHTML = rows.map(row => `
    <tr>
      <td><strong>${row[0]}</strong></td>
      <td>${row[1]}</td>
      <td>${row[2]}</td>
      <td><span class="badge-sev ${row[3].includes('Óptimo') || row[3].includes('Cumple') || row[3].includes('Estable') ? 'sev-ok' : 'sev-warning'}">${row[3]}</span></td>
    </tr>
  `).join('');
}

async function createReport(fmt) {
  const msg = document.getElementById('rep-status');
  msg.textContent = 'Generando y almacenando reporte histórico...';
  const r = await fetch('/api/reports/generate', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ period: selectedPeriod, format: fmt })
  });
  const d = await r.json();
  if (d.ok && d.report) {
    state.reports_history = d.history || [];
    renderReportsHistory();
    syncChannelCheckboxes();
    msg.textContent = `✓ Reporte ${d.report.id} (${d.report.format}) guardado en bóveda y descargado.`;
    window.location.href = `/api/reports/file/${d.report.filename}`;
  }
}

async function deleteStoredReport(filename) {
  const r = await fetch('/api/reports/delete', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ filename })
  });
  const d = await r.json();
  if (d.ok) {
    state.reports_history = d.history || [];
    renderReportsHistory();
    syncChannelCheckboxes();
  }
}

function renderReportsHistory() {
  const tb = document.getElementById('reports-history-body');
  if (!tb) return;
  if (!state.reports_history || !state.reports_history.length) {
    tb.innerHTML = '<tr><td colspan="7" style="color:#6b7280;">Aún no hay reportes archivados. Genera tu primer reporte arriba.</td></tr>';
    return;
  }
  tb.innerHTML = state.reports_history.map(rep => `
    <tr>
      <td><code>${rep.id}</code></td>
      <td>${rep.created_at}</td>
      <td>${rep.period}</td>
      <td><span class="badge-sev sev-info">${rep.format}</span></td>
      <td><strong>${rep.sla}</strong></td>
      <td>${rep.size_kb} KB</td>
      <td>
        <a class="btn-sm save" style="text-decoration:none;display:inline-block;" href="/api/reports/file/${rep.filename}">Descargar</a>
        <button class="btn-sm del" onclick="deleteStoredReport('${rep.filename}')">Eliminar</button>
      </td>
    </tr>
  `).join('');
}

async function saveWa() {
  const wa_to = document.getElementById('wa-to').value.trim();
  const r = await fetch('/api/channels', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ wa_to })
  });
  const d = await r.json();
  document.getElementById('wa-msg').textContent = d.ok
    ? 'Destinatario WhatsApp guardado correctamente.'
    : 'Error al actualizar número.';
}

loadAll();
loadReportPreview();
setInterval(loadAll, 5000);


function syncHostSelector() {
  const sel = document.getElementById("host-selector");
  if (!sel) return;
  const nodeTargets = state.targets.filter(t => t.job === "node" || t.instance.includes(":9100"));
  const currentVal = selectedInstance;
  let opts = `<option value="">Toda la Flota (${nodeTargets.length} ${nodeTargets.length === 1 ? "VM" : "VMs"})</option>`;
  nodeTargets.forEach(t => {
    opts += `<option value="${t.instance}" ${t.instance === currentVal ? "selected" : ""}>${t.nodename} (${t.instance})</option>`;
  });
  sel.innerHTML = opts;
  updateHostBanner(nodeTargets);
}

function updateHostBanner(nodeTargets) {
  const banner = document.getElementById("selected-host-banner");
  if (!banner) return;
  if (!selectedInstance) {
    document.getElementById("sel-name").textContent = "Flota Consolidada";
    document.getElementById("sel-ip").textContent = nodeTargets.map(t => t.instance).join(", ") || "127.0.0.1:9100";
    document.getElementById("sel-os").textContent = nodeTargets[0] ? nodeTargets[0].os : "Linux";
    document.getElementById("sel-uptime").textContent = nodeTargets[0] ? nodeTargets[0].uptime : "Activo";
    banner.style.borderLeftColor = "#2563eb";
    return;
  }
  const host = nodeTargets.find(t => t.instance === selectedInstance);
  if (host) {
    document.getElementById("sel-name").textContent = host.nodename;
    document.getElementById("sel-ip").textContent = host.instance;
    document.getElementById("sel-os").textContent = host.os;
    document.getElementById("sel-uptime").textContent = host.uptime;
    const badge = document.getElementById("sel-badge");
    const isUp = host.status === "Available";
    badge.textContent = isUp ? "EN LÍNEA" : "SIN RESPUESTA";
    badge.className = "badge-sev " + (isUp ? "sev-ok" : "sev-critical");
    banner.style.borderLeftColor = isUp ? "#16a34a" : "#dc2626";
  }
}

function onHostChange() {
  const sel = document.getElementById("host-selector");
  selectedInstance = sel ? sel.value : "";
  historyCpu = [];
  historyRam = [];
  loadAll();
}


function syncChannelCheckboxes() {
  const c = state.channels_enabled || { telegram: true, whatsapp: true, discord: true };
  ["telegram", "whatsapp", "discord"].forEach(k => {
    const chk = document.getElementById("chk-" + k);
    const lbl = document.getElementById("lbl-" + k);
    if (chk) chk.checked = !!c[k];
    if (lbl) {
      lbl.textContent = c[k] ? "Activo" : "Pausado";
      lbl.className = "badge-sev " + (c[k] ? "sev-ok" : "sev-warning");
    }
  });
}

async function toggleChannels() {
  const payload = {
    telegram: document.getElementById("chk-telegram").checked,
    whatsapp: document.getElementById("chk-whatsapp").checked,
    discord: document.getElementById("chk-discord").checked
  };
  const r = await fetch("/api/channels", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  const d = await r.json();
  if (d.ok) {
    state.channels_enabled = d.channels_enabled;
    syncChannelCheckboxes();
    document.getElementById("wa-msg").textContent = "Preferencia de canales de alerta actualizada.";
  }
}
