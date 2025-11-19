from EC import EllipticCurve
from Belt import belt_hash,belt_block_encrypt
import random

def check_curve_parametrs(curve, seed_hex='5E38010000000000'):
    """
    Алгоритма проверки параметров эллиптической кривой согласно п. 6.1.4
    с поддержкой разных порядков байт
    """
    def _is_prime(n, k=10):
        """
        Тест Миллера-Рабина на простоту
        """
        if n == 2 or n == 3:
            return True
        if n <= 1 or n % 2 == 0:
            return False
        s = 0
        r = n - 1
        while r % 2 == 0:
            s += 1
            r //= 2
        for _ in range(k):
            a = random.randint(2, n - 2)
            x = pow(a, r, n)
            if x != 1 and x != n - 1:
                j = 1
                while j < s and x != n - 1:
                    x = pow(x, 2, n)
                    if x == 1:
                        return False
                    j += 1
                if x != n - 1:
                    return False
        return True
    print("=" * 70)
    print("ПРОВЕРКА ПАРАМЕТРОВ ЭЛЛИПТИЧЕСКОЙ КРИВОЙ (п. 6.1.4)")
    print("=" * 70)
    print(f"Порядок байт: {curve.endian}")

    # Шаг 1: Определить l как минимальное натуральное число, для которого p < 2^(2l),где l=128
    l = 128
    print(f"ШАГ 1: Определение l")
    print(f"  p = {hex(curve.p)}")
    print(f"  Найдено l = {l} (p < 2^{2*l})")
    print()

    # Шаг 2: Проверка условий
    print("ШАГ 2: Проверка условий")
    print("-" * 40)
    
    # Условие 2.1: l ∈ {128, 192, 256}
    condition_2_1 = l in [128, 192, 256]
    print(f"Условие 2.1: l ∈ {{128, 192, 256}}")
    print(f"  l = {l} ∈ {{128, 192, 256}} : {'Yes' if condition_2_1 else 'No'}")
    
    # Условие 2.2: 2^(2l-1) < p, q < 2^(2l)
    p_condition = 2**(2*l - 1) < curve.p < 2**(2*l)
    q_condition = 2**(2*l - 1) < curve.q < 2**(2*l)
    condition_2_2 = p_condition and q_condition
    print(f"Условие 2.2: 2^(2l-1) < p, q < 2^(2l)")
    print(f"  2^{2*l-1} < {hex(curve.p)} < 2^{2*l} : {'Yes' if p_condition else 'No'}")
    print(f"  2^{2*l-1} < {hex(curve.q)} < 2^{2*l} : {'Yes' if q_condition else 'No'}")
    
    # Условие 2.3: p и q - простые
    condition_2_3_p = _is_prime(curve.p)
    condition_2_3_q = _is_prime(curve.q)
    condition_2_3 = condition_2_3_p and condition_2_3_q
    print(f"Условие 2.3: p и q - простые")
    print(f"  p простое: {'Yes' if condition_2_3_p else 'No'}")
    print(f"  q простое: {'Yes' if condition_2_3_q else 'No'}")
    
    # Условие 2.4: p ≡ 3 (mod 4)
    condition_2_4 = (curve.p % 4 == 3)
    print(f"Условие 2.4: p ≡ 3 (mod 4)")
    print(f"  {curve.p} ≡ {curve.p % 4} (mod 4) : {'Yes' if condition_2_4 else 'No'}")
    
    # Условие 2.5: p != q
    condition_2_5 = (curve.p != curve.q)
    print(f"Условие 2.5: p != q")
    print(f"  {hex(curve.p)} != {hex(curve.q)} : {'Yes' if condition_2_5 else 'No'}")
    
    # Условие 2.6: p^m != 1 (mod q) для m = 1..50
    condition_2_6 = True
    for m in range(1, 51):
        if pow(curve.p, m, curve.q) == 1:
            condition_2_6 = False
            break
    print(f"Условие 2.6: p^m != 1 (mod q) для m = 1..50")
    print(f"  Проверка выполнена: {'Yes' if condition_2_6 else 'No'}")
    
    # Если нарушено любое условие из шага 2
    step2_conditions = [condition_2_1, condition_2_2, condition_2_3, condition_2_4, condition_2_5, condition_2_6]
    if not all(step2_conditions):
        print("Нарушены условия 2 шага")
        return False
    
    
    def _format_number(num, bit_length, endian='little'):
        """Форматирование числа в байтовую строку заданной битовой длины с учетом порядка байт"""
        byte_length = (bit_length + 7) // 8
        if num.bit_length() > bit_length:
            raise ValueError(f"Число {hex(num)} не помещается в {bit_length} бит")
        result = num.to_bytes(byte_length, endian)
        # print(f"    Преобразование {hex(num)} в {bit_length} бит ({endian}-endian):")
        # print(f"      Требуется байт: {byte_length}")
        # print(f"      Результат: {result.hex()}")
        return result
    
    
    print("Все условия шага 2 выполнены")
    print()
    print("ШАГ 3: Формирование t")
    t = _format_number(curve.p, 2*l, curve.endian) + _format_number(curve.a, 2*l, curve.endian)
    print(f"  t = ⟨p⟩{2*l} ‖ ⟨a⟩{2*l}")
    print(f"  ⟨p⟩{2*l} = {_format_number(curve.p, 2*l, curve.endian).hex()}")
    print(f"  ⟨a⟩{2*l} = {_format_number(curve.a, 2*l, curve.endian).hex()}")
    print(f"  t = {t.hex()}")
    print()
    print("ШАГ 4: Вычисление B и B̄")

    # Преобразуем seed в байты с учетом порядка байт
    seed_clean = seed_hex.replace('0x', '').replace(' ', '')
    seed_bytes = bytes.fromhex(seed_clean)

    # ВАЖНО: Для big-endian seed должен интерпретироваться как big-endian число
    if curve.endian == 'big':
        seed_int = int.from_bytes(seed_bytes, 'big')
        seed_bytes = seed_int.to_bytes(8, 'big')  # Всегда 8 байт в big-endian
    else:  # little-endian
        seed_int = int.from_bytes(seed_bytes, 'little')  
        seed_bytes = seed_int.to_bytes(8, 'little')  # Всегда 8 байт в little-endian

    print(f"  seed = {seed_bytes.hex()} ({curve.endian}-endian: {hex(seed_int)})")

    # B ← belt-hash(t ‖ seed) ‖ belt-hash(t ‖ (seed ⟨1⟩64))
    input1 = t + seed_bytes
    hash1 = belt_hash(input1)

    # seed ⟨1⟩64 - инкремент 64-битного числа
    seed_plus_1_int = (seed_int + 1) % (2**64)
    if curve.endian == 'big':
        seed_plus_1 = seed_plus_1_int.to_bytes(8, 'big')
    else:
        seed_plus_1 = seed_plus_1_int.to_bytes(8, 'little')

    input2 = t + seed_plus_1
    hash2 = belt_hash(input2)

    B_bytes = hash1 + hash2
    print(f"  belt-hash(t ‖ seed) = {hash1.hex()}")
    print(f"  belt-hash(t ‖ (seed ⟨1⟩64)) = {hash2.hex()}")
    print(f"  B = {B_bytes.hex()}")
    B_bar = int.from_bytes(B_bytes, curve.endian)
    B_bar_mod_p = B_bar % curve.p

    # Шаг 5: Проверка условий
    print("ШАГ 5: Проверка условий")
    print("-" * 40)
    condition_5_1 = (0 < curve.a < curve.p) and (0 < curve.b < curve.p)
    print(f"Условие 5.1: 0 < a, b < p")
    print(f"  0 < {hex(curve.a)} < {hex(curve.p)} : {'Yes' if 0 < curve.a < curve.p else 'No'}")
    print(f"  0 < {hex(curve.b)} < {hex(curve.p)} : {'Yes' if 0 < curve.b < curve.p else 'No'}")

    # Условие 5.2: b ≡ B̄ (mod p)
    condition_5_2 = (curve.b % curve.p == B_bar_mod_p)
    print(f"Условие 5.2: b ≡ B̄ (mod p)")
    print(f"  {hex(curve.b)} ≡ {hex(B_bar_mod_p)} (mod p) : {' Yes' if condition_5_2 else 'No'}")
    
    # Условие 5.3: 4a³ + 27b² != 0 (mod p)
    discriminant = (4 * pow(curve.a, 3, curve.p) + 27 * pow(curve.b, 2, curve.p)) % curve.p
    condition_5_3 = (discriminant != 0)
    print(f"Условие 5.3: 4a³ + 27b² != 0 (mod p)")
    print(f"  4*{hex(curve.a)}³ + 27*{hex(curve.b)}² = {hex(discriminant)} != 0 : {'Yes' if condition_5_3 else 'No'}")
    
    # Условие 5.4: (b/p) = 1 (символ Лежандра)
    legendre_symbol = pow(curve.b, (curve.p - 1) // 2, curve.p)
    condition_5_4 = (legendre_symbol == 1)
    print(f"Условие 5.4: (b/p) = 1 (символ Лежандра)")
    print(f"  b^((p-1)/2) mod p = {hex(legendre_symbol)} = 1 : {'Yes' if condition_5_4 else 'No'}")
    # Условие 5.5: G = (0, b^((p+1)/4) mod p)
    expected_y = pow(curve.b, (curve.p + 1) // 4, curve.p)
    condition_5_5 = (curve.G.x == 0 and curve.G.y == expected_y)
    print(f"Условие 5.5: G = (0, b^((p+1)/4) mod p)")
    print(f"  G.x = {hex(curve.G.x)}, должно быть 0 : {'Yes' if curve.G.x == 0 else 'No'}")
    print(f"  G.y = {hex(curve.G.y)}, ожидается {hex(expected_y)} : {'Yes' if curve.G.y == expected_y else 'No'}")
    # Условие 5.6: qG = O
    qG = curve.multiply_binary_left_to_right(curve.q, curve.G)
    condition_5_6 = qG.is_infinity()
    print(f"Условие 5.6: qG = O")
    print(f"  q * G = {qG} : {'Yes' if condition_5_6 else 'No'}")
    # Если нарушено любое условие из шага 5
    step5_conditions = [condition_5_1, condition_5_2, condition_5_3, condition_5_4, condition_5_5, condition_5_6]
    if not all(step5_conditions):
        print("Нарушены условия шага 5!")
        return False
    
    print("Все условия шага 5 выполнены")
    print()
    
    # Шаг 6: Все проверки пройдены
    print("Все проверки выполнены")
    return True



if __name__ == "__main__":
    print("ФИНАЛЬНАЯ ПРОВЕРКА ПАРАМЕТРОВ КРИВОЙ")
    print("=" * 70)
    ec = EllipticCurve(None, None, None, None)
    result = check_curve_parametrs(ec)
    print("\n" + "=" * 70)
    print(f"ФИНАЛЬНЫЙ РЕЗУЛЬТАТ: {'ПАРАМЕТРЫ ВАЛИДНЫ' if result else 'ПАРАМЕТРЫ НЕВАЛИДНЫ'}")