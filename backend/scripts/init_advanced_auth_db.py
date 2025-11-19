"""
Initialize Advanced Authentication Database
Creates tables and populates with initial data
"""
import sys
sys.path.insert(0, '/home/ubuntu/mano-production/backend')

from sqlalchemy import create_engine
from models_advanced_auth import Base, Country
from database import SessionLocal, engine
import os


def create_tables():
    """Create all tables"""
    print("Creating database tables...")
    try:
        Base.metadata.create_all(bind=engine)
        print("✅ Tables created successfully!")
        return True
    except Exception as e:
        print(f"❌ Error creating tables: {e}")
        return False


def populate_countries():
    """Populate countries table with common countries"""
    print("\nPopulating countries...")
    
    countries_data = [
        # Middle East
        {"name": "Saudi Arabia", "name_ar": "السعودية", "code": "+966", "iso_code": "SA", "flag_emoji": "🇸🇦"},
        {"name": "United Arab Emirates", "name_ar": "الإمارات", "code": "+971", "iso_code": "AE", "flag_emoji": "🇦🇪"},
        {"name": "Kuwait", "name_ar": "الكويت", "code": "+965", "iso_code": "KW", "flag_emoji": "🇰🇼"},
        {"name": "Qatar", "name_ar": "قطر", "code": "+974", "iso_code": "QA", "flag_emoji": "🇶🇦"},
        {"name": "Bahrain", "name_ar": "البحرين", "code": "+973", "iso_code": "BH", "flag_emoji": "🇧🇭"},
        {"name": "Oman", "name_ar": "عمان", "code": "+968", "iso_code": "OM", "flag_emoji": "🇴🇲"},
        {"name": "Jordan", "name_ar": "الأردن", "code": "+962", "iso_code": "JO", "flag_emoji": "🇯🇴"},
        {"name": "Lebanon", "name_ar": "لبنان", "code": "+961", "iso_code": "LB", "flag_emoji": "🇱🇧"},
        {"name": "Egypt", "name_ar": "مصر", "code": "+20", "iso_code": "EG", "flag_emoji": "🇪🇬"},
        {"name": "Iraq", "name_ar": "العراق", "code": "+964", "iso_code": "IQ", "flag_emoji": "🇮🇶"},
        {"name": "Syria", "name_ar": "سوريا", "code": "+963", "iso_code": "SY", "flag_emoji": "🇸🇾"},
        {"name": "Yemen", "name_ar": "اليمن", "code": "+967", "iso_code": "YE", "flag_emoji": "🇾🇪"},
        
        # North Africa
        {"name": "Morocco", "name_ar": "المغرب", "code": "+212", "iso_code": "MA", "flag_emoji": "🇲🇦"},
        {"name": "Algeria", "name_ar": "الجزائر", "code": "+213", "iso_code": "DZ", "flag_emoji": "🇩🇿"},
        {"name": "Tunisia", "name_ar": "تونس", "code": "+216", "iso_code": "TN", "flag_emoji": "🇹🇳"},
        {"name": "Libya", "name_ar": "ليبيا", "code": "+218", "iso_code": "LY", "flag_emoji": "🇱🇾"},
        {"name": "Sudan", "name_ar": "السودان", "code": "+249", "iso_code": "SD", "flag_emoji": "🇸🇩"},
        
        # Major Countries
        {"name": "United States", "name_ar": "الولايات المتحدة", "code": "+1", "iso_code": "US", "flag_emoji": "🇺🇸"},
        {"name": "United Kingdom", "name_ar": "المملكة المتحدة", "code": "+44", "iso_code": "GB", "flag_emoji": "🇬🇧"},
        {"name": "Canada", "name_ar": "كندا", "code": "+1", "iso_code": "CA", "flag_emoji": "🇨🇦"},
        {"name": "Australia", "name_ar": "أستراليا", "code": "+61", "iso_code": "AU", "flag_emoji": "🇦🇺"},
        {"name": "Germany", "name_ar": "ألمانيا", "code": "+49", "iso_code": "DE", "flag_emoji": "🇩🇪"},
        {"name": "France", "name_ar": "فرنسا", "code": "+33", "iso_code": "FR", "flag_emoji": "🇫🇷"},
        {"name": "Italy", "name_ar": "إيطاليا", "code": "+39", "iso_code": "IT", "flag_emoji": "🇮🇹"},
        {"name": "Spain", "name_ar": "إسبانيا", "code": "+34", "iso_code": "ES", "flag_emoji": "🇪🇸"},
        {"name": "Turkey", "name_ar": "تركيا", "code": "+90", "iso_code": "TR", "flag_emoji": "🇹🇷"},
        
        # Asia
        {"name": "India", "name_ar": "الهند", "code": "+91", "iso_code": "IN", "flag_emoji": "🇮🇳"},
        {"name": "Pakistan", "name_ar": "باكستان", "code": "+92", "iso_code": "PK", "flag_emoji": "🇵🇰"},
        {"name": "Bangladesh", "name_ar": "بنغلاديش", "code": "+880", "iso_code": "BD", "flag_emoji": "🇧🇩"},
        {"name": "China", "name_ar": "الصين", "code": "+86", "iso_code": "CN", "flag_emoji": "🇨🇳"},
        {"name": "Japan", "name_ar": "اليابان", "code": "+81", "iso_code": "JP", "flag_emoji": "🇯🇵"},
        {"name": "South Korea", "name_ar": "كوريا الجنوبية", "code": "+82", "iso_code": "KR", "flag_emoji": "🇰🇷"},
        {"name": "Malaysia", "name_ar": "ماليزيا", "code": "+60", "iso_code": "MY", "flag_emoji": "🇲🇾"},
        {"name": "Indonesia", "name_ar": "إندونيسيا", "code": "+62", "iso_code": "ID", "flag_emoji": "🇮🇩"},
        {"name": "Singapore", "name_ar": "سنغافورة", "code": "+65", "iso_code": "SG", "flag_emoji": "🇸🇬"},
        {"name": "Philippines", "name_ar": "الفلبين", "code": "+63", "iso_code": "PH", "flag_emoji": "🇵🇭"},
    ]
    
    try:
        db = SessionLocal()
        
        # Check if already populated
        existing = db.query(Country).count()
        if existing > 0:
            print(f"⚠️  Countries already populated ({existing} countries)")
            db.close()
            return True
        
        # Add countries
        for country_data in countries_data:
            country = Country(**country_data)
            db.add(country)
        
        db.commit()
        print(f"✅ Added {len(countries_data)} countries successfully!")
        db.close()
        return True
        
    except Exception as e:
        print(f"❌ Error populating countries: {e}")
        if db:
            db.rollback()
            db.close()
        return False


def main():
    """Main initialization function"""
    print("=" * 60)
    print("Advanced Authentication Database Initialization")
    print("=" * 60)
    print()
    
    # Create tables
    if not create_tables():
        print("\n❌ Failed to create tables")
        return False
    
    # Populate countries
    if not populate_countries():
        print("\n❌ Failed to populate countries")
        return False
    
    print()
    print("=" * 60)
    print("✅ Database initialization completed successfully!")
    print("=" * 60)
    print()
    print("Next steps:")
    print("1. Configure OAuth providers in .env file")
    print("2. Configure SMS provider (Twilio/Nexmo) in .env file")
    print("3. Configure email provider (SMTP) in .env file")
    print("4. Start the application")
    print()
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
