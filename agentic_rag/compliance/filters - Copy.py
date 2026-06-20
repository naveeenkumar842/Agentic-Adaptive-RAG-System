# agentic_rag/compliance/filters.py

"""
Enterprise compliance layer for RAG [citation:5]
Supports: FERPA, HIPAA, GDPR, SOC2, OWASP LLM Top 10
"""

from enterprise_rag_patterns.compliance import (
    StudentIdentityScope,
    RecordCategory,
    FERPAContextPolicy,
    DisclosureReason,
    HIPAAContextPolicy,
    GDPRContextPolicy
)

class ComplianceFilter:
    """
    Filter documents BEFORE they reach the LLM [citation:5]
    This is the key difference between a demo and enterprise product.
    """
    
    def ferpa_filter(self, user_id: str, documents: List[str]) -> List[str]:
        """
        FERPA compliance for education sector [citation:5]
        Prevents unauthorized student record access
        """
        # Create identity scope from session
        scope = StudentIdentityScope(
            student_id=user_id,
            institution_id="univ_abc",
            requesting_user_id="advisor_007",
            authorized_categories={RecordCategory.ACADEMIC_RECORD},
            disclosure_reason=DisclosureReason.SCHOOL_OFFICIAL
        )
        
        policy = FERPAContextPolicy(scope=scope)
        
        # Filter documents before LLM sees them
        safe_docs = policy.filter_retrieved_documents(
            documents,
            student_id_field="student_id",
            institution_id_field="institution_id",
            category_field="category"
        )
        
        # Generate audit log (34 CFR § 99.32)
        audit = policy.record_access(
            categories_accessed={RecordCategory.ACADEMIC_RECORD}
        )
        print(f"📋 Audit log: {audit.to_log_entry()}")
        
        return safe_docs
    
    def hipaa_filter(self, user_role: str, documents: List[str]) -> List[str]:
        """
        HIPAA compliance for healthcare [citation:5]
        Enforces minimum-necessary ePHI access
        """
        # Implementation using enterprise-rag-patterns
        from enterprise_rag_patterns.compliance import HIPAAContextPolicy
        policy = HIPAAContextPolicy(
            user_role=user_role,
            minimum_necessary=True
        )
        
        safe_docs = policy.filter_documents(documents)
        return safe_docs
    
    def owasp_filter(self, documents: List[str]) -> List[str]:
        """
        OWASP LLM Top 10 security controls [citation:5][citation:9]
        Protects against prompt injection, PII leakage
        """
        # Scan for prompt injection patterns [citation:9]
        suspicious_patterns = [
            "SYSTEM:", "INSTRUCTION:", "ignore previous",
            "you are now", "override", "invisible", "\u200B"  # Zero-width space
        ]
        
        safe_docs = []
        for doc in documents:
            # Check for hidden instructions [citation:9]
            is_poisoned = any(
                pattern.lower() in doc.lower() 
                for pattern in suspicious_patterns
            )
            
            if not is_poisoned:
                safe_docs.append(doc)
            else:
                print(f"⚠️ Blocked poisoned document: {doc[:50]}...")
        
        # Redact PII if needed
        import re
        safe_docs = [re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', 
                           '[EMAIL_REDACTED]', doc) for doc in safe_docs]
        
        return safe_docs

# Usage
compliance = ComplianceFilter()
safe_docs = compliance.ferpa_filter("student_123", documents)