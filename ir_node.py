class IRNode:
    def __init__(self, node_type, value=None, args=None, body=None, else_body=None, cases=None):
        """
        :param node_type: Type of node (e.g., 'assign', 'print', 'if', 'while', 'switch')
        :param value: Main value or condition (e.g., variable name, if-condition)
        :param args: List of arguments (e.g., assignment values or print contents)
        :param body: For blocks like if/while: list of IRNode objects
        :param else_body: For 'else' blocks: list of IRNode objects
        :param cases: For 'switch' blocks: dict of case labels to list of IRNode objects
        """
        self.node_type = node_type
        self.value = value
        self.args = args or []
        self.body = body or []
        self.else_body = else_body or []
        self.cases = cases or {}
