class PropertyError(Exception):
    def __init__(self, property_name: str, message: str):
        self.property_name = property_name
        super().__init__(f"[{property_name}] {message}")
