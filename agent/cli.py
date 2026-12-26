"""Usage: python -m agent.cli "calculate 15 * 8 and convert 10 km to miles\""""
import sys

from .core import Agent


def main():
    task = " ".join(sys.argv[1:]) or "calculate 15 * 8 and convert 10 km to miles"
    result = Agent().run(task)
    print("Task:", result["task"])
    for step in result["steps"]:
        print(f"  step: {step['tool']}{tuple(step['args'])} -> {step['result']}")
    print("Answer:", result["answer"])


if __name__ == "__main__":
    main()
