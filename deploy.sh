#!/bin/bash

# CSM Serverless Deployment Script for RunPod
# This script builds and deploys the CSM model to RunPod

set -e

# Configuration
DOCKER_USERNAME=${DOCKER_USERNAME:-"yourusername"}
IMAGE_NAME="csm-serverless"
TAG=${TAG:-"latest"}
FULL_IMAGE_NAME="${DOCKER_USERNAME}/${IMAGE_NAME}:${TAG}"

echo "🚀 CSM Serverless Deployment Script"
echo "=================================="
echo "Docker Image: ${FULL_IMAGE_NAME}"
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker and try again."
    exit 1
fi

# Check if user is logged into Docker Hub
if ! docker info | grep -q "Username"; then
    echo "⚠️  You may need to login to Docker Hub:"
    echo "   docker login"
    echo ""
fi

echo "📦 Building Docker image..."
docker build -t "${FULL_IMAGE_NAME}" .

echo "🏷️  Tagging image..."
docker tag "${FULL_IMAGE_NAME}" "${FULL_IMAGE_NAME}"

echo "📤 Pushing to Docker Hub..."
docker push "${FULL_IMAGE_NAME}"

echo ""
echo "✅ Docker image built and pushed successfully!"
echo ""
echo "🔧 Next steps for RunPod deployment:"
echo "1. Go to https://runpod.io and login"
echo "2. Navigate to 'Serverless GPUs'"
echo "3. Click 'Create New Endpoint'"
echo "4. Configure your endpoint:"
echo "   - Docker Image: ${FULL_IMAGE_NAME}"
echo "   - GPU: A100 (80GB) or H100 (recommended)"
echo "   - Health Check: /health"
echo "   - Port: 8000"
echo "5. Click 'Create' and wait for deployment"
echo ""
echo "🧪 Test your deployment:"
echo "   python test_client.py --endpoint https://your-endpoint-url.run.app"
echo ""
echo "📚 For more information, see README.md"
