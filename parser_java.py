from ir_node import IRNode
import re

def parse_java_to_ir(code):
    ir = []
    lines = code.splitlines()
    i = 0

    while i < len(lines):
        line = lines[i].strip()

        # Match variable assignment
        match = re.match(r'(int|float|double)\s+(\w+)\s*=\s*(.+);', line)
        if match:
            var_name = match.group(2)
            expr = match.group(3)
            ir.append(IRNode("assign", value=var_name, args=[expr.strip()]))

        # Match print statement
        elif line.startswith("System.out.println"):
            match = re.search(r'System\.out\.println\((.*)\);', line)
            if match:
                expr = match.group(1).strip()
                if expr.startswith('"') and expr.endswith('"'):
                    ir.append(IRNode("print", value=expr.strip('"')))
                else:
                    ir.append(IRNode("print", args=[expr]))

        # Match for loop
        elif line.startswith("for"):
            match = re.match(r'for\s*\(int\s+(\w+)\s*=\s*(\d+);\s*\1\s*<\s*(\d+);\s*\1\+\+\)', line)
            if match:
                var = match.group(1)
                start = match.group(2)
                end = match.group(3)
                loop_body = []
                i += 1
                while i < len(lines) and not lines[i].strip().startswith("}"):
                    loop_line = lines[i].strip()
                    if "System.out.println" in loop_line:
                        m = re.search(r'System\.out\.println\((.*)\);', loop_line)
                        if m:
                            e = m.group(1).strip()
                            loop_body.append(IRNode("print", args=[e]))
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
                    if "System.out.println" in loop_line:
                        m = re.search(r'System\.out\.println\((.*)\);', loop_line)
                        if m:
                            e = m.group(1).strip()
                            loop_body.append(IRNode("print", args=[e]))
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
                    l = lines[i].strip()
                    if l.startswith("case"):
                        if current_case is not None:
                            cases[current_case] = current_body
                        current_case = l.split()[1].replace(":", "")
                        current_body = []
                    elif l.startswith("default"):
                        if current_case is not None:
                            cases[current_case] = current_body
                        current_case = "default"
                        current_body = []
                    elif "System.out.println" in l:
                        m = re.search(r'System\.out\.println\((.*)\);', l)
                        if m:
                            current_body.append(IRNode("print", args=[m.group(1).strip()]))
                    i += 1
                if current_case is not None:
                    cases[current_case] = current_body
                ir.append(IRNode("switch", value=switch_var, cases=cases))

        i += 1

    return ir
