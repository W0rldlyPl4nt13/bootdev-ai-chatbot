import os
from google.genai import types


def write_file(working_directory, file_path, content):
    try:
        abs_working_directory = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(abs_working_directory, file_path))
        common_path = os.path.commonpath([abs_working_directory, target_dir])

        if not (common_path == abs_working_directory):
            return(f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory')
        if os.path.isdir(target_dir):
            return(f'Error: Cannot write to "{file_path}" as it is a directory')
        directory_to_create = os.path.dirname(target_dir)
        os.makedirs(directory_to_create, exist_ok=True)

        with open(target_dir, "w") as f:
            f.write(content)

        return(f'Successfully wrote to "{file_path}" ({len(content)} characters written)')

    except Exception as e:
        print(f'Error: {e}')


schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Writes accepted content to specified file",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file to write, relative to the working directory",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The content to be written",
            )
        },
        required=["file_path", "content"],
    ),
)


