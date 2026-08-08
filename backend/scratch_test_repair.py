import json

def repair_truncated_json(s: str) -> str:
    """
    Attempts to repair a truncated JSON string by closing open quotes, brackets, and braces.
    If parsing still fails, it tries to truncate up to the last complete element (e.g. before the last comma)
    and then re-closes the JSON.
    """
    s = s.strip()
    if not s:
        return "{}"
    
    # Try direct repair first
    repaired = _close_json_brackets(s)
    try:
        json.loads(repaired)
        return repaired
    except json.JSONDecodeError:
        pass
    
    # If direct repair fails, we try to truncate from the end of the original string
    # back to the last separator, and then try closing again.
    original_len = len(s)
    for i in range(original_len - 1, 0, -1):
        char = s[i]
        if char in (',', '{', '['):
            candidate = s[:i].strip()
            repaired = _close_json_brackets(candidate)
            try:
                json.loads(repaired)
                return repaired
            except json.JSONDecodeError:
                continue
                
    return "{}"

def _close_json_brackets(s: str) -> str:
    in_string = False
    escaped = False
    clean_chars = []
    
    for char in s:
        if in_string:
            if escaped:
                escaped = False
            elif char == '\\':
                escaped = True
            elif char == '"':
                in_string = False
        else:
            if char == '"':
                in_string = True
        clean_chars.append(char)
    
    if in_string:
        if escaped and clean_chars and clean_chars[-1] == '\\':
            clean_chars.pop()
        clean_chars.append('"')
    
    reconstructed = "".join(clean_chars)
    
    stack = []
    in_string = False
    escaped = False
    
    i = 0
    while i < len(reconstructed):
        char = reconstructed[i]
        if in_string:
            if escaped:
                escaped = False
            elif char == '\\':
                escaped = True
            elif char == '"':
                in_string = False
        else:
            if char == '"':
                in_string = True
            elif char == '{':
                stack.append('{')
            elif char == '[':
                stack.append('[')
            elif char == '}':
                if stack and stack[-1] == '{':
                    stack.pop()
            elif char == ']':
                if stack and stack[-1] == '[':
                    stack.pop()
        i += 1
        
    temp = reconstructed.strip()
    while temp and temp[-1] in (',', ':', '{', '['):
        if temp[-1] in ('{', '['):
            if stack:
                stack.pop()
        temp = temp[:-1].strip()
    
    closing = []
    for sym in reversed(stack):
        if sym == '{':
            closing.append('}')
        elif sym == '[':
            closing.append(']')
            
    return temp + "".join(closing)

# Test cases
test_cases = [
    '{"category": "Medical", "summary": "Patient John Doe was seen',
    '{"category": "Medical", "important_dates": [{"date": "2026-08-01", "description": "Consultation"',
    '{"category": "Medical", "important_dates": [{"date": "2026-08-01"',
    '{"category": "Medical", "important_dates": [',
    '{"category": "Medical", "important_dates": []',
]

for i, tc in enumerate(test_cases):
    repaired = repair_truncated_json(tc)
    try:
        parsed = json.loads(repaired)
        print(f"Case {i+1} repaired successfully: {parsed}")
    except Exception as e:
        print(f"Case {i+1} failed to repair: {e} | Original: {tc} | Repaired: {repaired}")
