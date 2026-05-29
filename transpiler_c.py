def transpile_to_c(ir_nodes):
    lines = ["#include <stdio.h>", "", "int main() {"]
    declared = set()

    def handle_node(node, indent="    "):
        if node.node_type == "assign":
            if node.value not in declared:
                declared.add(node.value)
                return f"{indent}int {node.value} = {node.args[0]};"
            else:
                return f"{indent}{node.value} = {node.args[0]};"

        elif node.node_type == "print":
            if node.value:
                return f'{indent}printf("{node.value}\\n");'
            arg = node.args[0]
            if arg.startswith('"') and arg.endswith('"'):
                return f'{indent}printf({arg});'
            else:
                return f'{indent}printf("%d\\n", {arg});'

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

    lines.append("    return 0;")
    lines.append("}")
    return "\n".join(lines)
