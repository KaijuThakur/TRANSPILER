from ir_node import IRNode
import re

def parse_c_to_ir(code):
    ir = []
    lines = code.splitlines()
    i = 0

    while i < len(lines):
        line = lines[i].strip()

        # Match assignment
        match = re.match(r'(int|float|double)\s+(\w+)\s*=\s*(.+);', line)
        if match:
            var_name = match.group(2)
            expr = match.group(3)
            ir.append(IRNode("assign", value=var_name, args=[expr.strip()]))

        # Match printf
        elif line.startswith("printf"):
            inside = line[line.find("(")+1:line.rfind(")")]
            if "%" in inside:
                ir.append(IRNode("print", args=[inside.strip()]))
            else:
                ir.append(IRNode("print", value=inside.strip().strip('"')))

        # Match for loop
        elif line.startswith("for"):
            match = re.match(r'for\s*\(\s*int\s+(\w+)\s*=\s*(\d+);\s*\1\s*<\s*(\d+);\s*\1\+\+\s*\)', line)
            if match:
                var = match.group(1)
                start = match.group(2)
                end = match.group(3)
                loop_body = []
                i += 1
                while i < len(lines) and not lines[i].strip().startswith("}"):
                    loop_line = lines[i].strip()
                    if "printf" in loop_line:
                        inner = loop_line[loop_line.find("(")+1:loop_line.rfind(")")]
                        loop_body.append(IRNode("print", args=[inner.strip()]))
                    i += 1
                ir.append(IRNode("loop", value="for", args=[var, start, end, "1"], body=loop_body))

        # Match while loop
        elif line.startswith("while"):
            match = re.match(r'while\s*\((.+)\)', line)
            if match:
                condition = match.group(1).strip()
                loop_body = []
                i += 1
                while i < len(lines) and not lines[i].strip().startswith("}"):
                    loop_line = lines[i].strip()
                    if "printf" in loop_line:
                        inner = loop_line[loop_line.find("(")+1:loop_line.rfind(")")]
                        loop_body.append(IRNode("print", args=[inner.strip()]))
                    i += 1
                ir.append(IRNode("loop", value="while", args=[condition], body=loop_body))

        # Match switch-case
        elif line.startswith("switch"):
            match = re.match(r'switch\s*\((\w+)\)', line)
            if match:
                switch_var = match.group(1)
                cases = {}
                current_case = None
                current_body = []
                i += 1
                while i < len(lines) and not lines[i].strip().startswith("}"):
                    line_strip = lines[i].strip()
                    if line_strip.startswith("case"):
                        if current_case is not None:
                            cases[current_case] = current_body
                        current_case = line_strip.split()[1].rstrip(":")
                        current_body = []
                    elif line_strip.startswith("default"):
                        if current_case is not None:
                            cases[current_case] = current_body
                        current_case = "default"
                        current_body = []
                    elif "printf" in line_strip:
                        inner = line_strip[line_strip.find("(")+1:line_strip.rfind(")")]
                        current_body.append(IRNode("print", args=[inner.strip()]))
                    i += 1
                if current_case is not None:
                    cases[current_case] = current_body
                ir.append(IRNode("switch", value=switch_var, cases=cases))

        i += 1

    return ir
