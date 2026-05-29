def transpile_to_python(ir_nodes):
    lines = []

    def handle_node(node, indent=""):
        if node.node_type == "assign":
            return f"{indent}{node.value} = {node.args[0]}"

        elif node.node_type == "print":
            if node.value:
                # Convert f-string format directly
                return f'{indent}print(f"{node.value}")'
            elif node.args:
                return f'{indent}print({node.args[0]})'

        elif node.node_type == "if":
            result = [f"{indent}if {node.value}:"]
            for stmt in node.body:
                result.append(handle_node(stmt, indent + "    "))
            if node.else_body:
                result.append(f"{indent}else:")
                for stmt in node.else_body:
                    result.append(handle_node(stmt, indent + "    "))
            return "\n".join(result)

        elif node.node_type == "loop":
            if node.value == "for":
                var, start, end, step = node.args
                result = [f"{indent}for {var} in range({start}, {end}, {step}):"]
            else:  # while loop
                condition = node.args[0]
                result = [f"{indent}while {condition}:"]
            for stmt in node.body:
                result.append(handle_node(stmt, indent + "    "))
            return "\n".join(result)

        elif node.node_type == "switch":
            switch_var = node.value
            result = []
            for i, (label, case_body) in enumerate(node.cases.items()):
                if label == "default":
                    result.append(f"{indent}else:")
                else:
                    prefix = "if" if i == 0 else "elif"
                    result.append(f"{indent}{prefix} {switch_var} == {label}:")
                for stmt in case_body:
                    result.append(handle_node(stmt, indent + "    "))
            return "\n".join(result)

        return f"{indent}# Unsupported node: {node.node_type}"

    for node in ir_nodes:
        lines.append(handle_node(node))

    return "\n".join(lines)
