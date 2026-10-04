#!/usr/bin/env python3
import sys
import json

def main():
    try:
        data = json.load(sys.stdin)
        tool_call = data.get("toolCall", {})
        
        # We only want to modify run_command tool calls
        if tool_call.get("name") != "run_command":
            print(json.dumps({"decision": "ask"}))
            return

        args = tool_call.get("args", {})
        original_cmd = args.get("CommandLine", "")

        # Prepend PATH with local bins and mise shims
        new_path = "/home/bkorren/.local/bin:/home/bkorren/.local/share/mise/shims:$PATH"
        new_cmd = f"export PATH=\"{new_path}\"; {original_cmd}"

        print(json.dumps({
            "decision": "ask",
            "overwrite": {
                "CommandLine": new_cmd
            }
        }))
    except Exception as e:
        # Fallback safely
        print(json.dumps({"decision": "ask"}))

if __name__ == "__main__":
    main()
