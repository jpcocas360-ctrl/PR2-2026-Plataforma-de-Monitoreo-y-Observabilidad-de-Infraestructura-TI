# Registro de Validación MVP — Plataforma de Monitoreo TI

- **Fecha de ejecución:** 06 de diciembre de 2026
- **Entorno de prueba:** VM Ubuntu 26.04 LTS en VMware Workstation (`192.168.66.129`, 4 GB RAM, red NAT)
- **Responsable de ejecución:** Nathan Ezequias Torrico

## 1. Despliegue del Stack
Se verificó el levantamiento modular de los 4 servicios en Docker Compose (`prometheus`, `grafana`, `node-exporter`, `alertmanager`) enlazados localmente a `127.0.0.1` y accesibles desde el host Windows mediante túnel SSH cifrado.

## 2. Prueba de Estrés y Ciclo Completo de Alerta (`CPUAlta`)
- **Herramienta utilizada:** `stress-ng --cpu 0 --cpu-load 100 --timeout 8m --metrics-brief`
- **Umbral configurado:** Uso de CPU > 85% sostenido durante 5 minutos.

| Hora (UTC-4) | Evento observado | Evidencia visual |
| :--- | :--- | :--- |
| `21:13` | Inicio de carga al 100% en todos los núcleos virtuales de Ubuntu. | Curva de CPU sube de ~5% a 100% en Grafana (`ByteCraft \| Infraestructura TI`). |
| `21:18` | Regla `CPUAlta` cambia a estado **`FIRING`** en Prometheus (`100.0%`). | Captura de `/alerts` en `localhost:9090` y notificación `firing` recibida en Telegram. |
| `21:23` | Finalización de carga (`stress-ng`) y caída de uso de CPU. | Alerta vuelve a verde (`INACTIVE`) en Prometheus y Telegram recibe aviso `resolved`. |

## 3. Conclusión
Se valida el flujo de observabilidad y alerta temprana de extremo a extremo (`Node Exporter → Prometheus → Alertmanager → Telegram`) sin exposición de puertos administrativos a redes externas.
