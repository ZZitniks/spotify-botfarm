#!/bin/bash

# Скрипт настройки проекта Spotify BotFarm

set -e

echo "🎵 Setting up Spotify BotFarm..."

echo "📁 Creating directories..."
mkdir -p logs/{orchestrator,worker,nginx}
mkdir -p deploy/{nginx,postgres}

echo "⚙️  Copying configuration files..."

if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

echo "🐳 Building Docker images..."
docker-compose build

echo "🔧 Creating .env file..."
if [ ! -f .env ]; then
    cat > .env << EOF
# Database
POSTGRES_DB=botfarm
POSTGRES_USER=postgres
POSTGRES_PASSWORD=password123

# Redis
REDIS_PASSWORD=

# App
SECRET_KEY=$(openssl rand -hex 32)
DEBUG=True

# Spotify API (optional)
SPOTIFY_CLIENT_ID=
SPOTIFY_CLIENT_SECRET=
EOF
    echo "✅ Created .env file"
else
    echo "📄 .env file already exists"
fi

echo "🚀 Starting services..."
docker-compose up -d

echo "⏳ Waiting for services to start..."
sleep 10

echo "📊 Checking services..."
docker-compose ps

echo "✅ Setup completed!"
echo ""
echo "🌐 Dashboard: http://localhost:80"
echo "📚 API Docs: http://localhost:80/docs"
echo ""
echo "To view logs: docker-compose logs -f"
echo "To stop: docker-compose down"