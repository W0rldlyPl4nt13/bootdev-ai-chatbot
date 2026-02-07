import os
from dotenv import load_dotenv
from google import genai
import argparse
from google.genai import types
from prompts import system_prompt
from call_function import call_function
from call_function import available_functions
import sys

def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key is None:
        raise RuntimeError("no api key found")

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    # Add the verbose flag
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    # Now we can access `args.user_prompt`

    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    client = genai.Client(api_key=api_key)

    success = False
    for _ in range(20):
        if model_call(client, messages, args):
            success = True
            break
    if not success:
        print("exceeded 20 iteration call capacity")
        sys.exit(1)




#Define the call to the model and responses
def model_call(client, messages, args):
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions], system_instruction=system_prompt, temperature=0
        )
    )
    if response.candidates:
        for message in response.candidates:
            messages.append(message.content)
    if response.usage_metadata is None:
        raise RuntimeError("no usage metadata")
    usage_metadata = response.usage_metadata
    if args.verbose:
        print(f"User prompt: {args.user_prompt}")
        print()
        print(f"Prompt tokens: {usage_metadata.prompt_token_count}")
        print()
        print(f"Response tokens: {usage_metadata.candidates_token_count}")
        print()
        print("Response:")
    # If there were any funciton calls, print them
    function_results = []
    if response.function_calls:
        for function_call in response.function_calls:
            print(f"Calling function: {function_call.name}({function_call.args})")
            print()
            function_response = call_function(function_call)
            if not function_response.parts:
                raise Exception("call function has empty parts list")
            if not function_response.parts[0].function_response:
                raise Exception("function_response from .parts is None")
            if not function_response.parts[0].function_response.response:
                raise Exception("response from function response is None")
            if args.verbose:
                print()
                print(f"-> {function_response.parts[0].function_response.response}")
            function_results.append(function_response.parts[0])
        messages.append(types.Content(role="user", parts=function_results))
    else:
        print()
        print("---")
        print(response.text)
        return True
    return False

if __name__ == "__main__":
    main()
