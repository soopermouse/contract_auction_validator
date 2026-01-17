#!/bin/bash

echo "🚀 Starting Contract Auction System Deployment"

echo "📦 Building Vue.js frontend..."
cd frontend
npm install
npm run build
cd ..

echo "📂 Copying frontend to backend..."
rm -rf contract_auction/app/static
mkdir -p contract_auction/app/static
cp -r frontend/dist/* contract_auction/app/static/

echo "🐳 Starting Docker containers..."
docker-compose down
docker-compose up -d --build

echo "⏳ Waiting for services to start..."
sleep 10

echo "🗄️ Setting up database..."
docker-compose exec app alembic upgrade head 2>/dev/null || echo "Running migrations..."

echo ""
echo "🎉 Deployment Complete!"
echo "======================"
echo "Main Application: http://localhost"
echo "API Documentation: http://localhost/api/docs"
echo ""
echo "Default Login:"
echo "Email: admin@contractauction.com"
echo "Password: Admin123!"