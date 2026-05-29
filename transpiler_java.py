def transpile_to_java(ir_nodes):
    lines = [
        "public class Code {",
        "    public static void main(String[] args) {"
    ]
    declared = set()

    def handle_node(node, indent="        "):
        if node.node_type == "assign":
            if node.value not in declared:
                declared.add(node.value)
                return f"{indent}int {node.value} = {node.args[0]};"
            else:
                return f"{indent}{node.value} = {node.args[0]};"

        elif node.node_type == "print":
            if node.value:
                parts = []
                i = 0
                while i < len(node.value):
                    if node.value[i] == '{':
                        j = i + 1
                        while j < len(node.value) and node.value[j] != '}':
                            j += 1
                        var_name = node.value[i+1:j].strip()
                        parts.append(f'" + {var_name} + "')
                        i = j + 1
                    else:
                        j = i
                        while j < len(node.value) and node.value[j] != '{':
                            j += 1
                        text = node.value[i:j]
                        parts.append(text)
                        i = j
                return f'{indent}System.out.println("{"" .join(parts)}");'
            elif node.args:
                return f'{indent}System.out.println({node.args[0]});'

        elif node.node_type == "if":
            cond = node.value
            result = [f"{indent}if ({cond}) {{"]
            for stmt in node.body:
                result.append(handle_node(stmt, indent + "    "))
            result.append(f"{indent}}}")
            if node.else_body:
                result.append(f"{indent}else {{")
                for stmt in node.else_body:
                    result.append(handle_node(stmt, indent + "    "))
                result.append(f"{indent}}}")
            return "\n".join(result)

        elif node.node_type == "loop":
            if node.value == "for":
                var, start, end, step = node.args
                loop_header = f"{indent}for (int {var} = {start}; {var} < {end}; {var} += {step}) {{"
            else:  # while
                cond = node.args[0]
                loop_header = f"{indent}while ({cond}) {{"
            result = [loop_header]
            for stmt in node.body:
                result.append(handle_node(stmt, indent + "    "))
            result.append(f"{indent}}}")
            return "\n".join(result)

        elif node.node_type == "switch":
            result = [f"{indent}switch ({node.value}) {{"]
            for case_label, case_body in node.cases.items():
                if case_label == "default":
                    result.append(f"{indent}    default:")
                else:
                    result.append(f"{indent}    case {case_label}:")
                for stmt in case_body:
                    result.append(handle_node(stmt, indent + "        "))
                result.append(f"{indent}        break;")
            result.append(f"{indent}}}")
            return "\n".join(result)

        return f"{indent}// Unsupported node: {node.node_type}"

    for node in ir_nodes:
        lines.append(handle_node(node))

    lines.append("    }")
    lines.append("}")
    return "\n".join(lines)
