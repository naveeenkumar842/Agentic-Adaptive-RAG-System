# agentic_rag/tools/sql_tool.py

"""
SQL Tool for Agentic RAG
Allows LLM to query your PostgreSQL database directly
"""

import os
import psycopg2
from psycopg2 import sql
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

class SQLTool:
    """
    Safe SQL query tool for agentic RAG
    Read-only access with query whitelist
    """
    
    def __init__(self):
        self.connection_params = {
            'dbname': os.getenv('DB_NAME', 'pvector'),
            'user': os.getenv('DB_USER', 'postgres'),
            'password': os.getenv('DB_PASSWORD', 'postgres'),
            'host': os.getenv('DB_HOST', 'localhost'),
            'port': os.getenv('DB_PORT', '5433'),
        }
    
    def _validate_query(self, query: str) -> bool:
        """
        Validate SQL query - only SELECT allowed
        """
        query_upper = query.strip().upper()
        
        # Only SELECT queries allowed
        if not query_upper.startswith('SELECT'):
            return False
        
        # Block dangerous operations
        dangerous_keywords = [
            'DROP', 'DELETE', 'INSERT', 'UPDATE', 'ALTER',
            'CREATE', 'TRUNCATE', 'GRANT', 'REVOKE',
            'EXEC', 'EXECUTE', 'COPY', 'LOAD', 'IMPORT'
        ]
        
        for keyword in dangerous_keywords:
            if keyword in query_upper:
                return False
        
        # Block system tables
        system_tables = [
            'pg_', 'sql_', 'information_schema',
            'pg_shadow', 'pg_user', 'pg_authid'
        ]
        query_lower = query.lower()
        for table in system_tables:
            if table in query_lower:
                return False
        
        return True
    
    def execute_query(self, query: str, limit: int = 100) -> list:
        """
        Execute a safe SQL query and return results
        """
        # Validate query
        if not self._validate_query(query):
            logger.warning(f"Blocked unsafe query: {query}")
            return [{"error": "Query blocked for security reasons."}]
        
        # Add limit if not present
        if 'LIMIT' not in query.upper():
            query = f"{query} LIMIT {limit}"
        
        try:
            conn = psycopg2.connect(**self.connection_params)
            cursor = conn.cursor()
            cursor.execute(query)
            
            # Get column names
            columns = [desc[0] for desc in cursor.description] if cursor.description else []
            
            # Fetch results
            results = cursor.fetchall()
            
            # Convert to list of dicts
            formatted_results = []
            for row in results:
                formatted_results.append(dict(zip(columns, row)))
            
            cursor.close()
            conn.close()
            
            return formatted_results
            
        except Exception as e:
            logger.error(f"SQL query error: {e}")
            return [{"error": str(e)}]
    
    def get_table_schemas(self) -> str:
        """
        Get schema information for all tables
        """
        query = """
            SELECT table_name, column_name, data_type 
            FROM information_schema.columns 
            WHERE table_schema = 'public'
            ORDER BY table_name, ordinal_position
        """
        results = self.execute_query(query)
        
        if not results or "error" in results[0]:
            return "Unable to fetch schema."
        
        # Format schema as text
        schema_text = "Database Schema:\n"
        current_table = None
        for row in results:
            if row['table_name'] != current_table:
                current_table = row['table_name']
                schema_text += f"\nTable: {current_table}\n"
            schema_text += f"  - {row['column_name']}: {row['data_type']}\n"
        
        return schema_text

# Global instance
sql_tool = SQLTool()