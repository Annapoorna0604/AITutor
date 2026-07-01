import re
import json
from pydantic import BaseModel, ValidationError
from utils.json_sanitize import sanitize_json_latex

def validate_json_schema(raw_str: str, schema_model: type) -> bool:
    """
    Validates that a string is a valid JSON document and conforms 
    to the given Pydantic BaseModel schema.
    """
    try:
        # Strip potential markdown code fences if they are left in
        cleaned = raw_str.strip().removeprefix("```json").removesuffix("```").strip()
        data = json.loads(cleaned)
        
        # If the schema model is a list, check lists or Pydantic lists
        if isinstance(data, list):
            for item in data:
                schema_model(**item)
        elif isinstance(data, dict):
            # If the schema is nested, check it directly
            if "problems" in data and isinstance(data["problems"], list):
                for item in data["problems"]:
                    schema_model(**item)
            else:
                schema_model(**data)
        return True
    except (json.JSONDecodeError, ValidationError) as e:
        print(f"[Validator Error] JSON/Schema Validation failed: {e}")
        return False

def validate_latex_balance(text: str) -> bool:
    """
    Checks that inline ($...$) and block ($$...$$) LaTeX delimiters are balanced 
    and that all curly braces/brackets inside LaTeX formulas are properly closed.
    """
    # Count occurrences of unescaped inline/block math symbols
    # A backslash preceding a $ means it is escaped (\$) and not a delimiter.
    # Replace escaped \$ to avoid matching
    temp_text = text.replace(r"\$", "")
    
    # 1. Check double dollar blocks ($$...$$)
    double_dollars = re.findall(r"\$\$", temp_text)
    if len(double_dollars) % 2 != 0:
        print(f"[Validator Error] Unbalanced display math ($$) found. Count: {len(double_dollars)}")
        return False
        
    # Remove double dollars to avoid false positives for single dollars
    temp_text = temp_text.replace("$$", "")
    
    # 2. Check single dollar inline blocks ($...$)
    single_dollars = re.findall(r"\$", temp_text)
    if len(single_dollars) % 2 != 0:
        print(f"[Validator Error] Unbalanced inline math ($) found. Count: {len(single_dollars)}")
        return False

    # 3. Check bracket balance in latex segments
    # Find all text sections wrapped in $...$
    math_segments = re.findall(r"\$([^\$]+)\$", temp_text)
    for seg in math_segments:
        # Validate braces { } balance inside LaTeX command arguments
        open_braces = seg.count("{")
        close_braces = seg.count("}")
        if open_braces != close_braces:
            print(f"[Validator Error] Unbalanced LaTeX curly braces found in math segment: '{seg}'")
            return False
            
    return True

def validate_mermaid_syntax(text: str) -> bool:
    """
    Verifies that a Mermaid diagram has basic syntax compliance:
    - Declares a layout (e.g., graph, flowchart, sequenceDiagram)
    - Node definitions containing spaces or special characters are quoted
    - Does not contain invalid Python (#) or JS (//) comments
    """
    # Find all mermaid blocks
    mermaid_blocks = re.findall(r"```mermaid\s*([\s\S]*?)```", text)
    if not mermaid_blocks:
        # If no mermaid block is found, it is technically balanced (vacuously true)
        return True
        
    for block in mermaid_blocks:
        lines = [line.strip() for line in block.split("\n") if line.strip()]
        if not lines:
            continue
            
        # 1. Check layout declaration is present
        header = lines[0].lower()
        valid_headers = ["graph", "flowchart", "sequencediagram", "classdiagram", "statediagram", "erdiagram", "gantt", "pie", "gitgraph"]
        if not any(header.startswith(h) for h in valid_headers):
            print(f"[Validator Error] Mermaid block lacks a valid layout header: '{lines[0]}'")
            return False
            
        # 2. Check comment syntax
        for i, line in enumerate(lines):
            # Mermaid comments start with %%. Python # or JS // are invalid.
            # We ignore matches inside quotes.
            clean_line = re.sub(r'"[^"]*"', '', line).strip()
            if clean_line.startswith("#") or clean_line.startswith("//"):
                print(f"[Validator Error] Invalid comment syntax '{line}' in Mermaid diagram line {i+1}")
                return False
                
            # 3. Check for unquoted node labels with spaces or brackets
            # E.g. A[Label with spaces] or B(unquoted text)
            # Standard formats: NodeID["Label"] or NodeID["Label (Info)"]
            # Look for node definitions like: ID[Label with space]
            # Valid label: NodeID["Text"]
            # Invalid label: NodeID[Text containing space or parenthesis]
            # Let's search for node shape delimiters like [, (, {, [, (
            match = re.search(r'\b\w+\s*([\[\(\{\>])\s*([^"\]\)\}]+)\s*([\]\)\}])', clean_line)
            if match:
                shape_start = match.group(1)
                label_text = match.group(2).strip()
                # If the label has a space, parenthesis, or math symbol and is not wrapped in quotes, it's invalid
                if any(c in label_text for c in [' ', '(', ')', '$', '&', '/']) and not (label_text.startswith('"') and label_text.endswith('"')):
                    # Check if it was double-quoted originally
                    print(f"[Validator Error] Unquoted Mermaid label containing special characters found: '{line}'")
                    return False
                    
    return True


def test_validate_latex_balance():
    assert validate_latex_balance("This is $a^2 + b^2 = c^2$ inline math.") is True
    assert validate_latex_balance("This is $$E = mc^2$$ display math.") is True
    assert validate_latex_balance("Unbalanced $ inline math") is False
    assert validate_latex_balance("Unbalanced $$ display math") is False
    assert validate_latex_balance("Escaped \\$ should be ignored.") is True
    assert validate_latex_balance("LaTeX with balanced braces: $\\frac{a}{b}$") is True
    assert validate_latex_balance("LaTeX with unbalanced braces: $\\frac{a}{b") is False


def test_validate_mermaid_syntax():
    valid_graph = """
    ```mermaid
    graph TD
        A["Start Page"] --> B["Next Page"]
        C["Another (one)"] --> D
    ```
    """
    assert validate_mermaid_syntax(valid_graph) is True

    invalid_graph_no_header = """
    ```mermaid
    A --> B
    ```
    """
    assert validate_mermaid_syntax(invalid_graph_no_header) is False

    invalid_graph_comments = """
    ```mermaid
    graph LR
        # Invalid comment syntax
        A --> B
    ```
    """
    assert validate_mermaid_syntax(invalid_graph_comments) is False

    invalid_graph_unquoted_spaces = """
    ```mermaid
    graph TD
        A[Label with spaces] --> B
    ```
    """
    assert validate_mermaid_syntax(invalid_graph_unquoted_spaces) is False


def test_sanitize_json_latex():
    # Test JSON with unescaped backslashes in latex commands
    raw_json = '{"question": "What is \\\\frac{1}{2} + \\\\beta?", "answer": "\\\\nu"}'
    sanitized = sanitize_json_latex(raw_json)
    import json
    parsed = json.loads(sanitized)
    assert parsed["question"] == "What is \\frac{1}{2} + \\beta?"
    assert parsed["answer"] == "\\nu"


def test_validate_json_schema():
    class DummyModel(BaseModel):
        name: str
        value: int

    valid_json = '{"name": "test", "value": 123}'
    assert validate_json_schema(valid_json, DummyModel) is True

    invalid_json_missing_field = '{"name": "test"}'
    assert validate_json_schema(invalid_json_missing_field, DummyModel) is False

    invalid_json_malformed = '{"name": "test", "value": 123'
    assert validate_json_schema(invalid_json_malformed, DummyModel) is False
