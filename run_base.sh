#!/bin/bash
set -e

IMAGE_NAME="ros2-jazzy"
CONTAINER_NAME="ros2-jazzy-container"

docker run -it --rm --name "$CONTAINER_NAME" "$IMAGE_NAME"
