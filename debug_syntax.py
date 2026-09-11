import ast

try:
    with open('auditoria.py', 'r', encoding='utf-8') as f:
        code = f.read()
    
    # Intenta compilar
    compile(code, 'auditoria.py', 'exec')
    print("✓ El código compila sin errores de sintaxis")
    
    # Intenta parsear
    tree = ast.parse(code)
    classes = [node.name for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
    print(f"Clases encontradas: {classes}")
    
except SyntaxError as e:
    print(f"ERROR de sintaxis: {e}")
    print(f"Línea {e.lineno}: {e.text}")
    print(f"Mensaje: {e.msg}")
except Exception as e:
    print(f"ERROR: {e}")
