import os
import subprocess
from google.genai import types



def run_python_file(working_directory, file_path, args=None):
    try:
        abs_working_directory = os.path.abspath(working_directory)
        target = os.path.normpath(os.path.join(abs_working_directory, file_path))
        common_path = os.path.commonpath([abs_working_directory, target])
        if not (common_path == abs_working_directory):
            return (f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory')
        if not os.path.isfile(target):
            return (f'Error: "{file_path}" does not exist or is not a regular file')
        if not target.endswith(".py"):
            return (f'Error: "{file_path}" is not a Python file')

        command = ["python3", target]
        if args is not None:
            for arg in args:
                command.extend(arg)

        subprocess_result = subprocess.run(command, capture_output=True, cwd=os.path.dirname(target), text=True, timeout=30)
        
#        return_code = subprocess_result.returncode 
#        return_stdout = subprocess_result.stdout
#        return_stderr = subprocess_result.stderr

        if subprocess_result.returncode != 0:
            return (f'Process exited with code {subprocess_result.return_code}')
        if not (subprocess_result.stdout or subprocess_result.stderr):
            return (f'No output produced')
        return (f'STDOUT: {subprocess_result.stdout}\nSTDERR: {subprocess_result.stderr}')

    except Exception as e:
        print(f'Error: {e}')



schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Takes a file path for a python file and arguments for it and runs the python",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the python file to be run, relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING,
                ),
                description="The arguments to be passed into the python function",
            )
        },
        required=["file_path", "args"],
    ),
)
