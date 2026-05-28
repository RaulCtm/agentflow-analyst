"""
AgentFlow Analyst — Tool de Calculadora
Ejemplo de tool que no requiere servicios externos.
Ideal para mostrar el concepto de tools en la demo.
"""

import ast
import operator
from langchain_core.tools import tool
import logging

logger = logging.getLogger(__name__)

# Operaciones permitidas (seguridad: no eval() directo)
SAFE_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
}


def safe_eval(expr: str) -> float:
    """Evalúa expresiones matemáticas de forma segura."""
    tree = ast.parse(expr.strip(), mode='eval')

    def _eval(node):
        if isinstance(node, ast.Expression):
            return _eval(node.body)
        elif isinstance(node, ast.Constant):
            return node.value
        elif isinstance(node, ast.BinOp):
            op_func = SAFE_OPERATORS.get(type(node.op))
            if not op_func:
                raise ValueError(f"Operación no permitida: {type(node.op)}")
            return op_func(_eval(node.left), _eval(node.right))
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -_eval(node.operand)
        else:
            raise ValueError(f"Expresión no válida: {type(node)}")

    return _eval(tree)


@tool
def calculate(expression: str) -> str:
    """
    Calcula expresiones matemáticas.
    Usa esta tool cuando necesites hacer cálculos numéricos precisos.

    Args:
        expression: Expresión matemática en texto.
                   Ejemplos: "2 + 2", "100 * 1.21", "2 ** 10"

    Returns:
        El resultado del cálculo como texto.
    """
    try:
        logger.info(f"🧮 Calculando: {expression}")
        result = safe_eval(expression)

        # Formatear resultado
        if isinstance(result, float) and result.is_integer():
            formatted = str(int(result))
        else:
            formatted = f"{result:.6g}"

        logger.info(f"✅ Resultado: {formatted}")
        return f"{expression} = {formatted}"

    except ZeroDivisionError:
        return "Error: División por cero."
    except Exception as e:
        return f"No pude calcular '{expression}': {str(e)}"
