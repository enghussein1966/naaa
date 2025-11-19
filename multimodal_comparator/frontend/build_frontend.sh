#!/bin/bash
echo "🔨 Building Frontend for Production..."

# Navigate to frontend directory
cd frontend

# Install dependencies if node_modules doesn't exist
if [ ! -d "node_modules" ]; then
    echo "Installing frontend dependencies..."
    npm ci
fi

# Build the frontend
echo "Building production bundle..."
npm run build

echo "✅ Frontend build complete! Files are in frontend/dist/"
echo "Backend will serve these static files automatically."