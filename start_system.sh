#!/bin/bash

# ============================================
# Medical AI System - Startup Script
# نسخة كاملة ومتكاملة
# ============================================

echo "========================================"
echo "🚀 Medical AI System - Starting..."
echo "========================================"

# الألوان
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# التحقق من Docker
if ! command -v docker &> /dev/null; then
    echo -e "${RED}❌ Docker غير مثبت. الرجاء تثبيت Docker أولاً.${NC}"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo -e "${RED}❌ Docker Compose غير مثبت. الرجاء تثبيت Docker Compose أولاً.${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Docker و Docker Compose متوفران${NC}"

# التحقق من ملف .env
if [ ! -f .env ]; then
    echo -e "${YELLOW}⚠️  ملف .env غير موجود. إنشاء ملف افتراضي...${NC}"
    cat > .env << EOF
# Database
DB_PASSWORD=secure_password_123

# JWT
JWT_SECRET=$(openssl rand -hex 32)

# Grafana
GRAFANA_PASSWORD=admin

# API Keys (اختياري - أضف مفاتيحك هنا)
# OPENAI_API_KEY=your-key-here
# TWILIO_ACCOUNT_SID=your-sid-here
# TWILIO_AUTH_TOKEN=your-token-here
EOF
    echo -e "${GREEN}✅ تم إنشاء ملف .env${NC}"
fi

# إيقاف الحاويات القديمة
echo -e "${YELLOW}📦 إيقاف الحاويات القديمة...${NC}"
docker-compose -f docker-compose.final.yml down

# بناء الصور
echo -e "${YELLOW}🔨 بناء صور Docker...${NC}"
docker-compose -f docker-compose.final.yml build

# تشغيل الخدمات
echo -e "${YELLOW}🚀 تشغيل الخدمات...${NC}"
docker-compose -f docker-compose.final.yml up -d

# الانتظار حتى تصبح الخدمات جاهزة
echo -e "${YELLOW}⏳ انتظار جاهزية الخدمات...${NC}"
sleep 10

# التحقق من حالة الخدمات
echo -e "\n${GREEN}📊 حالة الخدمات:${NC}"
docker-compose -f docker-compose.final.yml ps

# تطبيق migrations على قاعدة البيانات
echo -e "\n${YELLOW}🗄️  تطبيق migrations على قاعدة البيانات...${NC}"
docker-compose -f docker-compose.final.yml exec -T backend alembic upgrade head

echo -e "\n========================================"
echo -e "${GREEN}✅ النظام يعمل بنجاح!${NC}"
echo "========================================"
echo -e "\n📍 الروابط:"
echo -e "   - Frontend: ${GREEN}http://localhost:3000${NC}"
echo -e "   - Backend API: ${GREEN}http://localhost:8000${NC}"
echo -e "   - API Docs: ${GREEN}http://localhost:8000/docs${NC}"
echo -e "   - Grafana: ${GREEN}http://localhost:3001${NC} (admin/admin)"
echo -e "   - Prometheus: ${GREEN}http://localhost:9090${NC}"
echo -e "\n📝 لعرض السجلات:"
echo -e "   docker-compose -f docker-compose.final.yml logs -f"
echo -e "\n🛑 لإيقاف النظام:"
echo -e "   docker-compose -f docker-compose.final.yml down"
echo ""
