# MVP de monitoreo — ByteCraft Solutions

Esta implementación integra Prometheus, Node Exporter, Grafana y Alertmanager sobre **Ubuntu Server 24.04** en la VM de prueba. El dashboard se provisiona automáticamente y la regla CPUAlta se evalúa cada 15 segundos. Las configuraciones están preparadas para desplegarse; la ejecución y las evidencias deben verificarse en la VM del equipo.

## 1. Requisitos y arranque (Fases 5–7)

Desde una terminal Ubuntu de la VM, con Docker Engine y el complemento Docker Compose v2 instalados:

```bash
docker --version
docker compose version
git clone https://github.com/jpcocas360-ctrl/PR2-2026-Plataforma-de-Monitoreo-y-Observabilidad-de-Infraestructura-TI.git
cd PR2-2026-Plataforma-de-Monitoreo-y-Observabilidad-de-Infraestructura-TI/infra
cp .env.example .env
chmod 600 .env
nano .env
```

Escribe una contraseña propia, larga y sin espacios, en GRAFANA_ADMIN_PASSWORD. Si ya se creó el volumen de Grafana, cambiar .env no cambia automáticamente una contraseña existente.

```bash
docker compose config --quiet
docker compose pull
docker compose run --rm --no-deps --entrypoint /bin/promtool prometheus check config /etc/prometheus/prometheus.yml
docker compose run --rm --no-deps --entrypoint /bin/amtool alertmanager check-config /etc/alertmanager/alertmanager.yml
docker compose up -d
docker compose ps
```

Si no tienes permisos para Docker, solicita al administrador que configure el acceso; no cambies permisos del socket a 777.

## 2. Acceso desde tu PC

Por seguridad, los servicios escuchan solo en la interfaz local de la VM. Desde PowerShell (Windows) o una terminal local, abre un túnel SSH y deja esa terminal abierta:

```bash
ssh -N -L 3000:127.0.0.1:3000 -L 9090:127.0.0.1:9090 -L 9093:127.0.0.1:9093 USUARIO@IP_VM
```

Sustituye USUARIO e IP_VM por los datos reales del laboratorio. En el navegador de tu PC:

| Servicio | Dirección |
|---|---|
| Grafana | http://localhost:3000 |
| Prometheus (targets) | http://localhost:9090/targets |
| Prometheus (alertas) | http://localhost:9090/alerts |
| Alertmanager | http://localhost:9093 |

Ingresa a Grafana como admin con la contraseña de .env. Abre Dashboards > ByteCraft Solutions > ByteCraft \| Infraestructura TI. Espera al menos dos minutos para que las consultas de tasa tengan muestras. Prometheus debe mostrar el target node como UP.

## 3. Habilitar Telegram (Fase 8)

El arranque normal funciona sin Telegram; la regla se evalúa y Alertmanager muestra las alertas localmente. Para notificaciones reales, usa el bot autorizado ByteCraft_AlertBot. Inicia conversación con el bot desde la cuenta o grupo de destino; necesitas el token y el chat ID real que proporcione el responsable.

```bash
bash scripts/configurar-telegram.sh
docker compose -f docker-compose.yml -f docker-compose.telegram.yml config --quiet
docker compose -f docker-compose.yml -f docker-compose.telegram.yml run --rm --no-deps --entrypoint /bin/amtool alertmanager check-config /etc/alertmanager/alertmanager.yml
docker compose -f docker-compose.yml -f docker-compose.telegram.yml up -d
```

El script guarda los datos en infra/local/, excluido de Git. No copies los secretos en el README, capturas ni commits. El acceso saliente HTTPS hacia Telegram debe estar permitido.

## 4. Pruebas de aceptación

| Prueba | Acción | Resultado esperado |
|---|---|---|
| Servicios | docker compose ps | 4 servicios en ejecución |
| Métricas | Prometheus /targets | node en estado UP |
| Dashboard | Abrir Grafana | CPU, RAM, disco y red con datos reales |
| Persistencia | docker compose restart | Dashboard y datos históricos conservados |
| Alerta | Carga de CPU controlada | CPUAlta pasa de Pending a Firing y aparece en Alertmanager |
| Telegram | Configurar bot y repetir prueba | Notificación de alerta y posterior resolución |
| Repetibilidad | Otro integrante clona y sigue este manual | Despliegue independiente correcto |

Para la alerta, únicamente en la VM de prueba con autorización y después de comprobar los recursos:

```bash
sudo apt update
sudo apt install stress-ng
stress-ng --cpu 0 --cpu-load 100 --timeout 8m --metrics-brief
```

Detén con Ctrl+C si afecta otros servicios. La consulta promedia dos minutos de métricas y requiere superar 85% durante cinco minutos continuos; por eso el tiempo total puede superar cinco minutos. Captura Grafana, Prometheus Alerts y el mensaje de Telegram, sin mostrar tokens.

## 5. Diagnóstico y parada

```bash
docker compose logs --tail=50
curl -f http://127.0.0.1:9090/-/ready
curl -f http://127.0.0.1:9100/metrics -o /dev/null
docker compose down
```

Si habilitaste Telegram, utiliza los mismos dos archivos -f de la sección 3 en las operaciones de Compose. No uses down -v: eliminaría los volúmenes de datos. La red host es intencional para recolectar las métricas reales de red de la VM. Esta base está destinada a Linux, no a Docker Desktop como sustituto de la VM.

## 6. Evidencias pendientes

Registrar fecha, responsable, captura o resultado de cada prueba en docs/pruebas/registro-mvp.md. No marcar una prueba como aprobada hasta ejecutarla. SNMP Exporter y cAdvisor quedan fuera del MVP.
