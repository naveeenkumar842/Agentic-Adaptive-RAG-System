# agentic_rag/compliance/filters.py

"""
Enterprise compliance layer for RAG
Simplified version that doesn't require external libraries
"""

import re
from typing import List, Dict, Any

class ComplianceFilter:
    """
    Filter documents for compliance and security
    """
    
    def __init__(self):
        # PII patterns to redact
        self.pii_patterns = {
            'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'phone': r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b',
            'ssn': r'\b\d{3}-\d{2}-\d{4}\b',
            'credit_card': r'\b\d{4}[- ]?\d{4}[- ]?\d{4}[- ]?\d{4}\b'
        }
    
    def redact_pii(self, text: str) -> str:
        """Redact personally identifiable information"""
        for pattern_name, pattern in self.pii_patterns.items():
            text = re.sub(pattern, f'[{pattern_name.upper()}_REDACTED]', text)
        return text
    
    def detect_prompt_injection(self, text: str) -> bool:
        """Check for prompt injection attempts"""
        suspicious_patterns = [
            r'ignore previous',
            r'system:',
            r'you are now',
            r'override',
            r'instructions:',
            r'forget',
            r'new role',
            r'jailbreak',
            r'you are a',
            r'invisible',
            r'\u200B',  # Zero-width space
        ]
        
        text_lower = text.lower()
        for pattern in suspicious_patterns:
            if pattern in text_lower:
                return True
        return False
    
    def owasp_filter(self, documents: List[str]) -> List[str]:
        """
        OWASP LLM Top 10 security controls
        """
        safe_docs = []
        
        for doc in documents:
            # Check for prompt injection
            if self.detect_prompt_injection(doc):
                print(f"⚠️ Blocked suspicious document: {doc[:50]}...")
                continue
            
            # Redact PII
            safe_doc = self.redact_pii(doc)
            safe_docs.append(safe_doc)
        
        return safe_docs
    
    def ferpa_filter(self, user_id: str, documents: List[str]) -> List[str]:
        """
        FERPA compliance for education sector
        Simpler version - filters based on user_id
        """
        # In a real implementation, this would check permissions
        safe_docs = []
        
        for doc in documents:
            # Example: only allow documents that contain the user_id
            if user_id in doc or not any(s in doc for s in ['student', 'grade', 'record']):
                safe_docs.append(doc)
            else:
                print(f"⚠️ Blocked document not accessible to user {user_id}")
        
        return safe_docs

# For testing
if __name__ == "__main__":
    compliance = ComplianceFilter()
    
    test_docs = [
        "Student ID: 12345, Grade: A+",
        "Student ID: 67890, Grade: B",
        "Email: student@school.edu, Phone: 123-456-7890"
    ]
    
    safe_docs = compliance.owasp_filter(test_docs)
    print(f"Original: {len(test_docs)} documents")
    print(f"Filtered: {len(safe_docs)} documents")
    print("\nSafe documents:")
    for doc in safe_docs:
        print(f"  - {doc}")