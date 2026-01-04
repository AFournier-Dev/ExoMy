#!/bin/bash
# run_exomy - Script to run ExoMy containers (ROS Noetic version)

help_text="Usage: $0 [MODE]
    Options:
        -a, --autostart     Start ExoMy automatically at boot
        -s, --stop          Stop autostart container
        -c, --config        Run motor configuration mode
        -d, --devel         Run development mode
        -h, --help          Show this help
"

# -----------------------------
# 1. Process arguments
# -----------------------------
if [ "$1" != "" ]; then
    case $1 in
        -a|--autostart)
            container_name="exomy_autostart"
            start_command="autostart"
            options="--restart always"
            ;;
        -s|--stop)
            docker stop exomy_autostart 2>/dev/null
            docker rm exomy_autostart 2>/dev/null
            echo "Autostart container stopped."
            exit 0
            ;;
        -c|--config)
            container_name="exomy_config"
            start_command="config"
            options="--rm"
            ;;
        -d|--devel)
            container_name="exomy_devel"
            start_command="devel"
            options="--rm"
            ;;
        -h|--help)
            echo "$help_text"
            exit 0
            ;;
        *)
            echo "ERROR: Invalid mode"
            echo "$help_text"
            exit 1
            ;;
    esac
else
    echo "ERROR: You must specify a mode"
    echo "$help_text"
    exit 1
fi

# -----------------------------
# 2. Stop any running ExoMy containers
# -----------------------------
RUNNING=$(docker ps -aq --filter "name=exomy")
if [ -n "$RUNNING" ]; then
    docker rm -f $RUNNING
fi

# -----------------------------
# 3. Run container
# -----------------------------
docker run \
    -it \
    --privileged \
    --device /dev/i2c-1 \
    -v ~/ExoMy_Software:/root/exomy_ws/src/exomy \
    -p 8000:8000 \
    -p 8080:8080 \
    -p 8081:8081 \
    -p 9090:9090 \
    $options \
    --name "$container_name" \
    exomy:noetic \
    "$start_command"
