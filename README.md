<div align="center">
  <h1>ByteCraft Infrastructure Manager</h1>
  <p><strong>Plataforma de monitoreo para máquinas virtuales y servidores con gestión de sensores, gestión de alertas y reportes</strong></p>

  <p>
    <a href="#instalación"><strong>Despliegue »</strong></a>
    .
    <a href="#arquitectura-y-diseño">Arquitectura »</a>
    .
    <a href="#monitores-de-pago-vs-bytecraft">Ventajas de usar ByteCraft »</a>
    
  </p>

  <p>
    <img src="https://img.shields.io/badge/Docker-Compose-2496ED?style=flat-square&logo=docker&logoColor=white" alt="Docker" />
    <img src="https://img.shields.io/badge/Prometheus-Alerting-E6522C?style=flat-square&logo=prometheus&logoColor=white" alt="Prometheus" />
    <img src="https://img.shields.io/badge/Grafana-Dashboards-F46800?style=flat-square&logo=grafana&logoColor=white" alt="Grafana" />
    <img src="https://img.shields.io/badge/Alertas-WhatsApp%20%7C%20Telegram%20%7C%20Discord-25D366?style=flat-square" alt="Omnicanal" />
    <img src="https://img.shields.io/badge/Metodología-UWE-1F252E?style=flat-square" alt="UWE" />
    
  </p>
  <!--IMAGEN PRINCIPAL DEL OVERVIEW DEL PORTAL-->
  <div align="center">
    <img width="1366" height="699" alt="image" src="https://github.com/user-attachments/assets/a285401e-9c68-4ec7-8b53-e9b055cd0b5a" />
  </div>  
</div>

## Sistemas Operativos Soportados

<p align="center">
  <!--<img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/windows8/windows8-original.svg" width="55" height="55" alt="Windows" title="Windows 10 / 11 / Server" />
  &nbsp;&nbsp;&nbsp;-->
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/linux/linux-original.svg" width="55" height="55" alt="Linux" title="Linux Multi-Distro" />
  &nbsp;&nbsp;&nbsp;
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/ubuntu/ubuntu-plain.svg" width="50" height="50" alt="Ubuntu" title="Ubuntu" />
  &nbsp;&nbsp;&nbsp;
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/debian/debian-original.svg" width="50" height="50" alt="Debian" title="Debian" />
  &nbsp;&nbsp;&nbsp;
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/fedora/fedora-original.svg" width="50" height="50" alt="Fedora" title="Fedora / RHEL" />
  &nbsp;&nbsp;&nbsp;
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/archlinux/archlinux-original.svg" width="50" height="50" alt="Arch Linux" title="Arch Linux" />
</p>

<p align="center">
  <strong>Compatible con imágenes ISO de cualquier distribución Linux</strong> (Ubuntu, Debian, Fedora, CentOS/RHEL, Arch, etc.) mediante agentes ligeros.
</p>

## ¿Qué es ByteCraft Infrastructure Manager?

**ByteCraft Infrastructure Manager** es una solución opensource de monitoreo y observabilidad de infraestructura TI diseñada para **PyMEs, laboratorios universitarios y equipos de operaciones** que necesitan vigilar sus servidores Linux y máquinas virtuales sin contratar un servicio de pago ni configurar paneles complejos en cada equipo.

* **Sensores a 1 Clic:** Catálogo listo para usar (CPU, RAM, Disco, Load Average, Tráfico de Red y Pérdida de Paquetes) con validación sintáctica automática y recarga en caliente.
* **Alertas Omnicanal Reales:** Notificaciones instantáneas de incidente (`FIRING`) y recuperación (`RESOLVED`) enviadas simultáneamente a **Meta WhatsApp Cloud API**, **Telegram** y **Discord**, con control individual por canal.
* **Bóveda Histórica de Reportes SLA:** Generación y almacenamiento persistente de auditorías diarias (`24h`), mensuales (`30d`) y anuales (`365d`) en formatos **PDF ejecutivo**, **CSV (Excel)** y **JSON**.
* **Arquitectura Desacoplada:** Un único servidor central recopila métricas de toda la flota mediante agentes ligeros (`node-exporter`) de bajo consumo.

---

## Recorrido Visual por la Plataforma

### 1. Topología de Flota e Inventario de Agentes (`Monitors`)
Visualización dinámica en estrella del servidor maestro conectado en tiempo real con cada máquina virtual o nodo cliente registrado.

<img width="1366" height="700" alt="image" src="https://github.com/user-attachments/assets/d48edde9-f97b-40b9-9d23-7243d02eee2f" />


### 2. Catálogo de Sensores y Consola de Incidentes (`Alarms & Thresholds`)
Activación inmediata de reglas preconfiguradas para toda la flota o creación de sensores personalizados con validación automática.

<img width="1366" height="700" alt="image" src="https://github.com/user-attachments/assets/33626fe2-8003-4f38-8468-9fff7062a13b" />
<img width="1366" height="704" alt="image" src="https://github.com/user-attachments/assets/671b59b0-7935-44c1-aa2e-f0b5b981d743" />


### 3. Centro de Auditoría y Bóveda Histórica (`Reports`)
Cálculo automático de disponibilidad (`SLA %`), vista previa consolidada y almacenamiento persistente para auditorías gerenciales.

<!-- [CAPTURA DE LA PESTAÑA REPORTS Y SU HISTORIAL] -->
<img width="1364" height="702" alt="image" src="https://github.com/user-attachments/assets/44c7e25e-3132-4fad-840c-311d35033f5a" />
<img width="1366" height="695" alt="image" src="https://github.com/user-attachments/assets/66d53534-257e-40bb-8b5a-93864d449bde" />


### 4. Notificaciones Móviles Omnicanal (`WhatsApp / Telegram / Discord`)
Evidencia de disparo y resolución automática de alertas en tiempo real tras pruebas de estrés de CPU y carga del sistema.

<!-- [CAPTURA DE LAS ALERTAS RECIBIDAS EN WHATSAPP / DISCORD / TELEGRAM] -->
<img width="929" height="736" alt="image" src="https://github.com/user-attachments/assets/7fcb85b7-81b8-4cbe-b796-c312c1c26128" />
<img width="1293" height="724" alt="image" src="https://github.com/user-attachments/assets/b3185d2e-b64a-4b74-8dfb-6abdde633bbb" />
<img width="1366" height="740" alt="image" src="https://github.com/user-attachments/assets/77a534f9-2df0-445c-8823-d6bd6b8dd925" />



## Arquitectura y diseño

El diseño de la interfaz y los flujos de navegación siguen la metodología **UWE (UML-based Web Engineering)**, separando el plano de control del usuario (Portal SaaS) del plano de recolección de métricas y enrutamiento de alertas.

### Diagrama de Despliegue (Infraestructura Central y Nodos Cliente)

<!-- [PEGAR AQUÍ IMAGEN O BLOQUE ```plantuml DEL DIAGRAMA DE DESPLIEGUE] -->
<img width="1000" height="1037" alt="image" src="https://github.com/user-attachments/assets/b1db292c-2751-454d-a961-b1f7016028fa" />


### Diagrama de Navegación y Escenario UWE

<!-- [PEGAR AQUÍ IMAGEN O BLOQUE ```plantuml DEL DIAGRAMA DE NAVEGACIÓN UWE] -->
<img width="1162" height="210" alt="image" src="https://github.com/user-attachments/assets/61a359c0-e70b-4b14-8e4d-aee6e861f225" />

## Instalación

1. Clonar el repositorio en el servidor maestro (Ubuntu/Debian con Docker):
   ```bash
   git clone https://github.com/jpcocas360-ctrl/PR2-2026-Plataforma-de-Monitoreo-y-Observabilidad-de-Infraestructura-TI.git
   cd PR2-2026-Plataforma-de-Monitoreo-y-Observabilidad-de-Infraestructura-TI/infra
   ```
2. Configurar credenciales de canales omnicanal:
   ```bash
   mkdir -p local
   ```
   ```bash
   cp .env.example local/telegram.env
   ```
3. Editar local/telegram.env y local/wa.env con los tokens de Telegram, Discord y Meta WhatsApp API
Levantar la pila completa de observabilidad y el Portal SaaS:
    ```bash
    docker compose -f docker-compose.yml -f docker-compose.telegram.yml -f docker-compose.portal.yml up -d
    ```
4. Conectar desde tu estación de trabajo Windows (Túnel Seguro SSH) ejecutando el script incluido *infra/conectar_portal_windows.bat* y abrir en el navegador:

Portal ByteCraft SaaS:
   ```bash
   http://localhost:8080
   ```
Dashboards Históricos Grafana: 
   ```bash    
    http://localhost:3000
   ```
## Incorporar Nuevos Servidores o VMs Cliente
En cada máquina virtual o servidor Linux que se desee monitorear (en la misma red LAN/Bridged o mediante VPN Tailscale/WireGuard):
```bash
    curl -sSL http://<IP_SERVIDOR_MAESTRO>:8080/install.sh | sudo bash
```
## Monitores de pago vs. ByteCraft

| Servicio | Monitores de pago | ByteCraft |
| :--- | :---: | :---: |
| Monitoreo en tiempo real (CPU, RAM, Disco, Red) | Limitado | ✅ |
| Gestión de Sensores  | Limitado | ✅ Ilimitado y personalizables con PromQL|
| Alertas | Limitado | ✅ Incluye whatsapp, telegram y discord |
| Reportes | Limitado | ✅ Ilimitados|
| Acceso al código fuente | Privado | ✅ Opensource |
| Soporte multiplataforma (Linux Multi-Distro) | Limitado / Según plan | ✅ Cualquier distro Linux |
---

## Equipo de Desarrollo

* **Equipo:** ByteCraft Solutions
* **Asignatura:** Sistemas Operativos 2 — Gestión 2026
* **Integrantes:**
*   · Nathan E. Torrico T.
*   · Juan Pablo Coca - jpcocas360-ctrl
*   · Juan Gabriel Ortega - Gabokino
