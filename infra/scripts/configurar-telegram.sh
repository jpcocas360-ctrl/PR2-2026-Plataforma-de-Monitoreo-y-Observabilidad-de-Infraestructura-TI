#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
umask 077
mkdir -p local
chmod 700 local
read -r -s -p "Token del bot de Telegram: " token
printf '\n'
read -r -p "Chat ID numerico (puede ser negativo): " chat
if [[ ! "$token" =~ ^[0-9]+:[A-Za-z0-9_-]+$ || ! "$chat" =~ ^-?[0-9]+$ ]]; then
  echo "Token o chat ID con formato incorrecto." >&2
  exit 1
fi
printf '%s' "$token" > local/telegram_bot_token
cat > local/alertmanager.yml <<EOF
route:
  receiver: telegram
  group_by: ["alertname", "instance"]
  group_wait: 10s
  group_interval: 5m
  repeat_interval: 1h
receivers:
  - name: telegram
    telegram_configs:
      - bot_token_file: /run/secrets/telegram_bot_token
        chat_id: $chat
        send_resolved: true
        parse_mode: ""
        message: '{{ range .Alerts }}{{ .Status }}: {{ .Annotations.summary }} - {{ .Annotations.description }}{{ "\\n" }}{{ end }}'
EOF
# El directorio local (0700) protege los archivos en el host.
# El proceso no privilegiado de Alertmanager necesita leer los archivos montados.
chmod 644 local/alertmanager.yml local/telegram_bot_token
unset token
echo "Configuracion local creada. No se debe subir a Git."
