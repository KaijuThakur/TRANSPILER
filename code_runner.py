import subprocess
import tempfile
import os
import platform

def run_code(code: str, lang: str) -> str:
    filename_map = {
        "python": "script.py",
        "cpp": "program.cpp",
        "c": "program.c",
        "java": "Main.java",  # Ensure class is named Main
        "js": "script.js"
    }

    # Determine Python executable cross-platform
    python_exec = "python3" if platform.system() != "Windows" else "python"

    run_commands = {
        "python": [python_exec, "script.py"],
        "cpp": ["bash", "-c", "g++ program.cpp -o program && ./program"],
        "c": ["bash", "-c", "gcc program.c -o program && ./program"],
        "java": ["bash", "-c", "javac Main.java && java Main"],
        "js": ["node", "script.js"]
    }

    if lang not in filename_map or lang not in run_commands:
        return "❌ Unsupported language for execution."

    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, filename_map[lang])

            # Write the code to file
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(code)

            # Execute the code
            result = subprocess.run(
                run_commands[lang],
                cwd=tmpdir,
                capture_output=True,
                text=True,
                timeout=10  # Increased timeout for slower compilers
            )

            output = result.stdout.strip()
            error = result.stderr.strip()
            return output + ("\n" + error if error else "")

    except subprocess.TimeoutExpired:
        return "⏱️ Execution timed out."

    except Exception as e:
        return f"🚨 Execution Error: {str(e)}"
