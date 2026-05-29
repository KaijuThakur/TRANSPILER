import re

def transpile_to_js(ir_nodes):
    lines = []
    declared = set()

    def handle_node(node, indent=""):
        if node.node_type == "assign":
            if node.value not in declared:
                declared.add(node.value)
                return f"{indent}let {node.value} = {node.args[0]};"
            else:
                return f"{indent}{node.value} = {node.args[0]};"

        elif node.node_type == "print":
            if node.value:
                # Convert f-string style to template literals
                content = node.value
                content = re.sub(r'\{([^}]+)\}', r'${\1}', content)
                return f'{indent}console.log(`{content}`);'
            elif node.args:
                return f'{indent}console.log({node.args[0]});'

        elif node.node_type == "if":
            result = [f"{indent}if ({node.value}) {{"]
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
                result = [f"{indent}for (let {var} = {start}; {var} < {end}; {var} += {step}) {{"]
            else:  # while loop
                condition = node.args[0]
                result = [f"{indent}while ({condition}) {{"]
            for stmt in node.body:
                result.append(handle_node(stmt, indent + "    "))
            result.append(f"{indent}}}")
            return "\n".join(result)

        elif node.node_type == "switch":
            result = [f"{indent}switch ({node.value}) {{"]
            for label, body in node.cases.items():
                if label == "default":
                    result.append(f"{indent}  default:")
                else:
                    result.append(f"{indent}  case {label}:")
                for stmt in body:
                    result.append(handle_node(stmt, indent + "    "))
                result.append(f"{indent}    break;")
            result.append(f"{indent}}}")
            return "\n".join(result)

        return f"{indent}// Unsupported node: {node.node_type}"

    for node in ir_nodes:
        lines.append(handle_node(node))

    return "\n".join(lines)
