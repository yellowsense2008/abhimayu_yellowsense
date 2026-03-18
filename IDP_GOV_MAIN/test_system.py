"""
Test Script - Verify System Components
Run this to check if everything is working
"""

import sys
import os

def test_imports():
    """Test if all required packages can be imported"""
    print("Testing Python imports...")
    print("-" * 50)
    
    tests = []
    
    # Test Flask
    try:
        import flask
        print("✓ Flask")
        tests.append(True)
    except ImportError as e:
        print(f"✗ Flask: {e}")
        tests.append(False)
    
    # Test OpenCV
    try:
        import cv2
        print("✓ OpenCV")
        tests.append(True)
    except ImportError as e:
        print(f"✗ OpenCV: {e}")
        tests.append(False)
    
    # Test PIL
    try:
        from PIL import Image
        print("✓ Pillow")
        tests.append(True)
    except ImportError as e:
        print(f"✗ Pillow: {e}")
        tests.append(False)
    
    # Test Surya OCR
    try:
        from surya.ocr import run_ocr
        print("✓ Surya OCR")
        tests.append(True)
    except ImportError as e:
        print(f"! Surya OCR (will use Tesseract): {e}")
        tests.append(None)  # Optional
    
    # Test PyMuPDF
    try:
        import fitz
        print("✓ PyMuPDF")
        tests.append(True)
    except ImportError as e:
        print(f"✗ PyMuPDF: {e}")
        tests.append(False)
    
    # Test Requests
    try:
        import requests
        print("✓ Requests")
        tests.append(True)
    except ImportError as e:
        print(f"✗ Requests: {e}")
        tests.append(False)
    
    # Test scikit-image
    try:
        from skimage import filters
        print("✓ scikit-image")
        tests.append(True)
    except ImportError as e:
        print(f"✗ scikit-image: {e}")
        tests.append(False)
    
    print("-" * 50)
    required_tests = [t for t in tests if t is not None]
    passed = sum(1 for t in required_tests if t)
    total = len(required_tests)
    
    print(f"Import tests: {passed}/{total} passed")
    return all(required_tests)


def test_ollama():
    """Test if Ollama is running and has required model"""
    print("\nTesting Ollama connection...")
    print("-" * 50)
    
    try:
        import requests
        
        # Check if Ollama is running
        try:
            response = requests.get("http://localhost:11434/api/tags", timeout=2)
            if response.status_code == 200:
                print("✓ Ollama service is running")
                
                # Check for models
                data = response.json()
                models = [m['name'] for m in data.get('models', [])]
                
                if models:
                    print(f"✓ Found {len(models)} model(s):")
                    for model in models:
                        print(f"  - {model}")
                    
                    # Check for recommended model
                    recommended = "mistral:7b-instruct-q4_K_M"
                    if any(recommended in m for m in models):
                        print(f"✓ Recommended model '{recommended}' found")
                        return True
                    else:
                        print(f"! Recommended model '{recommended}' not found")
                        print(f"  Install with: ollama pull {recommended}")
                        return False
                else:
                    print("! No models installed")
                    print("  Install with: ollama pull mistral:7b-instruct-q4_K_M")
                    return False
            else:
                print("✗ Ollama service returned error")
                return False
        
        except requests.exceptions.ConnectionError:
            print("✗ Cannot connect to Ollama (not running)")
            print("  Start with: ollama serve")
            return False
        
        except requests.exceptions.Timeout:
            print("✗ Ollama connection timeout")
            return False
    
    except ImportError:
        print("✗ Requests library not available")
        return False


def test_modules():
    """Test if our custom modules work"""
    print("\nTesting custom modules...")
    print("-" * 50)
    
    tests = []
    
    # Test document_types
    try:
        from document_types import DOCUMENT_TYPES, get_all_document_types
        doc_types = get_all_document_types()
        print(f"✓ document_types ({len(doc_types)} types defined)")
        tests.append(True)
    except Exception as e:
        print(f"✗ document_types: {e}")
        tests.append(False)
    
    # Test preprocessing
    try:
        from preprocessing import ImagePreprocessor
        preprocessor = ImagePreprocessor()
        print("✓ preprocessing")
        tests.append(True)
    except Exception as e:
        print(f"✗ preprocessing: {e}")
        tests.append(False)
    
    # Test OCR engine
    try:
        from ocr_engine import get_ocr_engine
        ocr = get_ocr_engine()
        print("✓ ocr_engine")
        tests.append(True)
    except Exception as e:
        print(f"✗ ocr_engine: {e}")
        tests.append(False)
    
    # Test field extractor
    try:
        from field_extractor import FieldExtractor
        extractor = FieldExtractor()
        print("✓ field_extractor")
        tests.append(True)
    except Exception as e:
        print(f"✗ field_extractor: {e}")
        tests.append(False)
    
    # Test LLM processor
    try:
        from llm_processor import LLMProcessor
        processor = LLMProcessor()
        print("✓ llm_processor")
        tests.append(True)
    except Exception as e:
        print(f"✗ llm_processor: {e}")
        tests.append(False)
    
    # Test utils
    try:
        from utils import FileManager
        fm = FileManager('.')
        print("✓ utils")
        tests.append(True)
    except Exception as e:
        print(f"✗ utils: {e}")
        tests.append(False)
    
    print("-" * 50)
    passed = sum(tests)
    total = len(tests)
    print(f"Module tests: {passed}/{total} passed")
    
    return all(tests)


def test_directories():
    """Test if required directories exist"""
    print("\nTesting directories...")
    print("-" * 50)
    
    required_dirs = ['uploads', 'outputs', 'temp', 'templates', 'static']
    tests = []
    
    for directory in required_dirs:
        if os.path.exists(directory):
            print(f"✓ {directory}/")
            tests.append(True)
        else:
            print(f"✗ {directory}/ (missing)")
            tests.append(False)
    
    print("-" * 50)
    passed = sum(tests)
    total = len(tests)
    print(f"Directory tests: {passed}/{total} passed")
    
    if not all(tests):
        print("\nCreate missing directories with:")
        print("mkdir -p uploads outputs temp templates static")
    
    return all(tests)


def main():
    """Run all tests"""
    print("=" * 50)
    print("DOCUMENT EXTRACTION SYSTEM - TEST SUITE")
    print("=" * 50)
    print()
    
    results = {}
    
    # Run tests
    results['imports'] = test_imports()
    results['ollama'] = test_ollama()
    results['modules'] = test_modules()
    results['directories'] = test_directories()
    
    # Summary
    print("\n" + "=" * 50)
    print("TEST SUMMARY")
    print("=" * 50)
    
    for test_name, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{test_name.capitalize():15} {status}")
    
    print("=" * 50)
    
    all_passed = all(results.values())
    
    if all_passed:
        print("\n✓ All tests passed! System is ready.")
        print("\nStart the application with:")
        print("  python app.py")
        print("\nThen visit: http://localhost:5000")
    else:
        print("\n✗ Some tests failed. Please fix the issues above.")
        print("\nRefer to README.md for installation instructions.")
    
    print()
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())