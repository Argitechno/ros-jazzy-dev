#!/bin/bash
set -e

IMAGE_NAME="ros2-jazzy-dev"
DOCKERFILE="Dockerfile.dev"

echo "[*] Building Docker image: $IMAGE_NAME from $DOCKERFILE"
docker build -t "$IMAGE_NAME" -f "$DOCKERFILE" .
