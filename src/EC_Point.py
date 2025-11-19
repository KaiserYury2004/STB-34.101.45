class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y
    
    def __eq__(self, other):
        if not isinstance(other, Point):
            return False
        return self.x == other.x and self.y == other.y
    
    def __str__(self):
        if self.is_infinity():
            return "Бесконечно удаленная точка"
        return f"Точка({hex(self.x)}, {hex(self.y)})"
    
    def __repr__(self):
        return str(self)
    
    def is_infinity(self):
        return self.x is None or self.y is None
    
    @classmethod
    def infinity(cls):
        return cls(None, None)