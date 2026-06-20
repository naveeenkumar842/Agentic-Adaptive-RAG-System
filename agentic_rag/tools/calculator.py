# agentic_rag/tools/calculator.py

"""
Calculator Tool for Agentic RAG
Allows LLM to perform arithmetic operations
"""

import re
import math
from typing import Union, Optional

class CalculatorTool:
    """
    Safe calculator tool for LLM agents
    Supports basic arithmetic + advanced functions
    """
    
    # Whitelist of safe functions
    SAFE_FUNCTIONS = {
        'abs': abs,
        'round': round,
        'min': min,
        'max': max,
        'sum': sum,
        'len': len,
        'float': float,
        'int': int,
        'str': str,
    }
    
    SAFE_OPERATORS = {'+', '-', '*', '/', '%', '**', '//'}
    
    def __init__(self):
        self.allowed_names = {**self.SAFE_FUNCTIONS}
        self.allowed_names.update({
            'math': math,
            'pi': math.pi,
            'e': math.e,
        })
    
    def _is_safe(self, expression: str) -> bool:
        """Check if expression is safe to evaluate"""
        # Check for dangerous patterns
        dangerous_patterns = [
            r'__import__', r'eval', r'exec', r'compile',
            r'open\(', r'file\(', r'input\(', r'raw_input\(',
            r'system\(', r'subprocess', r'popen', r'globals\(', r'locals\(',
            r'importlib', r'builtins', r'os\.', r'sys\.', r'__dict__',
            r'__class__', r'__base__', r'__subclasses__', r'__mro__',
            r'__bases__', r'__globals__', r'__builtins__', r'__import__'
        ]
        
        for pattern in dangerous_patterns:
            if re.search(pattern, expression):
                return False
        
        # Check for allowed characters only
        allowed = re.match(r'^[\d+\-*/().%\s,=a-zA-Z_]+$', expression)
        return bool(allowed)
    
    def calculate(self, expression: str) -> Union[float, str]:
        """
        Safely evaluate mathematical expression
        """
        if not expression or not expression.strip():
            return "No expression provided."
        
        # Clean the expression
        expression = expression.strip().lower()
        
        # Safety check
        if not self._is_safe(expression):
            return "⚠️ Expression contains unsafe patterns."
        
        try:
            # Evaluate with limited scope
            result = eval(expression, {"__builtins__": {}}, self.allowed_names)
            return result
        except ZeroDivisionError:
            return "Division by zero error."
        except Exception as e:
            return f"Calculation error: {str(e)}"
    
    def get_tool_description(self) -> str:
        """Return tool description for the LLM"""
        return """
Calculator Tool:
- Performs arithmetic operations
- Examples: '2 + 2', 'sqrt(16)', 'round(3.14159, 2)'
- Supported functions: abs, round, min, max, sum, len, float, int
- Supported math: math.pi, math.e, math.sqrt, math.sin, math.cos, math.log
"""

# Global instance
calculator_tool = CalculatorTool()