import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a Python file within the working directory sandbox, passing optional CLI args, and returns STDOUT/STDERR.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Relative path to the Python file to execute (e.g., 'main.py' or 'pkg/calculator.py').",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Optional list of string arguments to pass to the Python file.",
                items=types.Schema(type=types.Type.STRING),
            ),
        },
    ),
)

def run_python_file(working_directory, file_path, args=None):
    try:
        if args is None:
            args = []

        working_directory = os.path.abspath(working_directory)
        full_path = os.path.abspath(os.path.join(working_directory, file_path))

        if not (full_path == working_directory or full_path.startswith(working_directory + os.sep)):
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if not os.path.exists(full_path):
            return f'Error: File "{file_path}" not found.'

        if not full_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file.'

        try:
            completed = subprocess.run(
                ["python3", full_path, *list(args)],
                capture_output=True,
                text=True,
                cwd=working_directory,
                timeout=30,
            )
        except subprocess.TimeoutExpired:
            return f'Error: Execution of "{file_path}" timed out after 30 seconds'

        stdout = (completed.stdout or "").strip()
        stderr = (completed.stderr or "").strip()

        parts = []
        if stdout:
            parts.append(f"STDOUT:\n{stdout}")
        if stderr:
            parts.append(f"STDERR:\n{stderr}")
        if completed.returncode != 0:
            parts.append(f"Process exited with code {completed.returncode}")

        if not parts: 
            return "No output produced."

        return "\n".join(parts)

    except Exception as e:
        return f"Error: {e}"
