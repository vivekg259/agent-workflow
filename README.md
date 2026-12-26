# Agent Workflow

A small multi-step task agent in pure Python. Give it a task in plain English, it breaks the task into steps, routes each step to the right tool, runs them, and shows a trace of everything it did.

## Why I built it

Everyone talks about AI agents, so I built the smallest honest version myself to understand the moving parts: planning, tool routing, execution, and logging. The planner is a rule-based mock LLM, so it runs offline with no API key and no cost. A real LLM API can replace the mock later without changing the tools or the agent loop.

## How it works

1. **Plan** — `MockLLM.plan()` reads the task and returns steps like `{"tool": "calculator", "args": ["15 * 8"]}`
2. **Route** — each step goes to its tool from the tool registry
3. **Execute** — tools run one by one; a failed step is logged and the rest continue
4. **Trace** — every step, its arguments and result are returned, so nothing is a black box

## Tools included

- `calculator` — safe maths using Python's `ast` module, never `eval()`
- `unit_convert` — km/miles, kg/lb, Celsius/Fahrenheit
- `summarize` — simple extractive summary (first sentences)
- `word_count`

## Run it

```bash
python -m agent.cli "calculate 15 * 8 and convert 10 km to miles"
python -m agent.cli "summarize: First point. Second point. Third point."
python -m unittest discover tests
```

## Example output

```text
Task: calculate 15 * 8 and convert 10 km to miles
  step: calculator('15 * 8') -> 120
  step: unit_convert(10.0, 'km', 'miles') -> 6.214
Answer: calculator = 120; unit_convert = 6.214
```

## What I learned

- An agent is mostly planning + tool calling + logging; the model is only one part
- Tool inputs must be validated — the calculator rejects code instead of running it
- A trace log is what makes an agent debuggable and trustworthy

## Next steps

- Replace MockLLM with a real LLM API (Gemini/OpenAI) using an environment variable for the key
- Add a web-search tool
- Let later steps use earlier step results
