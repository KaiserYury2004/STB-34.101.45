from EC_Point import Point
class JacobianPoint:
    """Точка в якобиановых координатах (X:Y:Z)"""
    
    def __init__(self, X, Y, Z, curve):
        self.X = X
        self.Y = Y
        self.Z = Z
        self.curve = curve
    
    def is_infinity(self):
        """Проверка на бесконечно удаленную точку"""
        return self.Z == 0
    
    @classmethod
    def from_affine(cls, point, curve):
        """Создание из аффинной точки"""
        if point.is_infinity():
            return cls(1, 1, 0, curve)
        return cls(point.x, point.y, 1, curve)
    
    def to_affine(self):
        """Конвертация в аффинную точку"""
        if self.is_infinity():
            return Point.infinity()
        
        p = self.curve.p
        if self.Z == 1:
            return Point(self.X, self.Y)
        
        Z_inv = pow(self.Z, -1, p)
        Z2_inv = (Z_inv * Z_inv) % p
        Z3_inv = (Z2_inv * Z_inv) % p
        
        x = (self.X * Z2_inv) % p
        y = (self.Y * Z3_inv) % p
        return Point(x, y)
    def __str__(self):
        """Строковое представление якобиановой точки"""
        if self.is_infinity():
            return "Бесконечно удаленная точка (Jacobian)"
        
        affine_point = self.to_affine()
        return f"Точка(0x{affine_point.x:x}, 0x{affine_point.y:x}) [Jacobian]"
    
    def __eq__(self, other):
        if not isinstance(other, JacobianPoint):
            return False
        if self.is_infinity() and other.is_infinity():
            return True
        if self.is_infinity() or other.is_infinity():
            return False
        return self.to_affine() == other.to_affine()