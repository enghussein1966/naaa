"""
Quick demonstration of Multimodal Comparator functionality
"""

import sys
from pathlib import Path

# Add src to Python path
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir / "src"))

def demonstrate_text_comparison():
    """Demonstrate text comparison functionality"""
    print("🔤 Text Comparison Demo")
    print("=" * 30)
    
    try:
        from processors.text_processor import TextComparator
        
        comparator = TextComparator()
        
        # Sample texts
        text1 = "The quick brown fox jumps over the lazy dog."
        text2 = "A quick brown fox leaps over the lazy dog."
        text3 = "Machine learning is transforming the world."
        
        print(f"Text 1: {text1}")
        print(f"Text 2: {text2}")
        print(f"Text 3: {text3}")
        print()
        
        # Compare similar texts
        similarity_12 = comparator.compare_semantic_similarity(text1, text2)
        similarity_13 = comparator.compare_semantic_similarity(text1, text3)
        
        print(f"Similarity (Text 1 vs Text 2): {similarity_12:.3f}")
        print(f"Similarity (Text 1 vs Text 3): {similarity_13:.3f}")
        print()
        
        # Levenshtein comparison
        lev_12 = comparator.compare_levenshtein_similarity(text1, text2)
        lev_13 = comparator.compare_levenshtein_similarity(text1, text3)
        
        print(f"Levenshtein Similarity (1 vs 2): {lev_12:.3f}")
        print(f"Levenshtein Similarity (1 vs 3): {lev_13:.3f}")
        
        print("✅ Text comparison working correctly!")
        
    except Exception as e:
        print(f"❌ Error in text comparison: {e}")

def demonstrate_database():
    """Demonstrate database functionality"""
    print("\n🗄️  Database Demo")
    print("=" * 20)
    
    try:
        from database.connection import DatabaseManager
        from database.models import MediaItem
        
        # Create in-memory database for demo
        db_manager = DatabaseManager("sqlite:///:memory:")
        db_manager.create_tables()
        
        session = db_manager.get_sync_session()
        
        # Create a sample media item
        media_item = MediaItem(
            file_path="/demo/path/sample.txt",
            file_name="sample.txt",
            file_type="text",
            file_size=1024,
            mime_type="text/plain"
        )
        
        session.add(media_item)
        session.commit()
        
        # Query the item
        retrieved = session.query(MediaItem).filter_by(file_name="sample.txt").first()
        
        print(f"Created media item: {retrieved.file_name}")
        print(f"Type: {retrieved.file_type}")
        print(f"Size: {retrieved.file_size} bytes")
        
        session.close()
        print("✅ Database operations working correctly!")
        
    except Exception as e:
        print(f"❌ Error in database demo: {e}")

def demonstrate_configuration():
    """Demonstrate configuration system"""
    print("\n⚙️  Configuration Demo")
    print("=" * 25)
    
    try:
        from core.config import settings, ensure_directories
        
        print(f"App Name: {settings.app_name}")
        print(f"App Version: {settings.app_version}")
        print(f"Supported Image Formats: {settings.supported_image_formats}")
        print(f"Max File Size: {settings.max_file_size / (1024*1024):.1f} MB")
        
        # Test directory creation
        ensure_directories()
        print("✅ Configuration system working correctly!")
        
    except Exception as e:
        print(f"❌ Error in configuration demo: {e}")

def check_dependencies():
    """Check if key dependencies are available"""
    print("\n📦 Dependency Check")
    print("=" * 20)
    
    dependencies = [
        ("PyQt6", "PyQt6"),
        ("FastAPI", "fastapi"),
        ("SQLAlchemy", "sqlalchemy"),
        ("Sentence Transformers", "sentence_transformers"),
        ("OpenCV", "cv2"),
        ("Pillow", "PIL"),
        ("NumPy", "numpy"),
        ("Pandas", "pandas")
    ]
    
    for name, module in dependencies:
        try:
            __import__(module)
            print(f"✅ {name}")
        except ImportError:
            print(f"❌ {name} - not installed")

def main():
    """Run all demonstrations"""
    print("🎯 Multimodal Comparator - Quick Demo")
    print("=" * 45)
    print()
    
    # Check dependencies first
    check_dependencies()
    
    # Run demos
    demonstrate_configuration()
    demonstrate_database() 
    demonstrate_text_comparison()
    
    print("\n" + "=" * 45)
    print("🎉 Demo completed!")
    print("=" * 45)
    print("\nTo start the full application:")
    print("python main.py")
    print("\nTo run the installation:")
    print("python install.py")

if __name__ == "__main__":
    main()