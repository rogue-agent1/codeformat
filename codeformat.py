#!/usr/bin/env python3
"""codeformat - Simple multi-language code formatter."""
import argparse, re, sys, os

def format_python(code):
    lines = code.split('\n')
    result = []
    for line in lines:
        # Normalize whitespace around operators
        line = re.sub(r'\s*([=!<>]=|[+\-*/]=)\s*', r' \1 ', line)
        # Remove trailing whitespace
        line = line.rstrip()
        result.append(line)
    # Remove multiple blank lines
    cleaned = []
    prev_blank = False
    for line in result:
        if not line.strip():
            if not prev_blank: cleaned.append(line)
            prev_blank = True
        else:
            cleaned.append(line)
            prev_blank = False
    return '\n'.join(cleaned)

def format_json(code):
    import json
    try:
        data = json.loads(code)
        return json.dumps(data, indent=2, ensure_ascii=False)
    except json.JSONDecodeError as e:
        print(f"JSON error: {e}", file=sys.stderr)
        return code

def format_xml(code):
    """Basic XML indentation."""
    import xml.dom.minidom
    try:
        dom = xml.dom.minidom.parseString(code)
        return dom.toprettyxml(indent='  ')
    except:
        return code

def format_sql(code):
    keywords = ['SELECT','FROM','WHERE','AND','OR','ORDER BY','GROUP BY','HAVING',
                'JOIN','LEFT JOIN','RIGHT JOIN','INNER JOIN','ON','INSERT INTO',
                'VALUES','UPDATE','SET','DELETE FROM','CREATE TABLE','ALTER TABLE',
                'DROP TABLE','LIMIT','OFFSET','UNION','AS','IN','NOT','NULL',
                'BETWEEN','LIKE','EXISTS','CASE','WHEN','THEN','ELSE','END']
    result = code
    for kw in sorted(keywords, key=len, reverse=True):
        result = re.sub(rf'\b{kw}\b', kw, result, flags=re.I)
    # Newlines before major keywords
    for kw in ['SELECT','FROM','WHERE','ORDER BY','GROUP BY','HAVING','JOIN','LEFT JOIN','LIMIT','UNION']:
        result = re.sub(rf'\s+({kw})\b', f'\n{kw}', result)
    return result.strip()

def format_css(code):
    # One property per line
    code = re.sub(r';\s*', ';\n  ', code)
    code = re.sub(r'\{\s*', ' {\n  ', code)
    code = re.sub(r'\s*\}', '\n}\n', code)
    return code.strip()

FORMATTERS = {
    'python': format_python, 'py': format_python,
    'json': format_json,
    'xml': format_xml, 'html': format_xml,
    'sql': format_sql,
    'css': format_css,
}

def main():
    p = argparse.ArgumentParser(description='Code formatter')
    p.add_argument('file', nargs='?')
    p.add_argument('-l', '--lang', help='Language (auto-detected from extension)')
    p.add_argument('-i', '--in-place', action='store_true')
    p.add_argument('-o', '--output')
    p.add_argument('--list', action='store_true', help='List supported languages')
    args = p.parse_args()

    if args.list:
        for lang in sorted(set(FORMATTERS.keys())):
            print(f"  {lang}")
        return

    lang = args.lang
    if not lang and args.file:
        ext = args.file.rsplit('.', 1)[-1].lower()
        lang = ext

    if not lang:
        print("Specify --lang or provide a file with extension"); sys.exit(1)

    formatter = FORMATTERS.get(lang)
    if not formatter:
        print(f"Unsupported language: {lang}"); sys.exit(1)

    code = open(args.file).read() if args.file else sys.stdin.read()
    result = formatter(code)

    if args.in_place and args.file:
        with open(args.file, 'w') as f: f.write(result)
        print(f"Formatted {args.file}")
    elif args.output:
        with open(args.output, 'w') as f: f.write(result)
    else:
        print(result)

if __name__ == '__main__':
    main()
