import openai
import anthropic
import google.generativeai as genai
from typing import Optional, Dict, Any
import json
import re
from config import ai_config

class AICodeConverter:
    """Advanced AI-powered code converter using multiple AI providers"""
    
    def __init__(self):
        self.setup_clients()
    
    def setup_clients(self):
        """Initialize AI clients based on available API keys"""
        self.openai_client = None
        self.anthropic_client = None
        self.google_client = None
        
        if ai_config.has_openai:
            openai.api_key = ai_config.openai_api_key
            self.openai_client = openai
        
        if ai_config.has_anthropic:
            self.anthropic_client = anthropic.Anthropic(api_key=ai_config.anthropic_api_key)
        
        if ai_config.has_google:
            genai.configure(api_key=ai_config.google_api_key)
            self.google_client = genai.GenerativeModel('gemini-pro')
    
    def get_conversion_prompt(self, source_code: str, from_lang: str, to_lang: str) -> str:
        """Generate a detailed prompt for code conversion"""
        return f"""
You are an expert programmer specializing in code conversion between programming languages.

Task: Convert the following {from_lang} code to {to_lang} with high accuracy and best practices.

Requirements:
1. Maintain the exact same functionality and logic
2. Use idiomatic {to_lang} conventions and best practices
3. Preserve variable names and structure where possible
4. Add appropriate comments explaining complex conversions
5. Handle edge cases and error conditions properly
6. Ensure the converted code is production-ready

Source Code ({from_lang}):
```{from_lang.lower()}
{source_code}
```

Please provide:
1. The converted {to_lang} code
2. A brief explanation of key changes made
3. Any important notes about the conversion

Converted Code ({to_lang}):
"""

    def convert_with_openai(self, source_code: str, from_lang: str, to_lang: str) -> Dict[str, Any]:
        """Convert code using OpenAI GPT"""
        try:
            prompt = self.get_conversion_prompt(source_code, from_lang, to_lang)
            
            response = self.openai_client.ChatCompletion.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an expert code converter specializing in accurate language translation while maintaining functionality and best practices."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=2000,
                temperature=0.1
            )
            
            result = response.choices[0].message.content
            converted_code = self.extract_code_from_response(result, to_lang)
            
            return {
                "success": True,
                "converted_code": converted_code,
                "explanation": self.extract_explanation(result),
                "provider": "OpenAI GPT-4"
            }
        except Exception as e:
            return {"success": False, "error": f"OpenAI conversion failed: {str(e)}"}
    
    def convert_with_anthropic(self, source_code: str, from_lang: str, to_lang: str) -> Dict[str, Any]:
        """Convert code using Anthropic Claude"""
        try:
            prompt = self.get_conversion_prompt(source_code, from_lang, to_lang)
            
            response = self.anthropic_client.messages.create(
                model="claude-3-sonnet-20240229",
                max_tokens=2000,
                temperature=0.1,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            result = response.content[0].text
            converted_code = self.extract_code_from_response(result, to_lang)
            
            return {
                "success": True,
                "converted_code": converted_code,
                "explanation": self.extract_explanation(result),
                "provider": "Anthropic Claude"
            }
        except Exception as e:
            return {"success": False, "error": f"Anthropic conversion failed: {str(e)}"}
    
    def convert_with_google(self, source_code: str, from_lang: str, to_lang: str) -> Dict[str, Any]:
        """Convert code using Google Gemini"""
        try:
            prompt = self.get_conversion_prompt(source_code, from_lang, to_lang)
            
            response = self.google_client.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.1,
                    max_output_tokens=2000,
                )
            )
            
            result = response.text
            converted_code = self.extract_code_from_response(result, to_lang)
            
            return {
                "success": True,
                "converted_code": converted_code,
                "explanation": self.extract_explanation(result),
                "provider": "Google Gemini"
            }
        except Exception as e:
            return {"success": False, "error": f"Google conversion failed: {str(e)}"}
    
    def extract_code_from_response(self, response: str, language: str) -> str:
        """Extract code block from AI response"""
        # Try to find code blocks with language specification
        pattern = rf"```{language.lower()}(.*?)```"
        match = re.search(pattern, response, re.DOTALL | re.IGNORECASE)
        if match:
            return match.group(1).strip()
        
        # Try to find any code blocks
        pattern = r"```(.*?)```"
        match = re.search(pattern, response, re.DOTALL)
        if match:
            return match.group(1).strip()
        
        # If no code blocks found, try to extract based on common patterns
        lines = response.split('\n')
        code_lines = []
        in_code = False
        
        for line in lines:
            if any(keyword in line.lower() for keyword in ['converted code', 'result:', 'output:']):
                in_code = True
                continue
            elif any(keyword in line.lower() for keyword in ['explanation', 'notes:', 'changes:']):
                break
            elif in_code and line.strip():
                code_lines.append(line)
        
        return '\n'.join(code_lines) if code_lines else response.strip()
    
    def extract_explanation(self, response: str) -> str:
        """Extract explanation from AI response"""
        # Look for explanation sections
        patterns = [
            r"explanation[:\s]+(.*?)(?=\n\n|\Z)",
            r"changes made[:\s]+(.*?)(?=\n\n|\Z)",
            r"notes[:\s]+(.*?)(?=\n\n|\Z)"
        ]
        
        for pattern in patterns:
            match = re.search(pattern, response, re.DOTALL | re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return "Code converted successfully using AI."
    
    def convert_code(self, source_code: str, conversion_type: str) -> Dict[str, Any]:
        """Main conversion method with fallback between providers"""
        if conversion_type == "java_to_python":
            from_lang, to_lang = "Java", "Python"
        elif conversion_type == "python_to_java":
            from_lang, to_lang = "Python", "Java"
        else:
            return {"success": False, "error": "Invalid conversion type"}
        providers = []
        if ai_config.has_openai:
            providers.append(("OpenAI", self.convert_with_openai))
        if ai_config.has_anthropic:
            providers.append(("Anthropic", self.convert_with_anthropic))
        if ai_config.has_google:
            providers.append(("Google", self.convert_with_google))
        
        if not providers:
            return {"success": False, "error": "No AI API keys configured"}
        
        # Try each provider until one succeeds
        for provider_name, convert_func in providers:
            print(f"Trying provider: {provider_name}")
            result = convert_func(source_code, from_lang, to_lang)
            print(f"{provider_name} result: {result}")
            if result["success"]:
                return result

        return {"success": False, "error": "All AI providers failed"}

class HybridCodeConverter:
    """Hybrid converter that uses both AI and custom logic"""
    
    def __init__(self):
        self.ai_converter = AICodeConverter()
        self.custom_converter = CustomCodeConverter()
    
    def convert_code(self, source_code: str, conversion_type: str, use_ai: bool = True) -> Dict[str, Any]:
        """Convert code using AI if available, fallback to custom logic"""
        if use_ai and ai_config.has_any_api:
            # Try AI conversion first
            ai_result = self.ai_converter.convert_code(source_code, conversion_type)
            if ai_result["success"]:
                return ai_result
        
        # Fallback to custom conversion
        try:
            if conversion_type == "java_to_python":
                converted = self.custom_converter.java_to_python(source_code)
            elif conversion_type == "python_to_java":
                converted = self.custom_converter.python_to_java(source_code)
            else:
                return {"success": False, "error": "Invalid conversion type"}
            
            return {
                "success": True,
                "converted_code": converted,
                "explanation": "Converted using custom logic patterns",
                "provider": "Custom Logic"
            }
        except Exception as e:
            return {"success": False, "error": f"Conversion failed: {str(e)}"}

class CustomCodeConverter:
    """Enhanced custom code converter with more advanced patterns"""
    
    def java_to_python(self, java_code: str) -> str:
        """Enhanced Java to Python conversion"""
        python_code = java_code
        
        # Advanced Java to Python conversions
        conversions = [
            # Import statements
            (r'import\s+java\.util\.\*;', 'import collections, itertools'),
            (r'import\s+java\.util\.(\w+);', r'# Java \1 equivalent available in Python collections'),
            
            # Class declarations
            (r'public\s+class\s+(\w+)\s*{', r'class \1:'),
            (r'private\s+class\s+(\w+)\s*{', r'class \1:'),
            
            # Method declarations with return types
            (r'public\s+static\s+(\w+)\s+(\w+)\s*\((.*?)\)\s*{', r'def \2(\3):  # Returns \1'),
            (r'public\s+(\w+)\s+(\w+)\s*\((.*?)\)\s*{', r'def \2(self, \3):  # Returns \1'),
            (r'private\s+(\w+)\s+(\w+)\s*\((.*?)\)\s*{', r'def \2(self, \3):  # Returns \1'),
            
            # Main method
            (r'public\s+static\s+void\s+main\s*\(\s*String\[\]\s+\w+\s*\)\s*{', 'if __name__ == "__main__":'),
            
            # Print statements
            (r'System\.out\.println\((.*?)\);', r'print(\1)'),
            (r'System\.out\.print\((.*?)\);', r'print(\1, end="")'),
            (r'System\.err\.println\((.*?)\);', r'print(\1, file=sys.stderr)'),
            
            # Variable declarations with types
            (r'int\s+(\w+)\s*=\s*(.*?);', r'\1 = \2  # int'),
            (r'String\s+(\w+)\s*=\s*(.*?);', r'\1 = \2  # str'),
            (r'double\s+(\w+)\s*=\s*(.*?);', r'\1 = \2  # float'),
            (r'float\s+(\w+)\s*=\s*(.*?);', r'\1 = \2  # float'),
            (r'boolean\s+(\w+)\s*=\s*(.*?);', r'\1 = \2  # bool'),
            (r'char\s+(\w+)\s*=\s*(.*?);', r'\1 = \2  # char'),
            
            # Array declarations
            (r'int\[\]\s+(\w+)\s*=\s*new\s+int\[(\d+)\];', r'\1 = [0] * \2  # int array'),
            (r'String\[\]\s+(\w+)\s*=\s*new\s+String\[(\d+)\];', r'\1 = [""] * \2  # string array'),
            (r'(\w+)\[\]\s+(\w+)\s*=\s*{(.*?)};', r'\2 = [\3]  # \1 array'),
            
            # Enhanced for loops
            (r'for\s*\(\s*int\s+(\w+)\s*=\s*(\d+)\s*;\s*\1\s*<=\s*(\w+)\s*;\s*\1\+\+\s*\)', r'for \1 in range(\2, \3 + 1):'),
            (r'for\s*\(\s*int\s+(\w+)\s*=\s*(\d+)\s*;\s*\1\s*<\s*(\w+)\s*;\s*\1\+\+\s*\)', r'for \1 in range(\2, \3):'),
            (r'for\s*\(\s*int\s+(\w+)\s*=\s*(\d+)\s*;\s*\1\s*<\s*(\d+)\s*;\s*\1\+\+\s*\)', r'for \1 in range(\2, \3):'),
            (r'for\s*\(\s*(\w+)\s+(\w+)\s*:\s*(\w+)\s*\)', r'for \2 in \3:  # enhanced for loop'),
            
            # While and do-while loops
            (r'while\s*\((.*?)\)\s*{', r'while \1:'),
            (r'do\s*{', 'while True:  # do-while loop'),
            (r'}\s*while\s*\((.*?)\);', r'    if not (\1): break'),
            
            # Conditional statements
            (r'if\s*\((.*?)\)\s*{', r'if \1:'),
            (r'else\s*if\s*\((.*?)\)\s*{', r'elif \1:'),
            (r'else\s*{', r'else:'),
            (r'switch\s*\((.*?)\)\s*{', r'# Switch statement - use if/elif in Python\nif False:  # \1'),
            (r'case\s+(.*?):', r'elif \1 == variable:  # case'),
            (r'default:', r'else:  # default case'),
            
            # Exception handling
            (r'try\s*{', r'try:'),
            (r'catch\s*\(\s*(\w+)\s+(\w+)\s*\)\s*{', r'except \1 as \2:'),
            (r'finally\s*{', r'finally:'),
            (r'throw\s+new\s+(\w+)\((.*?)\);', r'raise \1(\2)'),
            
            # String operations
            (r'(\w+)\.length\(\)', r'len(\1)'),
            (r'(\w+)\.charAt\((\w+)\)', r'\1[\2]'),
            (r'(\w+)\.substring\((\w+),\s*(\w+)\)', r'\1[\2:\3]'),
            (r'(\w+)\.indexOf\((.*?)\)', r'\1.find(\2)'),
            (r'(\w+)\.toUpperCase\(\)', r'\1.upper()'),
            (r'(\w+)\.toLowerCase\(\)', r'\1.lower()'),
            
            # Math operations
            (r'Math\.abs\((.*?)\)', r'abs(\1)'),
            (r'Math\.max\((.*?),\s*(.*?)\)', r'max(\1, \2)'),
            (r'Math\.min\((.*?),\s*(.*?)\)', r'min(\1, \2)'),
            (r'Math\.pow\((.*?),\s*(.*?)\)', r'pow(\1, \2)'),
            (r'Math\.sqrt\((.*?)\)', r'math.sqrt(\1)'),
            
            # Boolean and null values
            (r'\btrue\b', 'True'),
            (r'\bfalse\b', 'False'),
            (r'\bnull\b', 'None'),
            
            # Remove Java-specific syntax
            (r';$', ''),  # Remove semicolons
            (r'^\s*}\s*$', ''),  # Remove closing braces
            (r'{\s*$', ''),  # Remove opening braces
            (r'\bpublic\s+', ''),  # Remove public keyword
            (r'\bprivate\s+', ''),  # Remove private keyword
            (r'\bstatic\s+', ''),  # Remove static keyword
        ]
        
        for pattern, replacement in conversions:
            python_code = re.sub(pattern, replacement, python_code, flags=re.MULTILINE)
        
        # Add necessary imports
        if 'math.' in python_code:
            python_code = 'import math\n' + python_code
        if 'sys.stderr' in python_code:
            python_code = 'import sys\n' + python_code
        
        return python_code
    
    def python_to_java(self, python_code: str) -> str:
        """Enhanced Python to Java conversion"""
        java_code = python_code
        
        # Advanced Python to Java conversions
        conversions = [
            # Import statements
            (r'import\s+math', '// Math functions available in Math class'),
            (r'import\s+sys', '// System functions available in System class'),
            (r'import\s+(\w+)', r'// Import \1 - check Java equivalent'),
            
            # Class definitions
            (r'class\s+(\w+):', r'public class \1 {'),
            (r'class\s+(\w+)\((.*?)\):', r'public class \1 extends \2 {'),
            
            # Function definitions
            (r'def\s+__init__\s*\(self(?:,\s*(.*?))?\):', r'public \1() {  // Constructor'),
            (r'def\s+(\w+)\s*\(self(?:,\s*(.*?))?\):', r'public void \1(\2) {'),
            (r'def\s+(\w+)\s*\((.*?)\):', r'public static void \1(\2) {'),
            
            # Main function
            (r'if\s+__name__\s*==\s*["\']__main__["\']:', 'public static void main(String[] args) {'),
            
            # Print statements
            (r'print\((.*?),\s*file\s*=\s*sys\.stderr\)', r'System.err.println(\1);'),
            (r'print\((.*?),\s*end\s*=\s*["\']["\']?\)', r'System.out.print(\1);'),
            (r'print\((.*?)\)', r'System.out.println(\1);'),
            
            # For loops
            (r'for\s+(\w+)\s+in\s+range\s*\((\d+),\s*(\d+)\s*\+\s*1\):', r'for (int \1 = \2; \1 <= \3; \1++) {'),
            (r'for\s+(\w+)\s+in\s+range\s*\((\d+),\s*(\d+)\):', r'for (int \1 = \2; \1 < \3; \1++) {'),
            (r'for\s+(\w+)\s+in\s+range\s*\((\d+)\):', r'for (int \1 = 0; \1 < \2; \1++) {'),
            (r'for\s+(\w+)\s+in\s+(\w+):', r'for (Object \1 : \2) {  // Enhanced for loop'),
            
            # While loops
            (r'while\s+(.*?):', r'while (\1) {'),
            
            # Conditional statements
            (r'if\s+(.*?):', r'if (\1) {'),
            (r'elif\s+(.*?):', r'else if (\1) {'),
            (r'else:', r'else {'),
            
            # Exception handling
            (r'try:', r'try {'),
            (r'except\s+(\w+)\s+as\s+(\w+):', r'catch (\1 \2) {'),
            (r'except\s+(\w+):', r'catch (\1 e) {'),
            (r'finally:', r'finally {'),
            (r'raise\s+(\w+)\((.*?)\)', r'throw new \1(\2);'),
            
            # String operations
            (r'len\((\w+)\)', r'\1.length()'),
            (r'(\w+)\[(\w+)\](?!\s*=)', r'\1.charAt(\2)'),  # String indexing (not assignment)
            (r'(\w+)\[(\w+):(\w+)\]', r'\1.substring(\2, \3)'),
            (r'(\w+)\.find\((.*?)\)', r'\1.indexOf(\2)'),
            (r'(\w+)\.upper\(\)', r'\1.toUpperCase()'),
            (r'(\w+)\.lower\(\)', r'\1.toLowerCase()'),
            
            # Math operations
            (r'abs\((.*?)\)', r'Math.abs(\1)'),
            (r'max\((.*?),\s*(.*?)\)', r'Math.max(\1, \2)'),
            (r'min\((.*?),\s*(.*?)\)', r'Math.min(\1, \2)'),
            (r'pow\((.*?),\s*(.*?)\)', r'Math.pow(\1, \2)'),
            (r'math\.sqrt\((.*?)\)', r'Math.sqrt(\1)'),
            
            # Boolean and None values
            (r'\bTrue\b', 'true'),
            (r'\bFalse\b', 'false'),
            (r'\bNone\b', 'null'),
            
            # List operations
            (r'(\w+)\.append\((.*?)\)', r'\1.add(\2);'),
            (r'(\w+)\.remove\((.*?)\)', r'\1.remove(\2);'),
            (r'len\((\w+)\)', r'\1.size()'),
            
            # Add semicolons and braces
            (r'^(\s*[^{}\s#].*[^:{}])$', r'\1;'),  # Add semicolons to statements
        ]
        
        for pattern, replacement in conversions:
            java_code = re.sub(pattern, replacement, java_code, flags=re.MULTILINE)
        
        # Add closing braces for indented blocks
        lines = java_code.split('\n')
        result_lines = []
        indent_stack = []
        
        for line in lines:
            stripped = line.strip()
            if stripped.endswith('{') or stripped.startswith('//'):
                current_indent = len(line) - len(line.lstrip())
                if stripped.endswith('{'):
                    indent_stack.append(current_indent)
                result_lines.append(line)
            elif stripped:
                current_indent = len(line) - len(line.lstrip())
                while indent_stack and current_indent <= indent_stack[-1]:
                    indent_stack.pop()
                    result_lines.append(' ' * (indent_stack[-1] if indent_stack else 0) + '}')
                result_lines.append(line)
            else:
                result_lines.append(line)
        
        # Close remaining blocks
        while indent_stack:
            indent_stack.pop()
            result_lines.append(' ' * (indent_stack[-1] if indent_stack else 0) + '}')
        
        return '\n'.join(result_lines)