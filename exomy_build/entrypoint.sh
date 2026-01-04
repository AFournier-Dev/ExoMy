#!/bin/bash
set -e

MODE="$1"

# Source ROS
source /opt/ros/noetic/setup.bash

# Workspace ExoMy
export EXOMY_WS=/root/exomy_ws
mkdir -p "$EXOMY_WS/src"
cd "$EXOMY_WS"

# Si le code ExoMy est monté, on le met dans le workspace
if [ -d "/root/exomy_ws/src/exomy" ]; then
    echo "ExoMy source found in /root/exomy_ws/src/exomy"
else
    echo "WARNING: ExoMy source not found in /root/exomy_ws/src/exomy"
fi

# Construire le workspace si nécessaire
if [ ! -f "$EXOMY_WS/devel/setup.bash" ] && [ -d "$EXOMY_WS/src" ]; then
    catkin_make
fi

source "$EXOMY_WS/devel/setup.bash" || true

# Lancer mjpg-streamer en arrière-plan si une caméra est présente
if [ -e /dev/video0 ]; then
    echo "Starting mjpg-streamer on /dev/video0 (port 8081)..."
    mjpg_streamer -i "input_uvc.so -d /dev/video0 -r 640x480 -f 15" \
                  -o "output_http.so -p 8081 -w /usr/lib/mjpg-streamer/www" &
else
    echo "No /dev/video0 found, skipping mjpg-streamer."
fi

# Start Web UI 
echo "Starting Web UI on port 8000..."
python3 -m http.server 8000 --directory /root/exomy_ws/src/exomy/gui &
WEBUI_PID=$!

# rosbridge est lancé automatiquement par exomy.launch 
ROSBRIDGE_PID=""
# roslaunch rosbridge_server rosbridge_websocket.launch --wait &

# Selon le mode, lancer les nodes ExoMy appropriés
case "$MODE" in
    autostart)
        echo "Starting ExoMy in AUTOSTART mode..."
        # À adapter au launch officiel ExoMy autostart
        roslaunch exomy_bringup exomy_autostart.launch
        ;;
    config)
        echo "Starting ExoMy in CONFIG mode..."
        # Calibration / config moteurs
        roslaunch exomy_bringup exomy_config.launch
        ;;
    devel)
        echo "Starting ExoMy in DEVELOPMENT mode..."
        # Mode dev : nodes principaux + WebUI
        roslaunch exomy exomy.launch
        ;;
    *)
        echo "No valid mode provided. Available: autostart, config, devel"
        bash
        ;;
esac

# Nettoyage
[ -n "$ROSBRIDGE_PID" ] && kill $ROSBRIDGE_PID 2>/dev/null || true 
kill $WEBUI_PID 2>/dev/null || true
wait $WEBUI_PID 2>/dev/null || true
