import ast
from typing import Dict, Any, Callable, List, Optional

# Tool Registry (simple functions nodes can call)
tool_registry: Dict[str, Callable] = {}

def register_tool(name: str):
    def decorator(func):
        tool_registry[name] = func
        return func
    return decorator

@register_tool("extract_functions")
def extract_functions(code: str) -> List[Dict[str, Any]]:
    tree = ast.parse(code)
    functions = []
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            functions.append({
                "name": node.name,
                "body": ast.unparse(node)
            })
    return functions

@register_tool("calculate_complexity")
def calculate_complexity(func_body: str) -> int:
    # Simple cyclomatic complexity approximation: count control flow keywords
    tree = ast.parse(func_body)
    count = 1  # Base
    for node in ast.walk(tree):
        if isinstance(node, (ast.If, ast.For, ast.While, ast.Try, ast.With)):
            count += 1
    return count

@register_tool("detect_issues")
def detect_issues(func_body: str) -> List[str]:
    issues = []
    lines = func_body.splitlines()
    if len(lines) > 20:
        issues.append("Function too long")
    # Simple keyword check
    if "global" in func_body:
        issues.append("Uses global variables")
    return issues

@register_tool("suggest_improvements")
def suggest_improvements(issues: List[str]) -> List[str]:
    suggestions = []
    for issue in issues:
        if issue == "Function too long":
            suggestions.append("Split into smaller functions")
        if issue == "Uses global variables":
            suggestions.append("Pass variables as parameters")
    return suggestions

# Node Registry (functions that modify state, can call tools)
node_registry: Dict[str, Callable[[Dict[str, Any], Dict[str, Callable]], Dict[str, Any]]] = {}

def register_node(name: str):
    def decorator(func):
        node_registry[name] = func
        return func
    return decorator

@register_node("extract_functions")
def extract_functions_node(state: Dict[str, Any], tools: Dict[str, Callable]) -> Dict[str, Any]:
    state["functions"] = tools["extract_functions"](state["code"])
    return state

@register_node("check_complexity")
def check_complexity_node(state: Dict[str, Any], tools: Dict[str, Callable]) -> Dict[str, Any]:
    complexity = {}
    for func in state.get("functions", []):
        complexity[func["name"]] = tools["calculate_complexity"](func["body"])
    state["complexity"] = complexity
    return state

@register_node("detect_issues")
def detect_issues_node(state: Dict[str, Any], tools: Dict[str, Callable]) -> Dict[str, Any]:
    issues = []
    for func in state.get("functions", []):
        issues.extend(tools["detect_issues"](func["body"]))
    state["issues"] = issues
    # Simulate score: 100 - 10 * len(issues) - sum(complexity.values())
    state["quality_score"] = max(0, 100 - 10 * len(issues) - sum(state.get("complexity", {}).values()))
    return state

@register_node("suggest_improvements")
def suggest_improvements_node(state: Dict[str, Any], tools: Dict[str, Callable]) -> Dict[str, Any]:
    state["suggestions"] = tools["suggest_improvements"](state.get("issues", []))
    # Simulate code improvement: append suggestions as comments to code
    state["code"] += "\n# Suggestions:\n" + "\n".join(["# " + s for s in state["suggestions"]])
    return state

# Condition Registry
condition_registry: Dict[str, Callable[[Dict[str, Any]], bool]] = {}

def register_condition(name: str):
    def decorator(func):
        condition_registry[name] = func
        return func
    return decorator

@register_condition("quality_threshold_met")
def quality_threshold_met(state: Dict[str, Any]) -> bool:
    return state.get("quality_score", 0) >= 80

@register_node("check_condition")
def check_condition_node(state: Dict[str, Any], tools: Dict[str, Callable]) -> Dict[str, Any]:
    return state