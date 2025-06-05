#!/bin/bash
set -e

IMAGE_NAME="ros2-jazzy-dev"
CONTAINER_NAME="ros2-jazzy-dev-container"

# Script directory is ros-jazzy-dev folder
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEFAULT_WS_PATH="$SCRIPT_DIR/dev_ws"   # Default workspace path (can be overridden by user)

# Use workspace path from first argument or default
HOST_WS_PATH="${1:-$DEFAULT_WS_PATH}"

# Extract just the folder name of the workspace path for container mapping
WS_BASENAME="$(basename "$HOST_WS_PATH")"

# Construct container workspace path dynamically based on host folder name
CONTAINER_WS_PATH="/home/dev/$WS_BASENAME"

echo "[*] Using workspace path on host: $HOST_WS_PATH"
echo "[*] Mounting workspace in container as: $CONTAINER_WS_PATH"

# Allow Docker containers to access X server for GUI applications
xhost +local:docker

docker run -it --rm \
    --network host \
    --env="DISPLAY=$DISPLAY" \
    --env="QT_X11_NO_MITSHM=1" \
    --volume="/tmp/.X11-unix:/tmp/.X11-unix:rw" \
    --volume="${HOME}/.Xauthority:/home/dev/.Xauthority:rw" \
    --env="XAUTHORITY=/home/dev/.Xauthority" \
    --device /dev/dri \
    --privileged \
    --volume="$HOST_WS_PATH:$CONTAINER_WS_PATH" \
    --workdir="$CONTAINER_WS_PATH" \
    --name "$CONTAINER_NAME" \
    "$IMAGE_NAME"

# Revoke the X server access permission granted above
xhost -local:docker
