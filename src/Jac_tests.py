from EC_Point import Point
from Jac_point import JacobianPoint
from EC import EllipticCurve
def test_jacobian_point_basic():
    """Тесты для JacobianPoint"""
    print("БАЗОВЫЕ ТЕСТЫ JACOBIANPOINT")
    curve = EllipticCurve(None, None, None, None, 'little')
    G = curve.G

    print("1. Тест конвертации из аффинных в якобиановы координаты")
    G_jac = JacobianPoint.from_affine(G, curve)
    assert G_jac.X == G.x, f"X координата не совпадает: {hex(G_jac.X)} != {hex(G.x)}"
    assert G_jac.Y == G.y, f"Y координата не совпадает: {hex(G_jac.Y)} != {hex(G.y)}"
    assert G_jac.Z == 1, f"Z координата должна быть 1: {G_jac.Z}"
    assert G_jac.curve == curve, "Кривая не сохранилась"
    print("    Конвертация в якобиановы координаты работает")

    print("\n2. Тест обратной конвертации в аффинные координаты")
    G_back = G_jac.to_affine()
    
    assert G_back == G, "Обратная конвертация не сохранила точку"
    assert G_back.x == G.x, "X координата не совпала после конвертации"
    assert G_back.y == G.y, "Y координата не совпала после конвертации"
    print("    Обратная конвертация работает")

    print("\n3. Тест бесконечно удаленной точки")
    inf_jac = JacobianPoint(1, 1, 0, curve)
    
    assert inf_jac.is_infinity(), "is_infinity() должна возвращать True для Z=0"
    assert inf_jac.Z == 0, "Z координата должна быть 0 для бесконечности"
    
    inf_affine = inf_jac.to_affine()
    assert inf_affine.is_infinity(), "Аффинная версия тоже должна быть бесконечностью"
    print("    Бесконечно удаленная точка работает")

    print("\n4. Тест сравнения точек")
    G_jac1 = JacobianPoint.from_affine(G, curve)
    G_jac2 = JacobianPoint.from_affine(G, curve)
    
    # Та же точка в разных объектах
    assert G_jac1 == G_jac2, "Одинаковые точки должны быть равны"
    
    # Разные точки
    G2_affine = curve.multiply_binary_left_to_right(2, G)
    G2_jac = JacobianPoint.from_affine(G2_affine, curve)
    assert G_jac1 != G2_jac, "Разные точки не должны быть равны"
    
    # Сравнение с аффинной точкой
    assert G_jac1.to_affine() == G, "Сравнение с аффинной точкой должно работать"
    print("    Сравнение точек работает")

    print("\n5. Тест строкового представления")
    str_repr = str(G_jac)
    assert "Точка" in str_repr, "Строковое представление должно содержать 'Точка'"
    assert "Jacobian" in str_repr, "Строковое представление должно содержать 'Jacobian'"
    assert hex(G.x)[2:] in str_repr, "Должна отображаться X координата"
    assert hex(G.y)[2:] in str_repr, "Должна отображаться Y координата"
    
    inf_str = str(inf_jac)
    assert "Бесконечно удаленная" in inf_str, "Бесконечность должна обозначаться правильно"
    print("    Строковое представление работает")

def test_jacobian_point_advanced():
    """Продвинутые тесты для JacobianPoint"""
    print("\n" + "=" * 70)
    print("ПРОДВИНУТЫЕ ТЕСТЫ JACOBIANPOINT")
    print("=" * 70)
    
    curve = EllipticCurve(None, None, None, None, 'little')
    G = curve.G
    
    print("1. Тест оптимизации при Z=1")
    point_z1 = JacobianPoint(G.x, G.y, 1, curve)
    affine_from_z1 = point_z1.to_affine()
    
    assert affine_from_z1.x == G.x, "Оптимизация Z=1 сломала X координату"
    assert affine_from_z1.y == G.y, "Оптимизация Z=1 сломала Y координату"
    print("    Оптимизация Z=1 работает")

    print("\n2. Тест согласованности координат для разных точек")
    test_points = [
        G,
        curve.multiply_binary_left_to_right(2, G),
        curve.multiply_binary_left_to_right(3, G),
        curve.multiply_binary_left_to_right(10, G),
    ]
    
    for i, affine_point in enumerate(test_points, 1):
        jac_point = JacobianPoint.from_affine(affine_point, curve)
        back_point = jac_point.to_affine()
        
        assert affine_point == back_point, f"Конвертация сломала точку #{i}"
        assert curve.is_on_curve(back_point), f"Точка #{i} не на кривой после конвертации"
    
    print("    Согласованность координат проверена")

    print("\n3. Тест тождественной конвертации")
    point = curve.G
    
    # Многократная конвертация туда-обратно
    current = point
    for i in range(5):
        jac = JacobianPoint.from_affine(current, curve)
        current = jac.to_affine()
    
    assert point == current, "Многократная конвертация изменила точку"
    print("    Тождественная конвертация работает")

def test_jacobian_point_edge_cases():
    """Тесты граничных случаев"""
    print("\n" + "=" * 70)
    print("ТЕСТЫ ГРАНИЧНЫХ СЛУЧАЕВ")
    print("=" * 70)
    
    curve = EllipticCurve(None, None, None, None, 'little')
    
    print("1. Тест разных представлений одной точки")
    G = curve.G
    
    # Разные Z координаты для одной точки
    jac1 = JacobianPoint(G.x, G.y, 1, curve)
    jac2 = JacobianPoint(G.x * 4 % curve.p, G.y * 8 % curve.p, 2, curve)  # Эквивалентное представление
    
    # Они должны конвертироваться в одну аффинную точку
    aff1 = jac1.to_affine()
    aff2 = jac2.to_affine()
    
    assert aff1 == aff2, "Эквивалентные якобиановы представления дали разные аффинные точки"
    print("    Эквивалентные представления работают")

    print("\n2. Тест нахождения на кривой после конвертации")
    G_jac = JacobianPoint.from_affine(curve.G, curve)
    G_back = G_jac.to_affine()
    
    assert curve.is_on_curve(G_back), "Точка не на кривой после конвертации"
    print("    Точки остаются на кривой после конвертации")

def test_jacobian_performance():
    """Тесты производительности (количество операций)"""
    print("\n" + "=" * 70)
    print("ТЕСТЫ ПРОИЗВОДИТЕЛЬНОСТИ")
    print("=" * 70)
    
    curve = EllipticCurve(None, None, None, None, 'little')
    G = curve.G
    
    print("1. Тест множественных конвертаций")
    import time
    
    start_time = time.time()
    iterations = 100
    
    for i in range(iterations):
        jac = JacobianPoint.from_affine(G, curve)
        back = jac.to_affine()
        assert G == back
    
    end_time = time.time()
    avg_time = (end_time - start_time) / iterations * 1000  # мс
    
    print(f"   Среднее время конвертации: {avg_time:.3f} мс")
    print("    Множественные конвертации работают стабильно")

def run_all_jacobian_tests():
    """Запуск всех тестов для JacobianPoint"""
    print("🚀 ЗАПУСК ВСЕХ ТЕСТОВ JACOBIANPOINT")
    print("=" * 70)
    
    tests = [
        ("Базовые тесты", test_jacobian_point_basic),
        ("Продвинутые тесты", test_jacobian_point_advanced),
        ("Граничные случаи", test_jacobian_point_edge_cases),
        ("Тесты производительности", test_jacobian_performance),
    ]
    
    passed = 0
    failed = 0
    
    for test_name, test_func in tests:
        try:
            test_func()
            print(f" {test_name}: ПРОЙДЕНЫ")
            passed += 1
        except Exception as e:
            print(f" {test_name}: ПРОВАЛЕН - {e}")
            failed += 1
        print()
    
    print("=" * 70)
    print("📊 ИТОГИ ТЕСТИРОВАНИЯ:")
    print(f"   Пройдено: {passed} тестов")
    print(f"   Провалено: {failed} тестов")
    print(f"   Общий результат: {' ВСЕ ТЕСТЫ ПРОЙДЕНЫ' if failed == 0 else ' ЕСТЬ ОШИБКИ'}")
    
    return failed == 0

def demonstrate_jacobian_usage():
    """Демонстрация использования JacobianPoint"""
    print("\n" + "=" * 70)
    print("ДЕМОНСТРАЦИЯ ИСПОЛЬЗОВАНИЯ")
    print("=" * 70)
    
    curve = EllipticCurve(None, None, None, None, 'little')
    G = curve.G
    
    print("1. Создание якобиановой точки из аффинной:")
    G_jac = JacobianPoint.from_affine(G, curve)
    print(f"   Аффинная: {G}")
    print(f"   Якобианова: {G_jac}")
    print(f"   Координаты: X={hex(G_jac.X)}, Y={hex(G_jac.Y)}, Z={hex(G_jac.Z)}")
    
    print("\n2. Обратная конвертация:")
    G_back = G_jac.to_affine()
    print(f"   Результат: {G_back}")
    print(f"   Совпадение: {'' if G == G_back else ''}")
    
    print("\n3. Работа с бесконечно удаленной точкой:")
    inf_jac = JacobianPoint(1, 1, 0, curve)
    print(f"   Якобианова: {inf_jac}")
    print(f"   is_infinity(): {inf_jac.is_infinity()}")
    inf_affine = inf_jac.to_affine()
    print(f"   Аффинная: {inf_affine}")
    print(f"   is_infinity(): {inf_affine.is_infinity()}")
    
    print("\n4. Сравнение точек:")
    G_jac2 = JacobianPoint.from_affine(G, curve)
    G2 = curve.multiply_binary_left_to_right(2, G)
    G2_jac = JacobianPoint.from_affine(G2, curve)
    
    print(f"   G_jac == G_jac2: {G_jac == G_jac2} (ожидается True)")
    print(f"   G_jac == G2_jac: {G_jac == G2_jac} (ожидается False)")
    print(f"   G_jac == G: {G_jac.to_affine() == G} (ожидается True)")

if __name__ == "__main__":
    success = run_all_jacobian_tests()
    if success:
        demonstrate_jacobian_usage()
    else:
        print("\n Демонстрация пропущена из-за ошибок в тестах")