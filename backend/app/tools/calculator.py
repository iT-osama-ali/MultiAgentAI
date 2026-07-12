"""
Calculator tool for mathematical operations.
"""
import ast
import operator
from typing import Dict, Any

from app.tools.base import BaseTool, ToolOutput
from app.utils.logger import get_logger

logger = get_logger(__name__)


class CalculatorTool(BaseTool):
    """Tool for performing mathematical calculations."""
    
    name = "calculator"
    description = """Useful for performing mathematical calculations.
    Input should be a valid mathematical expression as a string.
    Examples: "2 + 2", "10 * 5 + 3", "100 / 4"
    Supports: +, -, *, /, **, (), and numbers."""
    
    # Safe operators
    OPERATORS = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.USub: operator.neg,
    }
    
    def _eval_expr(self, node):
        """Safely evaluate an expression node."""
        if isinstance(node, ast.Num):
            return node.n
        elif isinstance(node, ast.BinOp):
            left = self._eval_expr(node.left)
            right = self._eval_expr(node.right)
            return self.OPERATORS[type(node.op)](left, right)
        elif isinstance(node, ast.UnaryOp):
            operand = self._eval_expr(node.operand)
            return self.OPERATORS[type(node.op)](operand)
        else:
            raise ValueError(f"Unsupported operation: {type(node)}")
    
    async def execute(self, expression: str) -> ToolOutput:
        """
        Execute a mathematical calculation.
        
        Args:
            expression: Mathematical expression to evaluate
            
        Returns:
            ToolOutput with calculation result
        """
        try:
            logger.info("Calculating", expression=expression)
            
            # Parse and evaluate safely
            tree = ast.parse(expression, mode='eval')
            result = self._eval_expr(tree.body)
            
            logger.info("Calculation successful", expression=expression, result=result)
            
            return ToolOutput(
                success=True,
                result=result
            )
            
        except Exception as e:
            error_msg = f"Calculation error: {str(e)}"
            logger.error("Calculation failed", expression=expression, error=str(e))
            
            return ToolOutput(
                success=False,
                result=None,
                error=error_msg
            )
