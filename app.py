from flask import Flask, render_template, request
import tempfile
import subprocess
import os

from parser_python import parse_python_to_ir
from parser_cpp import parse_cpp_to_ir
from parser_java import parse_java_to_ir
from parser_c import parse_c_to_ir
from parser_js import parse_js_to_ir

from transpiler_cpp import transpile_to_cpp
from transpiler_java import transpile_to_java
from transpiler_c import transpile_to_c
from transpiler_js import transpile_to_js
from transpiler_python import transpile_to_python

app = Flask(__name__)

parsers = {
    "python": parse_python_to_ir,
    "cpp": parse_cpp_to_ir,
    "java": parse_java_to_ir,
    "c": parse_c_to_ir,
    "js": parse_js_to_ir
}

transpilers = {
    "cpp": transpile_to_cpp,
    "java": transpile_to_java,
    "c": transpile_to_c,
    "js": transpile_to_js,
    "python": transpile_to_python
}

filenames = {
    "python": "code.py",
    "cpp": "code.cpp",
    "c": "code.c",
    "java": "Code.java",
    "js": "code.js"
}

def run_code(code: str, lang: str) -> str:
    filename_map = filenames

    if lang not in filename_map:
        return "Unsupported language for execution."

    try:
        ir = parsers[lang](code)
        transpiled = transpilers[lang](ir)

        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, filename_map[lang])
            with open(filepath, "w") as f:
                f.write(transpiled)

            if lang == "python":
                cmd = ["python", filepath]
            elif lang == "js":
                cmd = ["node", filepath]
            elif lang == "cpp":
                exe = os.path.join(tmpdir, "a.exe")
                subprocess.run(["g++", filepath, "-o", exe], check=True, capture_output=True, text=True)
                cmd = [exe]
            elif lang == "c":
                exe = os.path.join(tmpdir, "a.exe")
                subprocess.run(["gcc", filepath, "-o", exe], check=True, capture_output=True, text=True)
                cmd = [exe]
            elif lang == "java":
                subprocess.run(["javac", filepath], cwd=tmpdir, check=True, capture_output=True, text=True)
                cmd = ["java", "-cp", tmpdir, "Code"]

            result = subprocess.run(cmd, capture_output=True, text=True, cwd=tmpdir, timeout=10)
            return result.stdout + result.stderr

    except subprocess.CalledProcessError as e:
        return f"Compile Error:\n{e.stderr or str(e)}"
    except subprocess.TimeoutExpired:
        return "Execution timed out."
    except Exception as e:
        return f"Execution Error: {str(e)}"

@app.route("/", methods=["GET", "POST"])
def index():
    input_code = ""
    output_code = ""
    execution_output = ""
    source_lang = "python"
    target_lang = "cpp"

    if request.method == "POST":
        input_code = request.form.get("code", "")
        source_lang = request.form.get("source_language", "python")
        target_lang = request.form.get("target_language", "cpp")
        action = request.form.get("action")

        try:
            ir = parsers[source_lang](input_code)
            output_code = transpilers[target_lang](ir)
        except Exception as e:
            output_code = f"Error: {str(e)}"

        if action == "run":
            # ✅ Run converted code in the target language
            execution_output = run_code(output_code, target_lang)

    return render_template("index.html",
                        input_code=input_code,
                        output_code=output_code,
                        execution_output=execution_output,
                        source_lang=source_lang,
                        target_lang=target_lang)

if __name__ == "__main__":
    print("Starting Polyglot Code Converter server at http://127.0.0.1:5000")
    app.run(debug=True)
