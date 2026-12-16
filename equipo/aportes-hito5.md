# Aportes del equipo - Hito 5

Estado al 16 de diciembre de 2026. Registro de aportes funcionales para revisar entre los tres integrantes. Los roles inicialmente asignados se conservan en los archivos individuales de esta carpeta; aquí se describen las actividades de cierre, su evidencia y lo que falta validar. No se asignan porcentajes ni se equipara el número de commits con la participación.

| Integrante | Aporte al cierre | Evidencia o estado | Parte de exposición |
| --- | --- | --- | --- |
| Juan Gabriel Ortega Orellana (Gabokino) | Documentación y preparación de la presentación; despliegue independiente de ByteCraft en Ubuntu 26.04 LTS / VirtualBox; configuración de Docker Compose y túnel SSH; ejecución de prueba controlada de CPU. | Según las capturas del 16/12, cinco contenedores activos, portal accesible, Prometheus con node y prometheus en UP y prueba stress-ng completada (2 trabajadores, 0 fallos). Pendiente adjuntar capturas al repositorio y comprobar gráficas/alertas de su prueba. | 1-5 |
| Juan Pablo Coca Soliz (jpcocas360-ctrl) | Preparación de máquinas virtuales cliente para ampliar el monitoreo; apoyo en red y registro de agentes en el servidor maestro; preparación de la explicación de la arquitectura. | Preparación reportada por el equipo. Pendiente confirmar número de VM, comunicación efectiva y capturas de targets node en UP en el servidor maestro. | 6-10 |
| Nathan Ezequiaz Torrico | Implementación del entorno principal de ByteCraft con portal, Prometheus, Grafana, Node Exporter y Alertmanager; documentación de arquitectura y navegación; validación de alertas y recuperación. | [Registro MVP del 06/12](../docs/pruebas/registro-mvp.md), [evidencias de prueba](../docs/pruebas/) y [README](../README.md). Pendiente validar la incorporación de agentes externos y la identificación de hosts en alertas. | 11-15 |

## Integración final
- Nathan mantiene el servidor maestro y demuestra el flujo de métricas, visualización, alertas y reportes.
- Juan Pablo prepara nodos cliente con sus agentes; se valida que el Prometheus central consulte cada IP autorizada y muestre instancias separadas.
- Gabriel mantiene su despliegue independiente como contingencia manual. Puede demostrar los servicios locales aunque el maestro no esté disponible. No se ha implementado réplica de bases de datos ni conmutación automática.

Antes de la defensa, confirmar entre los tres integrantes este registro y adjuntar solo evidencias reales, sin credenciales ni identificadores de notificación. Si la integración de varias VM todavía no se ha ejecutado, presentarla como siguiente prueba, no como resultado ya verificado.

## Registro del segundo despliegue (16/12/2026)

- Entorno: PC Windows con VirtualBox, VM PCvirtual, Ubuntu 26.04 LTS. Se recuperó el acceso al sistema, se amplió el volumen lógico raíz de 12 a 22 GB aproximadamente, y se configuraron red NAT y SSH para administración desde Windows.
- Se clonó el repositorio en `bytecraft`, se preparó el archivo `.env` local (sin publicar credenciales) y se inició la pila con `docker compose -f docker-compose.yml -f docker-compose.portal.yml up -d`.
- Se comprobaron los cinco contenedores (Node Exporter, Prometheus, Grafana, Alertmanager y portal SaaS), el acceso local por túnel SSH y los dos targets UP (agente local y Prometheus; una VM). El portal mostró CPU, RAM, disco y actividad de red.
- Prueba controlada: `stress-ng --cpu 2 --cpu-load 100 --timeout 60s`; resultado registrado: 2 trabajadores completados, 0 fallos, duración total 1 min 12,91 s. Pendiente verificar la gráfica y el ciclo de alerta de esta ejecución. No se configuraron ni validaron canales externos desde esta instalación secundaria.
- La configuración base incluye cinco reglas activas: CPU >85 %, RAM >85 %, disco raíz >80 %, carga media de 1 min >2,0 y tráfico RX+TX >5 242 880 B/s por interfaz distinta de loopback; condición sostenida 10 s y evaluada cada 5 s. El catálogo también ofrece descartes de paquetes como sensor opcional (no activo en el archivo base). Ver [reglas](../infra/prometheus/alert_rules.yml) y [configuración](../infra/prometheus/prometheus.yml).
- Contingencia: el despliegue secundario es independiente y permite demostrar el sistema localmente si el maestro no está disponible. No equivale a respaldo de históricos sincronizado, ni a alta disponibilidad. La incorporación de agentes de Juan Pablo al maestro se valida cuando las instancias remotas aparezcan UP; no confundir los servicios locales con máquinas distintas.
