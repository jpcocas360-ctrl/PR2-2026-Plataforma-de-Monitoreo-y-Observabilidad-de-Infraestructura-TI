# Aportes del equipo - Hito 5

Estado al 16 de diciembre de 2026. Registro de aportes funcionales para revisar entre los tres integrantes. Los roles inicialmente asignados se conservan en los archivos individuales de esta carpeta; aquí se describen las actividades de cierre, su evidencia y lo que falta validar. No se asignan porcentajes ni se equipara el número de commits con la participación.

| Integrante | Aporte al cierre | Evidencia o estado | Parte de exposición |
| --- | --- | --- | --- |
| Juan Gabriel Ortega Orellana (Gabokino) | Documentación y preparación de la presentación; despliegue independiente de ByteCraft en Ubuntu 26.04 LTS / VirtualBox; configuración de Docker Compose y túnel SSH; ejecución de prueba controlada de CPU e integración de tres máquinas virtuales en su instancia secundaria. | El 16/12 se verificaron los cinco contenedores, la prueba stress-ng (2 trabajadores, 0 fallos) y el inventario del portal con tres VM y Prometheus en línea a las 16:36. Pendiente comprobar gráficas y alertas de la prueba de carga. | 1-6 |
| Juan Pablo Coca Soliz (jpcocas360-ctrl) | Preparación de máquinas virtuales cliente para ampliar el monitoreo; apoyo en red y registro de agentes en el servidor maestro; preparación de la explicación de la arquitectura. | Una VM cliente (ubuntito) quedó registrada en la instancia de Nathan y fue verificada en el Prometheus y el inventario de Gabriel. Pendiente confirmar la lista completa de targets UP del maestro. | 7-12 |
| Nathan Ezequiaz Torrico | Implementación del entorno principal de ByteCraft con portal, Prometheus, Grafana, Node Exporter y Alertmanager; documentación de arquitectura y navegación; validación de alertas y recuperación. | [Registro MVP del 06/12](../docs/pruebas/registro-mvp.md), [evidencias de prueba](../docs/pruebas/) y [README](../README.md). Recibió métricas del agente de Gabriel y su API respondió ok:true al registro. El agente de Nathan también aparece en línea en el portal de Gabriel. Pendiente verificar todos los targets UP del maestro y la identificación de hosts en alertas. | 13-18 |

## Integración final
- Nathan mantiene el servidor maestro y demuestra el flujo de métricas, visualización, alertas y reportes.
- Juan Pablo prepara su VM cliente con Node Exporter; Gabriel comprobó que las tres máquinas proporcionan métricas a su instancia y Nathan recibió y registró el agente de Gabriel.
- Gabriel mantiene su despliegue independiente como contingencia manual. Puede demostrar los servicios locales aunque el maestro no esté disponible. No se ha implementado réplica de bases de datos ni conmutación automática.

Antes de la defensa, confirmar entre los tres integrantes este registro y adjuntar solo evidencias reales, sin credenciales ni identificadores de notificación. La integración comprobada se distingue de las pruebas aún pendientes de alertas, reportes y disponibilidad.

## Registro del segundo despliegue (16/12/2026)

- Entorno: PC Windows con VirtualBox, VM PCvirtual, Ubuntu 26.04 LTS. Se recuperó el acceso al sistema, se amplió el volumen lógico raíz de 12 a 22 GB aproximadamente, y se configuraron red NAT y SSH para administración desde Windows.
- Se clonó el repositorio en `bytecraft`, se preparó el archivo `.env` local (sin publicar credenciales) y se inició la pila con `docker compose -f docker-compose.yml -f docker-compose.portal.yml up -d`.
- Se comprobaron los cinco contenedores (Node Exporter, Prometheus, Grafana, Alertmanager y portal SaaS), el acceso local por túnel SSH y los dos targets UP (agente local y Prometheus; una VM). El portal mostró CPU, RAM, disco y actividad de red.
- Prueba controlada: `stress-ng --cpu 2 --cpu-load 100 --timeout 60s`; resultado registrado: 2 trabajadores completados, 0 fallos, duración total 1 min 12,91 s. Pendiente verificar la gráfica y el ciclo de alerta de esta ejecución. No se configuraron ni validaron canales externos desde esta instalación secundaria.
- La configuración base incluye cinco reglas activas: CPU >85 %, RAM >85 %, disco raíz >80 %, carga media de 1 min >2,0 y tráfico RX+TX >5 242 880 B/s por interfaz distinta de loopback; condición sostenida 10 s y evaluada cada 5 s. El catálogo también ofrece descartes de paquetes como sensor opcional (no activo en el archivo base). Ver [reglas](../infra/prometheus/alert_rules.yml) y [configuración](../infra/prometheus/prometheus.yml).
- Contingencia: el despliegue secundario es independiente y permite demostrar el sistema localmente si el maestro no está disponible. No equivale a respaldo de históricos sincronizado, ni a alta disponibilidad. No confundir los servicios locales con máquinas distintas; el estado completo de los destinos en el maestro debe comprobarse por separado.

## Validación de integración en laboratorio (16/12/2026)

- Se utilizó la red local Ethernet del laboratorio. Gabriel conservó NAT para su túnel SSH y añadió un adaptador puente para la comunicación entre máquinas virtuales.
- Juan Pablo configuró Node Exporter en su VM cliente. Gabriel agregó el destino a Prometheus y comprobó el estado UP del agente remoto.
- Nathan y Gabriel añadieron agentes temporales en sus interfaces de red del laboratorio sin sustituir los recolectores que escuchan en localhost. Se limitaron las conexiones remotas a los servidores de monitoreo correspondientes mediante reglas específicas.
- Nathan recibió métricas HTTP del agente de Gabriel y obtuvo una respuesta `ok: true` de su API al registrar el equipo. El registro de la VM cliente de Juan Pablo también fue comunicado por el equipo.
- Gabriel incorporó el destino de Nathan, validó y recargó la configuración de Prometheus. En la captura del portal Monitors, sincronizada a las 16:36, los hosts pcvirtual (Gabriel), ubuntito (Juan Pablo) y nathan, además del motor Prometheus, aparecen EN LÍNEA. Son **tres máquinas virtuales y cuatro destinos**, no cuatro máquinas.
- Resultado: se comprobó monitoreo remoto de múltiples equipos desde la instancia secundaria, así como conectividad y registro de Gabriel en la instancia principal. Queda documentar una captura equivalente del maestro y validar el disparo y la resolución de alertas por host. No se demostró sincronización de históricos ni failover automático.
- Las direcciones privadas asignadas por DHCP, los tokens y las credenciales no se publican en este registro. Conservar las capturas originales como evidencia interna del equipo.

## Evidencia técnica y reparto ampliado de la defensa (16/12/2026)

La captura de Prometheus Targets de las 16:42 confirmó **3/3 destinos Node Exporter UP** y **1/1 destino Prometheus UP**, en concordancia con el inventario Monitors de las 16:36. Los tres hosts Linux se distinguen del propio motor Prometheus. Son resultados de la instancia secundaria de Gabriel en la red Ethernet del laboratorio. Las pruebas de notificación por host remoto y la sincronización de históricos siguen pendientes.

| Integrante | Diapositivas | Temas |
| --- | --- | --- |
| Juan Gabriel Ortega | 1-6 | Presentación, problemática, prueba inicial, notificación, objetivos, portal y segundo despliegue. |
| Juan Pablo Coca | 7-12 | Servicios, arquitectura, red Ethernet, navegación UWE, sensores y evidencia del inventario de tres máquinas. |
| Nathan Torrico | 13-18 | Reglas de alerta, reportes, prueba original de CPU, evidencia de Targets, demostración y conclusiones. |

La presentación actualizada incluye las dos capturas reales de Monitors y Targets. Se mantienen las capturas de la demostración inicial para distinguir el ensayo previo de la validación multi-VM del 16 de diciembre. Las capturas originales se conservan como evidencia interna; no se publican direcciones privadas, credenciales ni tokens.
