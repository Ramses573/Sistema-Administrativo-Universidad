import ast
import sys

try:
    with open('auditoria.py', 'r', encoding='utf-8') as f:
        content = f.read()
        tree = ast.parse(content)
        
    classes = [node.name for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
    print("Clases encontradas en AST:", classes)
    
    # Intenta importar
    import auditoria
    print("Módulo importado exitosamente")
    print("Contenido del módulo:", [x for x in dir(auditoria) if not x.startswith('_')])
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
