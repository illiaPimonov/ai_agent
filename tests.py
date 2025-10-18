import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from functions.run_python_file import run_python_file


def run_case(title, working_directory, file_path, args=None):
    print(title)
    try:
        result = run_python_file(working_directory, file_path, args or [])
    except Exception as e:
        result = f"Error: {e}"
    print(result)
    print()  


def main():
    run_case('run_python_file("calculator", "main.py"):', "calculator", "main.py")

    run_case('run_python_file("calculator", "main.py", ["3 + 5"]):',
             "calculator", "main.py", ["3 + 5"])

    run_case('run_python_file("calculator", "tests.py"):',
             "calculator", "tests.py")

    run_case('run_python_file("calculator", "../main.py"):',
             "calculator", "../main.py")

    run_case('run_python_file("calculator", "nonexistent.py"):',
             "calculator", "nonexistent.py")


if __name__ == "__main__":
    main()
