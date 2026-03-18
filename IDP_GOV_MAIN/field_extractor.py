"""
Document Classifier - LLM-ONLY VERSION
Handles ONLY document classification using keyword matching.
All field extraction is done by LLM via llm_processor.py

NO REGEX EXTRACTION - LLM handles all field extraction.
"""

import logging
import math
from document_types import DOCUMENT_TYPES, get_all_document_types, is_multi_entry_document

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def safe_float(value, default=0.0):
    """Safely convert value to float, handling NaN and inf"""
    try:
        result = float(value)
        if math.isnan(result) or math.isinf(result):
            return default
        return result
    except (ValueError, TypeError):
        return default


class DocumentClassifier:
    """
    Document classifier using keyword matching.
    Classification only - no field extraction.
    Field extraction is handled by LLM.
    """

    def __init__(self):
        self.document_types = DOCUMENT_TYPES

    def classify_document(self, text):
        """
        Classify document type based on keywords in text.

        Args:
            text: OCR extracted text

        Returns:
            tuple: (document_type, confidence_score)
        """
        if not text or not isinstance(text, str):
            logger.warning("Invalid text input for classification")
            return None, 0.0

        text_lower = text.lower()
        scores = {}

        for doc_type, doc_info in self.document_types.items():
            keywords = doc_info.get('keywords', [])
            if not keywords:
                continue

            # Count keyword matches
            matches = sum(1 for keyword in keywords if keyword.lower() in text_lower)
            confidence = safe_float(matches / len(keywords) if len(keywords) > 0 else 0.0)
            scores[doc_type] = confidence

        if not scores:
            logger.warning("No document type scores calculated")
            return None, 0.0

        # Get document type with highest score
        best_doc_type = max(scores, key=scores.get)
        best_score = safe_float(scores[best_doc_type])

        logger.info(f"Classified as '{best_doc_type}' with confidence {best_score:.2f}")

        return best_doc_type, best_score

    def get_expected_fields(self, doc_type):
        """
        Get the expected fields for a document type.

        Args:
            doc_type: Document type name

        Returns:
            list: List of expected field names
        """
        if doc_type not in self.document_types:
            return []
        return self.document_types[doc_type].get('fields', [])

    def process_document(self, text):
        """
        Process document - classify only, no field extraction.
        Field extraction is handled by LLM.

        Args:
            text: OCR extracted text

        Returns:
            dict: Classification results
        """
        logger.info("Starting document classification...")

        # Validate input
        if not text or not isinstance(text, str) or len(text.strip()) < 5:
            logger.error("Invalid or insufficient OCR text")
            return {
                'success': False,
                'error': 'Invalid or insufficient OCR text',
                'document_type': None,
                'classification_confidence': 0.0,
                'expected_fields': [],
                'needs_llm_extraction': True
            }

        # Classify document
        doc_type, classification_confidence = self.classify_document(text)

        if doc_type is None:
            logger.warning("Could not classify document")
            return {
                'success': False,
                'error': 'Document classification failed',
                'document_type': None,
                'classification_confidence': 0.0,
                'expected_fields': [],
                'needs_llm_extraction': True
            }

        # Get expected fields for this document type
        expected_fields = self.get_expected_fields(doc_type)

        logger.info(f"Document classified as: {doc_type}")
        logger.info(f"Expected fields: {expected_fields}")

        return {
            'success': True,
            'document_type': doc_type,
            'classification_confidence': safe_float(classification_confidence),
            'expected_fields': expected_fields,
            'is_multi_entry': is_multi_entry_document(doc_type),
            'needs_llm_extraction': True  # Always needs LLM for field extraction
        }


# Backward compatibility alias
FieldExtractor = DocumentClassifier


# =============================================================================
# TESTING
# =============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("DOCUMENT CLASSIFIER - LLM-ONLY VERSION")
    print("=" * 60)

    test_text = """
    WEST BENGAL MEDICAL COUNCIL
    Constituated by the Govt. of West Bengal under Bengal Medical Act, 1914
    IB - 196, Sector - III, Salt Lake, Kolkata - 700 106, West Bengal
    Updated Registration Certificate - 2022
    Registration No. 74546 dated 17-05-2016
    Name: MODAK, DR. PARADARSHI
    Father's Name: BISWANATH MODAK
    Sex: MALE
    Address: Permanent NAHABAT, ARGORI PALLISHREE, PO : ARGORI HOWRAH 711302 WEST BENGAL INDIA
    Qualification: Basic M B B S (West Bengal University of Health Sciences), 2016
    Additional: M D ( Gent. Med. ) ( West Bengal University of Health Sciences) , 2022
    Registrar, WBMC
    VALID TILL: 31.12.2026
    """

    classifier = DocumentClassifier()
    result = classifier.process_document(test_text)

    print("\n=== CLASSIFICATION RESULTS ===")
    print(f"Success: {result.get('success')}")
    print(f"Document Type: {result.get('document_type')}")
    print(f"Classification Confidence: {result.get('classification_confidence', 0):.2f}")
    print(f"Expected Fields: {result.get('expected_fields')}")
    print(f"Is Multi-Entry: {result.get('is_multi_entry')}")
    print(f"Needs LLM Extraction: {result.get('needs_llm_extraction')}")

    # Test with another document type
    print("\n" + "=" * 60)
    print("Testing OBC Community Certificate")
    print("=" * 60)

    obc_text = """
    FORM- VII A
    Certificate No.: BOBCSDO/2025/141805
    OTHER BACKWARD CLASS CERTIFICATE
    This is to certify that Bipin Kumar Shaw
    Mother's name Geeta Devi son of Aditya Shaw
    belongs to the Teli community
    State: Bihar
    District: GAYA
    does not belong to creamy layer
    Date: 06/06/2025
    """

    result2 = classifier.process_document(obc_text)
    print(f"\nDocument Type: {result2.get('document_type')}")
    print(f"Expected Fields: {result2.get('expected_fields')}")
