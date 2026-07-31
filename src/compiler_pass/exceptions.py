class CompilerPassException(Exception):
    def __init__(self, pass_name: str, message: str):
        self.pass_name = pass_name
        super().__init__(f"[{pass_name}] {message}")


class CompilerPassWarning(Warning):
    def __init__(self, pass_name: str, message: str):
        self.pass_name = pass_name
        super().__init__(f"[{pass_name}] {message}")
