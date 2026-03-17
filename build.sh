#!/bin/bash
set -e

IMAGE_NAME="sonarqube-reporter"
TAG="latest"

echo "Building ${IMAGE_NAME}:${TAG}..."
docker build -t ${IMAGE_NAME}:${TAG} .

if [ $? -eq 0 ]; then
    echo "Build successful: ${IMAGE_NAME}:${TAG}"
    echo ""
    echo "Image size:"
    docker images ${IMAGE_NAME}:${TAG} --format "  {{.Size}}"
    echo ""
    echo "Quick test:"
    docker run --rm ${IMAGE_NAME}:${TAG} python sonarqube_reporter.py --help
else
    echo "Build failed"
    exit 1
fi
