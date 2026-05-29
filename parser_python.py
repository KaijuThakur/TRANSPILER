from ir_node import IRNode
import re

def parse_python_to_ir(code):
    ir_nodes = []
    lines = code.splitlines()
    i = 0

    while i < len(lines):
        line = lines[i].rstrip()
        stripped = line.strip()

        # Assignment
        if "=" in stripped and not stripped.startswith(("print", "for", "while", "if", "elif", "else", "match", "case")):
            var, expr = stripped.split("=", 1)
            ir_nodes.append(IRNode("assign", value=var.strip(), args=[expr.strip()]))

        # Print (including f-strings)
        elif stripped.startswith("print(") and stripped.endswith(")"):
            content = stripped[6:-1].strip()
            if content.startswith("f\"") or content.startswith("f'"):
                ir_nodes.append(IRNode("print", value=content[2:-1]))  # remove f and quotes
            else:
                ir_nodes.append(IRNode("print", args=[content]))

        # For loop (e.g., for i in range(0, 5):)
        elif stripped.startswith("for ") and " in range(" in stripped:
            match = re.match(r'for\s+(\w+)\s+in\s+range\(([^,]+),\s*([^)]+)\):', stripped)
            if match:
                var, start, end = match.groups()
                loop_body = []
                i += 1
                while i < len(lines) and lines[i].startswith(" "):
                    inner_line = lines[i].strip()
                    if inner_line.startswith("print("):
                        arg = inner_line[6:-1].strip()
                        loop_body.append(IRNode("print", args=[arg]))
                    i += 1
                ir_nodes.append(IRNode("loop", value="for", args=[var, start, end, "1"], body=loop_body))
                continue

        # While loop (e.g., while x < 5:)
        elif stripped.startswith("while ") and stripped.endswith(":"):
            condition = stripped[6:-1].strip()
            loop_body = []
            i += 1
            while i < len(lines) and lines[i].startswith(" "):
                inner_line = lines[i].strip()
                if inner_line.startswith("print("):
                    arg = inner_line[6:-1].strip()
                    loop_body.append(IRNode("print", args=[arg]))
                i += 1
            ir_nodes.append(IRNode("loop", value="while", args=[condition], body=loop_body))
            continue

        # Match-case block (Python 3.10+ switch)
        elif stripped.startswith("match "):
            switch_var = stripped[6:].strip().rstrip(":")
            cases = {}
            i += 1
            current_case = None
            current_body = []
            while i < len(lines) and lines[i].startswith(" "):
                l = lines[i].strip()
                if l.startswith("case "):
                    if current_case is not None:
                        cases[current_case] = current_body
                    current_case = l.split(" ")[1].strip(":\n")
                    current_body = []
                elif l.startswith("print("):
                    arg = l[6:-1].strip()
                    current_body.append(IRNode("print", args=[arg]))
                i += 1
            if current_case is not None:
                cases[current_case] = current_body
            ir_nodes.append(IRNode("switch", value=switch_var, cases=cases))
            continue

        i += 1

    return ir_nodes
