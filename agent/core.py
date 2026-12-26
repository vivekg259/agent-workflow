"""A small multi-step task agent with tool routing.

How it works, in simple words:
1. You give a task in plain English, like "calculate 15 * 8 and convert 10 km to miles"
2. A mock LLM (rule-based, no API key needed) breaks it into steps
3. Each step is routed to the right tool (calculator, converter, summarizer)
4. Every step is logged, so you can see exactly what the agent did

I kept the LLM mock on purpose: the routing and tool logic is the real
learning, and a real model API can replace MockLLM later without changing
the rest.
"""
import ast
import operator
import re

# ---------- Tools ----------

_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
}


def _safe_eval(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_safe_eval(node.left), _safe_eval(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_safe_eval(node.operand))
    raise ValueError("unsupported expression")


def calculator(expression):
    """Evaluate a maths expression safely (no eval())."""
    cleaned = expression.replace("x", "*").replace("^", "**")
    tree = ast.parse(cleaned, mode="eval")
    result = _safe_eval(tree.body)
    return int(result) if float(result).is_integer() else round(result, 4)


_CONVERSIONS = {
    ("km", "miles"): lambda v: v * 0.621371,
    ("miles", "km"): lambda v: v / 0.621371,
    ("kg", "lb"): lambda v: v * 2.20462,
    ("lb", "kg"): lambda v: v / 2.20462,
    ("c", "f"): lambda v: v * 9 / 5 + 32,
    ("f", "c"): lambda v: (v - 32) * 5 / 9,
}


def unit_convert(value, from_unit, to_unit):
    key = (from_unit.lower(), to_unit.lower())
    if key not in _CONVERSIONS:
        raise ValueError(f"cannot convert {from_unit} to {to_unit}")
    return round(_CONVERSIONS[key](float(value)), 3)


def summarize(text, max_sentences=2):
    """Extractive summary: keep the first sentences, simple and honest."""
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    sentences = [s for s in sentences if s]
    return " ".join(sentences[:max_sentences])


def word_count(text):
    return len(text.split())


TOOLS = {
    "calculator": calculator,
    "unit_convert": unit_convert,
    "summarize": summarize,
    "word_count": word_count,
}

# ---------- Mock LLM: turns a task into steps ----------


class MockLLM:
    """Rule-based stand-in for an LLM planner.

    A real LLM would read the task and output steps as JSON. Here simple
    patterns do the same job for the supported tools, so the project runs
    offline with no API key and no cost.
    """

    def plan(self, task):
        steps = []
        text = task.strip()

        calc = re.search(r"calculate\s+([\d\s\.\+\-\*/x\^\(\)]+)", text, re.I)
        if calc:
            steps.append({"tool": "calculator", "args": [calc.group(1).strip()]})

        conv = re.search(
            r"convert\s+([\d\.]+)\s*(km|miles|kg|lb|c|f)\s+to\s+(km|miles|kg|lb|c|f)",
            text, re.I,
        )
        if conv:
            steps.append({
                "tool": "unit_convert",
                "args": [float(conv.group(1)), conv.group(2), conv.group(3)],
            })

        summ = re.search(r"summarize:\s*(.+)", text, re.I | re.S)
        if summ:
            steps.append({"tool": "summarize", "args": [summ.group(1).strip()]})

        count = re.search(r"count words:\s*(.+)", text, re.I | re.S)
        if count:
            steps.append({"tool": "word_count", "args": [count.group(1).strip()]})

        return steps


# ---------- Agent ----------


class Agent:
    def __init__(self, llm=None, tools=None):
        self.llm = llm or MockLLM()
        self.tools = tools or TOOLS

    def run(self, task):
        """Plan steps, run each tool, return results with a trace."""
        steps = self.llm.plan(task)
        if not steps:
            return {
                "task": task,
                "steps": [],
                "answer": "I could not find a tool for this task. "
                          "Try: calculate ..., convert ... to ..., "
                          "summarize: ..., count words: ...",
            }
        trace = []
        for step in steps:
            tool = self.tools[step["tool"]]
            try:
                result = tool(*step["args"])
                trace.append({**step, "result": result, "status": "ok"})
            except Exception as error:  # keep going, report the failed step
                trace.append({**step, "result": str(error), "status": "error"})
        answer = "; ".join(
            f"{s['tool']} = {s['result']}" for s in trace if s["status"] == "ok"
        )
        return {"task": task, "steps": trace, "answer": answer}
