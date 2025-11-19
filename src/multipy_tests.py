from EC import EllipticCurve,Point
from Belt import belt_hash,belt_block_encrypt
from Jac_point import JacobianPoint
def compare_points(point1, point2):
        """Сравнение двух точек (поддерживает как аффинные, так и якобиановы координаты)"""
        if point1 is None or point2 is None:
            return False
        if point1.is_infinity() and point2.is_infinity():
            return True
        if point1.is_infinity() or point2.is_infinity():
            return False
        if hasattr(point1, 'to_affine'):
            point1_affine = point1.to_affine()
        else:
            point1_affine = point1
            
        if hasattr(point2, 'to_affine'):
            point2_affine = point2.to_affine()
        else:
            point2_affine = point2
            
        return (point1_affine.x == point2_affine.x and 
                point1_affine.y == point2_affine.y)
def test_all_multiplication_methods():
    """
    Тестирование всех методов умножения точки на скаляр
    """
    ec = EllipticCurve(None, None, None, None)
    
    print("=" * 70)
    print("ТЕСТИРОВАНИЕ МЕТОДОВ УМНОЖЕНИЯ ТОЧКИ НА СКАЛЯР")
    print("=" * 70)
    print(f"Параметры кривой:")
    print(f"p = {hex(ec.p)}")
    print(f"a = {hex(ec.a)}")
    print(f"b = {hex(ec.b)}")
    print(f"q = {hex(ec.q)}")
    print(f"G = {ec.G}")
    print("ТЕСТ 1: Умножение G на 5")
    print("-" * 40)
    k1 = 5
    chain_test = [1, 2, 4, 5]
    methods = [
        ("Бинарный слева-направо", ec.multiply_binary_left_to_right),
        ("Бинарный справа-налево", ec.multiply_binary_right_to_left),
        ("NAF метод", ec.multiply_NAF),
        ("Оконный метод (w=4)", lambda k, P: ec.multiply_window_method(k, P, 4)),
        ("Скользящее окно (w=4)", lambda k, P: ec.multiply_sliding_window_perfect(k, P, 4)),
        ("Якобиановы координаты", lambda k, P: ec.scalar_multiply_jacobian(k, P)),
        ("Аддитивная цепочка", lambda k, P: ec.additive_chain_multiple(k,P))
    ]
    
    results = []
    for name, method in methods:
        try:
            result = method(k1, ec.G)
            results.append((name, result))
            if name == "Якобиановы координаты":
                print(f"{name:25} : {result}")
                affine_point = result.to_affine() if hasattr(result, 'to_affine') else result
                print(f"{'':25}   Аффинные координаты: ({hex(affine_point.x)}, {hex(affine_point.y)})")
                if hasattr(result, 'X') and hasattr(result, 'Y') and hasattr(result, 'Z'):
                    print(f"{'':25}   Якобиановы координаты: X={hex(result.X)}, Y={hex(result.Y)}, Z={hex(result.Z)}")
            else:
                print(f"{name:25} : {result}")
                
        except Exception as e:
            print(f"{name:25} : ОШИБКА - {e}")
    
    print("\nТЕСТ 2: Умножение G на q (должна быть бесконечно удаленная точка)")
    print("-" * 70)
    k2 = ec.q
    results_q = []
    for name, method in methods:
        try:
            result = method(k2, ec.G)
            is_infinity = result.is_infinity()
            results_q.append((name, result, is_infinity))
            status = "Yes" if is_infinity else "No"
            
            if name == "Якобиановы координаты":
                print(f"{name:25} : {result} {status}")
                if hasattr(result, 'X') and hasattr(result, 'Y') and hasattr(result, 'Z'):
                    print(f"{'':25}   Якобиановы координаты: X={hex(result.X)}, Y={hex(result.Y)}, Z={hex(result.Z)}")
                    if result.Z == 0:
                        print(f"{'':25}   Z=0 - корректная бесконечно удаленная точка Yes")
                    else:
                        print(f"{'':25}   Z≠0 - некорректная бесконечно удаленная точка No")
            else:
                print(f"{name:25} : {result} {status}")
                
        except Exception as e:
            print(f"{name:25} : ОШИБКА - {e}")
    
    correct_results = sum(1 for _, _, is_inf in results_q if is_inf)
    total_results = len(results_q)
    
    print(f"\nРезультаты: {correct_results}/{total_results} методов дают правильный результат")
    
    if correct_results == total_results:
        print("ВСЕ МЕТОДЫ КОРРЕКТНО РАБОТАЮТ!")
    else:
        print("НЕКОТОРЫЕ МЕТОДЫ НЕ ПРОШЛИ ТЕСТ!")
    
    
    print("ТЕСТ 3: Проверка на нескольких скалярах с детальным сравнением координат")
    print("-" * 60)
    
    test_scalars = [1, 2, 3, 10, 100, ec.q - 1]
    reference_method = ec.multiply_binary_left_to_right
    
    for k in test_scalars:
        print(f"\nСкаляр k = {k} ({hex(k)})")
        try:
            reference_result = reference_method(k, ec.G)
            print(f"Эталон: {reference_result}")
            
            for name, method in methods:
                if name == "Бинарный слева-направо":
                    continue
                
                try:
                    result = method(k, ec.G)
                    matches = compare_points(result, reference_result)
                    status = "Yes" if matches else "No"
                    print(f"  {name:22} : {status}")
                    if name == "Якобиановы координаты" and hasattr(result, 'to_affine'):
                        affine_result = result.to_affine()
                        print(f"Аффинные координаты: ({hex(affine_result.x)}, {hex(affine_result.y)})")
                        if hasattr(result, 'X') and hasattr(result, 'Y') and hasattr(result, 'Z'):
                            print(f"Якобиановы координаты: X={hex(result.X)}, Y={hex(result.Y)}, Z={hex(result.Z)}")
                        x_match = affine_result.x == reference_result.x
                        y_match = affine_result.y == reference_result.y
                        print(f"Соответствие X: {'Yes' if x_match else 'No'}")
                        print(f"Соответствие Y: {'Yes' if y_match else 'No'}")
                        if x_match and y_match and status == "No":
                            print(f"Координаты совпадают, но сравнение показало ошибку!")
                            print(f"Это может быть из-за разных типов объектов или метода сравнения")
                except Exception as e:
                    print(f"  {name:22} : ОШИБКА - {e}")
        except Exception as e:
            print(f"Ошибка в эталонном методе: {e}")
    print("\n" + "=" * 70)
    print("ДОПОЛНИТЕЛЬНЫЙ ТЕСТ: ПРОВЕРКА ПРЕОБРАЗОВАНИЯ КООРДИНАТ")
    print("=" * 70)
    test_points = [ec.G, reference_method(2, ec.G), reference_method(3, ec.G)]
    for i, point in enumerate(test_points, 1):
        print(f"\nТочка {i}: {point}")
        jac_point = JacobianPoint.from_affine(point, ec)
        print(f"  Якобиановы координаты: X={hex(jac_point.X)}, Y={hex(jac_point.Y)}, Z={hex(jac_point.Z)}")
        recovered_point = jac_point.to_affine()
        print(f"  Восстановленные аффинные: ({hex(recovered_point.x)}, {hex(recovered_point.y)})")
        matches = (recovered_point.x == point.x and recovered_point.y == point.y)
        print(f"  Преобразование корректно: {'Yes' if matches else 'No'}")
        comparison_result = compare_points(jac_point, point)
        print(f"  Сравнение через функцию: {'Yes' if comparison_result else 'No'}")

def add_jacobian_eq_method():
    """Добавляем метод сравнения для JacobianPoint если его нет"""
    if not hasattr(JacobianPoint, '__eq__'):
        def jacobian_eq(self, other):
            if not isinstance(other, JacobianPoint):
                if hasattr(other, 'is_infinity') and other.is_infinity():
                    return self.is_infinity()
                if hasattr(other, 'x') and hasattr(other, 'y'):
                    affine_self = self.to_affine()
                    return (affine_self.x == other.x and affine_self.y == other.y)
                return False
            
            if self.is_infinity() and other.is_infinity():
                return True
            if self.is_infinity() or other.is_infinity():
                return False
            affine_self = self.to_affine()
            affine_other = other.to_affine()
            return (affine_self.x == affine_other.x and affine_self.y == affine_other.y)
        JacobianPoint.__eq__ = jacobian_eq

if __name__=='__main__':
    test_all_multiplication_methods()