import os
from config import MAX_FILE_CONTENT_LENGTH
from google.genai import types

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads and returns the content of a file (truncated to a safe length), constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Relative path to the file to read (e.g., 'main.py', 'pkg/calculator.py').",
            ),
        },
    ),
)

def get_file_content(working_directory, file_path):
    try:
        working_directory = os.path.abspath(working_directory)
        full_path = os.path.abspath(os.path.join(working_directory, file_path))

        if not (full_path == working_directory or full_path.startswith(working_directory + os.sep)):
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(full_path):
            return f'Error: File not found or is not a regular file: "{file_path}"'
        with open(full_path) as f:
            content = f.read()
        if len(content) > MAX_FILE_CONTENT_LENGTH:
            content = content[:MAX_FILE_CONTENT_LENGTH] + f'\n[...File "{file_path}" truncated at {MAX_FILE_CONTENT_LENGTH} characters]'
        return content
    except FileNotFoundError:
        return f'Error: File "{file_path}" not found'
    except PermissionError:
        return f'Error: Permission denied while reading "{file_path}"'
    except Exception as e:
        return f"Error: {e}"