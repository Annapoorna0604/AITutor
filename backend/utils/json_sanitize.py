import re

def sanitize_latex_in_string(val: str) -> str:
    result = []
    i = 0
    n = len(val)
    while i < n:
        if val[i] == '\\':
            if i + 1 < n:
                next_char = val[i+1]
                if next_char == '"':
                    result.append('\\"')
                    i += 2
                elif next_char == '\\':
                    result.append('\\\\')
                    i += 2
                elif next_char == '/':
                    result.append('\\/')
                    i += 2
                elif next_char in ('b', 'f'):
                    # Look ahead to see if it is a LaTeX command
                    j = i + 2
                    while j < n and val[j].isalpha():
                        j += 1
                    word = val[i+1:j]
                    is_latex = len(word) > 1
                    
                    if is_latex:
                        result.append('\\\\')
                        result.append(next_char)
                    else:
                        result.append('\\' + next_char)
                    i += 2
                elif next_char in ('n', 'r', 't'):
                    j = i + 2
                    while j < n and val[j].isalpha():
                        j += 1
                    word = val[i+1:j]
                    is_latex = len(word) > 1 or word in ("nu", "rt")
                    
                    if is_latex:
                        result.append('\\\\')
                        result.append(next_char)
                    else:
                        result.append('\\' + next_char)
                    i += 2
                elif next_char == 'u':
                    if i + 5 < n and all(c in '0123456789abcdefABCDEF' for c in val[i+2:i+6]):
                        result.append(val[i:i+6])
                        i += 6
                    else:
                        result.append('\\\\u')
                        i += 2
                else:
                    result.append('\\\\')
                    result.append(next_char)
                    i += 2
            else:
                result.append('\\\\')
                i += 1
        else:
            result.append(val[i])
            i += 1
    return "".join(result)

def sanitize_json_latex(json_str: str) -> str:
    """
    Escapes raw backslashes inside JSON double-quoted values, except when they 
    represent valid JSON escape sequences (like \\", \\\\, or plain \\n).
    This prevents LaTeX symbols like \\frac, \\beta, \\nu, \\$, and \\{ from 
    causing JSONDecodeErrors or being parsed as control characters (e.g. \\f -> form feed).
    """
    # Matches double-quoted strings in JSON
    string_pat = re.compile(r'"([^"\\]*(?:\\.[^"\\]*)*)"')
    
    def replace_string_match(match):
        val = match.group(1)
        escaped_val = sanitize_latex_in_string(val)
        return f'"{escaped_val}"'
        
    return string_pat.sub(replace_string_match, json_str)
