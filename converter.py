"""
converter.py - The AI Brain of Legacy Lifeline
This module uses Amazon Bedrock (Claude) to convert legacy code to Python 3.12
"""

import boto3
import json
import re
from typing import Optional


# ─────────────────────────────────────────────
# STEP 1: Connect to Amazon Bedrock
# ─────────────────────────────────────────────
def get_bedrock_client():
    """Create a connection to Amazon Bedrock in Mumbai region."""
    client = boto3.client(
        service_name="bedrock-runtime",
        region_name="ap-south-1"  # Mumbai region (closest to India)
    )
    return client


# ─────────────────────────────────────────────
# STEP 2: Build the AI Prompt
# This is the "instruction manual" we give to Claude AI
# ─────────────────────────────────────────────
def build_conversion_prompt(legacy_code: str, source_language: str) -> str:
    """
    Build a detailed prompt that tells Claude AI exactly what to do.
    Think of this as giving very clear instructions to a very smart translator.
    """
    prompt = f"""You are an expert code modernization assistant called "Legacy Lifeline".
Your job is to convert {source_language} code into clean, modern Python 3.12.

You must do the following:
1. UNDERSTAND the INTENT and LOGIC of the original code (not just translate syntax)
2. REFACTOR into Pythonic structures (use list comprehensions, dataclasses, type hints, etc.)
3. ADD detailed docstrings for every function and class
4. ADD inline comments explaining complex logic
5. OPTIMIZE for performance where possible (use NumPy for loops, etc.)
6. Make code modular and ready for AWS Lambda deployment

Here is the {source_language} code to convert:

```{source_language.lower()}
{legacy_code}
```

Respond in this EXACT format:

### PYTHON_CODE ###
[Write the complete, clean Python 3.12 code here]

### EXPLANATION ###
[Write a simple explanation of what the original code did and what changes you made]

### README ###
[Write a short README section explaining how to use this converted module]

Important rules:
- Use Python 3.12 features and modern syntax
- Add type hints to all functions
- Use f-strings instead of % formatting
- Replace C-style for loops with Python comprehensions where possible
- Make the code production-ready
"""
    return prompt


# ─────────────────────────────────────────────
# STEP 3: Call Claude AI on Amazon Bedrock
# ─────────────────────────────────────────────
def call_bedrock_claude(prompt: str) -> str:
    """
    Send our prompt to Claude AI on Amazon Bedrock and get the response.
    This is like sending a message to the AI and waiting for its reply.
    """
    client = get_bedrock_client()
    
    # This is the message format Claude expects
    request_body = {
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 8000,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ]
    }
    
    # Send request to Claude 3.5 Sonnet (the powerful Claude model on Bedrock)
    response = client.invoke_model(
        modelId="anthropic.claude-3-5-sonnet-20241022-v2:0",
        body=json.dumps(request_body),
        contentType="application/json",
        accept="application/json"
    )
    
    # Read and parse the response
    response_body = json.loads(response["body"].read())
    return response_body["content"][0]["text"]


# ─────────────────────────────────────────────
# STEP 4: Parse the AI Response
# Extract the Python code, explanation, and README separately
# ─────────────────────────────────────────────
def parse_ai_response(response_text: str) -> dict:
    """
    The AI gives us a response with code + explanation + README.
    This function separates them into individual pieces.
    """
    result = {
        "python_code": "",
        "explanation": "",
        "readme": ""
    }
    
    # Extract Python code section
    code_match = re.search(
        r"### PYTHON_CODE ###\s*(.*?)(?=### EXPLANATION ###|$)",
        response_text,
        re.DOTALL
    )
    if code_match:
        code = code_match.group(1).strip()
        # Remove markdown code fences if present
        code = re.sub(r"^```python\n?", "", code)
        code = re.sub(r"\n?```$", "", code)
        result["python_code"] = code.strip()
    
    # Extract explanation section
    explanation_match = re.search(
        r"### EXPLANATION ###\s*(.*?)(?=### README ###|$)",
        response_text,
        re.DOTALL
    )
    if explanation_match:
        result["explanation"] = explanation_match.group(1).strip()
    
    # Extract README section
    readme_match = re.search(
        r"### README ###\s*(.*?)$",
        response_text,
        re.DOTALL
    )
    if readme_match:
        result["readme"] = readme_match.group(1).strip()
    
    # Fallback: if parsing fails, put everything in python_code
    if not result["python_code"]:
        result["python_code"] = response_text
    
    return result


# ─────────────────────────────────────────────
# STEP 5: Generate Documentation
# ─────────────────────────────────────────────
def generate_documentation(python_code: str, original_code: str, source_language: str) -> str:
    """
    Use AI to generate a comprehensive README.md for the converted project.
    """
    client = get_bedrock_client()
    
    doc_prompt = f"""Generate a professional README.md file for this converted Python module.

Original Language: {source_language}
Converted Python Code:
```python
{python_code[:2000]}  # First 2000 chars for context
```

The README should include:
1. Project title and description
2. What the original code did
3. How the Python version improves on it
4. Installation instructions (pip install requirements)
5. Usage example
6. AWS Lambda deployment instructions
7. Author section

Make it professional and developer-friendly. Use proper Markdown formatting."""

    request_body = {
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 2000,
        "messages": [{"role": "user", "content": doc_prompt}]
    }
    
    response = client.invoke_model(
        modelId="anthropic.claude-3-5-sonnet-20241022-v2:0",
        body=json.dumps(request_body),
        contentType="application/json",
        accept="application/json"
    )
    
    response_body = json.loads(response["body"].read())
    return response_body["content"][0]["text"]


# ─────────────────────────────────────────────
# MAIN FUNCTION: Convert Legacy Code to Python
# This is the function that does everything!
# ─────────────────────────────────────────────
def convert_legacy_code(legacy_code: str, source_language: str) -> dict:
    """
    Main function: Takes legacy code and returns converted Python code.
    
    Args:
        legacy_code: The old C/C++/Java code as a string
        source_language: "C", "C++", or "Java"
    
    Returns:
        Dictionary with python_code, explanation, readme, and full_readme
    """
    print(f"🚀 Starting conversion from {source_language} to Python 3.12...")
    
    # Step 1: Build the prompt
    prompt = build_conversion_prompt(legacy_code, source_language)
    
    # Step 2: Call Claude AI
    print("🤖 Calling Amazon Bedrock (Claude AI)...")
    ai_response = call_bedrock_claude(prompt)
    
    # Step 3: Parse the response
    print("📝 Parsing AI response...")
    result = parse_ai_response(ai_response)
    
    # Step 4: Generate full README
    print("📄 Generating documentation...")
    if result["python_code"]:
        result["full_readme"] = generate_documentation(
            result["python_code"], 
            legacy_code, 
            source_language
        )
    else:
        result["full_readme"] = "# Documentation generation failed"
    
    print("✅ Conversion complete!")
    return result


# ─────────────────────────────────────────────
# QUICK TEST (run this file directly to test)
# ─────────────────────────────────────────────
if __name__ == "__main__":
    # Simple C code example for testing
    test_c_code = """
#include <stdio.h>

int fibonacci(int n) {
    if (n <= 1) return n;
    return fibonacci(n-1) + fibonacci(n-2);
}

int main() {
    int i;
    for (i = 0; i < 10; i++) {
        printf("%d ", fibonacci(i));
    }
    printf("\\n");
    return 0;
}
"""
    
    result = convert_legacy_code(test_c_code, "C")
    print("\n=== CONVERTED PYTHON CODE ===")
    print(result["python_code"])
    print("\n=== EXPLANATION ===")
    print(result["explanation"])