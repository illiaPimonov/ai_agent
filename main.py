import os, sys
from dotenv import load_dotenv
from google import genai
from google.genai import types

from functions.get_files_info import schema_get_files_info
from functions.write_file import schema_write_file
from functions.run_python_file import schema_run_python_file
from functions.get_file_content import schema_get_file_content
from functions.call_function import call_function  

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_run_python_file,
        schema_get_file_content,
        schema_write_file,
    ]
)

SYSTEM_PROMPT = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
"""

def main():
    if len(sys.argv) < 2:
        sys.exit(1)
    prompt = sys.argv[1]
    verbose = "--verbose" in sys.argv[2:]

    messages: list[types.Content] = [
        types.Content(role="user", parts=[types.Part(text=prompt)])
    ]

    for step in range(1, 21):
        if verbose:
            print(f"\n=== ITERATION {step} ===")

        try:
            response = client.models.generate_content(
                model="gemini-2.0-flash-001",
                contents=messages, 
                config=types.GenerateContentConfig(
                    tools=[available_functions],
                    system_instruction=SYSTEM_PROMPT,
                ),
            )
        except Exception as e:
            print(f"Ошибка при вызове модели: {e}")
            break

        if getattr(response, "candidates", None):
            for cand in response.candidates:
                if cand and cand.content:
                    messages.append(cand.content)

        if getattr(response, "function_calls", None):
            for fc in response.function_calls:
                tool_msg = call_function(fc, verbose=verbose)

                try:
                    fr = tool_msg.parts[0].function_response.response
                except Exception:
                    raise RuntimeError("No function_response.response")

                if verbose:
                    print(f"-> {fr}")
     
                messages.append(
                    types.Content(
                        role="user",
                        parts=[types.Part.from_function_response(
                            name=fc.name,
                            response=fr if isinstance(fr, dict) else {"result": fr},
                        )],
                    )
                )
            continue
        if getattr(response, "text", None):
            print("Final response:")
            print(response.text)
            break

        print("Модель не вернула ни текст, ни function_calls. Останавливаюсь.")
        break

    if verbose and getattr(response, "usage_metadata", None):
        print(f"\nUser prompt: {prompt}")
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

if __name__ == "__main__":
    main()
