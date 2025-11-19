from EC import EllipticCurve
from Belt import belt_hash,belt_block_encrypt
import random
import os

def generate_ecdsa_signature(d, M, curve, oid_numbers=None):
    """
    Алгоритм выработки ЭЦП
    
    Параметры:
    d - личный ключ (integer)
    M - сообщение (bytes)
    curve - объект эллиптической кривой
    oid_numbers - числа OID [d1, d2, ...] (опционально)
    
    Возвращает:
    S - подпись (bytes): S0 ‖ S1
    """
    print("=" * 70)
    print("ВЫРАБОТКА ЭЦП")
    print("=" * 70)
    
    q = curve.q
    l = _find_minimal_l(curve.p)
    
    print(f"Сообщение M: {M}")
    print(f"Длина сообщения: {len(M)} байт")
    print(f"Личный ключ d: {hex(d)}")
    print(f"Параметр l: {l}")
    print(f"Порядок кривой q: {hex(q)}")
    
    # Шаг 1: Установить H ← h(X)
    H = belt_hash(M)
    print(f"\nШАГ 1: H = h(X) = belt-hash(M)")
    print(f"       H = {H.hex()}")
    
    # Шаг 2: Выработать k ∈ {1, 2, ..., q-1}
    k = random.randint(1, q - 1)
    print(f"\nШАГ 2: k = {hex(k)}")
    
    # Шаг 3: Установить R ← kG
    R = curve.multiply_binary_left_to_right(k, curve.G)
    print(f"\nШАГ 3: R = kG = {R}")
    
    # Шаг 4: Установить S0 ← ⟨belt-hash(OID(h) ‖ ⟨R⟩2l ‖ H)⟩l
    print(f"\nШАГ 4: Вычисление S0")
    
    # Кодируем OID если не предоставлен
    if oid_numbers is None:
        oid_numbers = [1, 2, 112, 0, 2, 0, 34, 101, 31, 81]
    
    OID_h = _encode_oid(oid_numbers)
    print(f"  OID(h) = {OID_h.hex()}")
    
    # Форматируем R с учетом порядка байт
    R_bytes = _format_number(R.x, 2*l, curve.endian) + _format_number(R.y, 2*l, curve.endian)
    print(f"  ⟨R⟩{2*l} = {R_bytes.hex()}")
    
    # Вычисляем belt-hash
    s0_input = OID_h + R_bytes + H
    print(f"  Вход для belt-hash: OID(h) ‖ ⟨R⟩{2*l} ‖ H")
    print(f"                      = {s0_input.hex()}")
    
    s0_hash = belt_hash(s0_input)
    print(f"  belt-hash(...) = {s0_hash.hex()}")
    
    # Берем первые l бит (l/8 байт)
    s0_byte_length = (l + 7) // 8
    S0 = s0_hash[:s0_byte_length]
    print(f"  S0 = ⟨belt-hash(...)⟩{l} = {S0.hex()}")
    
    # Шаг 5: Установить S1 ← ⟨(k - H̄) - (S̄₀ + 2^l)d) mod q⟩2l
    print(f"\nШАГ 5: Вычисление S1")
    
    # H̄ - числовое представление H
    H_bar = int.from_bytes(H, curve.endian)
    print(f"  H̄ = {hex(H_bar)} ({curve.endian}-endian)")
    
    # S̄₀ - числовое представление S0
    S0_bar = int.from_bytes(S0, curve.endian)
    print(f"  S̄₀ = {hex(S0_bar)} ({curve.endian}-endian)")
    
    # Вычисляем (k - H̄) - (S̄₀ + 2^l)d) mod q
    term1 = (k - H_bar) % q
    print(f"  (k - H̄) mod q = ({hex(k)} - {hex(H_bar)}) mod {hex(q)} = {hex(term1)}")
    
    term2 = (S0_bar + (1 << l)) % q
    print(f"  (S̄₀ + 2^{l}) mod q = ({hex(S0_bar)} + {hex(1 << l)}) mod {hex(q)} = {hex(term2)}")
    
    term3 = (term2 * d) % q
    print(f"  (S̄₀ + 2^{l}) * d mod q = {hex(term2)} * {hex(d)} mod {hex(q)} = {hex(term3)}")
    
    s1_value = (term1 - term3) % q
    print(f"  S1 значение = (k - H̄) - ((S̄₀ + 2^{l}) * d) mod q")
    print(f"               = {hex(term1)} - {hex(term3)} mod {hex(q)} = {hex(s1_value)}")
    
    # Форматируем S1
    S1 = _format_number(s1_value, 2*l, curve.endian)
    print(f"  S1 = ⟨{hex(s1_value)}⟩{2*l} = {S1.hex()}")
    
    # Шаг 6: Установить S ← S0 ‖ S1
    S = S0 + S1
    print(f"\nШАГ 6: S = S0 ‖ S1")
    print(f"       S = {S.hex()}")
    print(f"       Длина S: {len(S)} байт")
    
    # Шаг 7: Возвратить S
    print(f"\n ЭЦП ВЫРАБОТАНА УСПЕШНО")
    return S, S0, S1

def print_signature_components(S, S0, S1, curve):
    """
    Дополнительная функция для вывода компонентов подписи
    
    Параметры:
    S - полная подпись (bytes)
    S0 - компонент S0 (bytes) 
    S1 - компонент S1 (bytes)
    curve - объект кривой
    """
    print("\n" + "=" * 70)
    print("КОМПОНЕНТЫ ПОДПИСИ")
    print("=" * 70)
    
    l = _find_minimal_l(curve.p)
    
    print(f"Параметр l: {l}")
    print(f"Длина S0: {len(S0)} байт ({len(S0)*8} бит)")
    print(f"Длина S1: {len(S1)} байт ({len(S1)*8} бит)")
    print(f"Длина S: {len(S)} байт ({len(S)*8} бит)")
    print()
    
    print("S0 (первые l бит):")
    print(f"  HEX: {S0.hex()}")
    print(f"  Двоичное: {bin(int.from_bytes(S0, 'big'))[2:].zfill(len(S0)*8)}")
    print(f"  Числовое: {int.from_bytes(S0, curve.endian)}")
    print()
    
    print("S1 (2l бит):")
    print(f"  HEX: {S1.hex()}")
    print(f"  Числовое: {int.from_bytes(S1, curve.endian)}")
    print()
    
    print("Полная подпись S = S0 ‖ S1:")
    print(f"  HEX: {S.hex()}")
    print(f"  Длина: {len(S)} байт")

# Вспомогательные функции
def _encode_oid(oid_numbers):
    """Кодирование OID согласно ГОСТ 34.973"""
    if len(oid_numbers) < 2:
        raise ValueError("OID должен содержать минимум 2 числа")
    
    d1, d2 = oid_numbers[0], oid_numbers[1]
    if d1 not in [0, 1, 2]:
        raise ValueError("d1 должен быть 0, 1 или 2")
    if d1 in [0, 1] and d2 >= 40:
        raise ValueError("При d1=0 или 1, d2 должен быть < 40")
    
    first_number = 40 * d1 + d2
    remaining_numbers = oid_numbers[2:]
    
    encoded_numbers = []
    encoded_numbers.extend(_encode_single_oid_number(first_number))
    
    for number in remaining_numbers:
        encoded_numbers.extend(_encode_single_oid_number(number))
    
    V = bytes(encoded_numbers)
    
    l = len(V)
    if l < 128:
        L = bytes([l])
    else:
        bytes_repr = []
        temp = l
        while temp > 0:
            bytes_repr.append(temp & 0xFF)
            temp //= 256
        bytes_repr.reverse()
        r = len(bytes_repr) - 1
        L = bytes([129 + r]) + bytes(bytes_repr)
    
    return b'\x06' + L + V

def _encode_single_oid_number(number):
    """Кодирование одного числа OID"""
    if number == 0:
        return [0]
    
    parts = []
    n = number
    while n > 0:
        parts.append(n % 128)
        n //= 128
    parts.reverse()
    
    encoded = []
    for i, part in enumerate(parts):
        if i < len(parts) - 1:
            encoded.append(part | 0x80)
        else:
            encoded.append(part)
    
    return encoded

def _format_number(num, bit_length, endian='little'):
    """Форматирование числа в байтовую строку"""
    byte_length = (bit_length + 7) // 8
    return num.to_bytes(byte_length, endian)

def _find_minimal_l(p):
    """Найти минимальное l такое, что p < 2^(2l)"""
    l = 1
    while p >= 2**(2*l):
        l += 1
    return l

# Тестирование
def test_signature_generation():
    """Тестирование генерации подписи"""
    print("ТЕСТИРОВАНИЕ ГЕНЕРАЦИИ ПОДПИСИ")
    print("=" * 70)
    
    # Создаем кривую
    curve = EllipticCurve(None, None, None, None)
    
    # Генерируем ключевую пару
    d = random.randint(1, curve.q - 1)
    
    print(f"Личный ключ: {hex(d)}")
    print(f"Порядок кривой: {hex(curve.q)}")
    print()
    
    # Тестовые сообщения
    messages = [
        b"Test message 1",
        b"Another test message",
        b"Short"
    ]
    
    for i, message in enumerate(messages):
        print(f"\n{'='*70}")
        print(f"ТЕСТ {i+1}: {message}")
        print(f"{'='*70}")
        
        try:
            # Генерация подписи
            S, S0, S1 = generate_ecdsa_signature(
                d=d,
                M=message,
                curve=curve,
                oid_numbers=[1, 2, 112, 0, 2, 0, 34, 101, 31, 81]
            )
            
            # Вывод компонентов
            print_signature_components(S, S0, S1, curve)
            
            print(f"\n ТЕСТ {i+1} ПРОЙДЕН УСПЕШНО")
            
        except Exception as e:
            print(f" Ошибка в тесте {i+1}: {e}")
def verify_ecdsa_signature(Q, M, S, curve, oid_numbers=None):
    """
    Алгоритм проверки ЭЦП
    
    Параметры:
    Q - открытый ключ (Point)
    M - сообщение (bytes)
    S - подпись (bytes): S0 ‖ S1
    curve - объект эллиптической кривой
    oid_numbers - числа OID [d1, d2, ...] (опционально)
    
    Возвращает:
    bool - True если подпись верна, False otherwise
    """
    print("ПРОВЕРКА ЭЦП")
    
    q = curve.q
    l = _find_minimal_l(curve.p)
    
    print(f"Сообщение M: {M}")
    print(f"Открытый ключ Q: {Q}")
    print(f"Подпись S: {S}")
    print(f"Длина S: {len(S)} байт")
    print(f"Параметр l: {l}")
    print(f"Ожидаемая длина S: {3*l} бит ({3*l//8} байт)")
    expected_bit_length = 3 * l
    actual_bit_length = len(S) * 8
    
    print(f"\nШАГ 1: Проверка длины подписи |S| = 3l")
    print(f"  |S| = {actual_bit_length} бит")
    print(f"  3l = {expected_bit_length} бит")
    
    if actual_bit_length != expected_bit_length:
        print(f"   |S| ≠ 3l - возвращаем НЕТ")
        return False
    print(f"   |S| = 3l - продолжаем проверку")
    
    # Шаг 2: Представить S в виде S = S0 ‖ S1, где S0 ∈ {0,1}^l, S1 ∈ {0,1}^{2l}
    s0_byte_length = (l + 7) // 8
    s1_byte_length = (2*l + 7) // 8
    
    S0 = S[:s0_byte_length]
    S1 = S[s0_byte_length:s0_byte_length + s1_byte_length]
    
    print(f"\nШАГ 2: Разделение S на S0 и S1")
    print(f"  S0 = {S0.hex()} (длина: {len(S0)} байт)")
    print(f"  S1 = {S1.hex()} (длина: {len(S1)} байт)")
    
    # Шаг 3: Если S̄₁ ≥ q, то возвратить НЕТ
    S1_bar = int.from_bytes(S1, curve.endian)
    print(f"\nШАГ 3: Проверка S̄₁ < q")
    print(f"  S̄₁ = {hex(S1_bar)}")
    print(f"  q = {hex(q)}")
    
    if S1_bar >= q:
        print(f"S̄₁ ≥ q - возвращаем НЕТ")
        return False
    print(f" S̄₁ < q - продолжаем проверку")
    
    # Шаг 4: Установить H ← h(X)
    H = belt_hash(M)
    H_bar = int.from_bytes(H, curve.endian)
    print(f"\nШАГ 4: H = h(X) = belt-hash(M)")
    print(f"  H = {H.hex()}")
    print(f"  H̄ = {hex(H_bar)}")
    
    # Шаг 5: Установить R ← ((S̄₁ + H̄) mod q)G + (S̄₀ + 2^l)Q
    print(f"\nШАГ 5: Вычисление R")
    
    # S̄₀ - числовое представление S0
    S0_bar = int.from_bytes(S0, curve.endian)
    print(f"  S̄₀ = {hex(S0_bar)}")
    
    # Вычисляем (S̄₁ + H̄) mod q
    term1 = (S1_bar + H_bar) % q
    print(f"  (S̄₁ + H̄) mod q = ({hex(S1_bar)} + {hex(H_bar)}) mod {hex(q)} = {hex(term1)}")
    
    # Вычисляем (S̄₀ + 2^l)
    term2 = (S0_bar + (1 << l)) % q
    print(f"  (S̄₀ + 2^{l}) mod q = ({hex(S0_bar)} + {hex(1 << l)}) mod {hex(q)} = {hex(term2)}")
    
    # Вычисляем R = term1 * G + term2 * Q
    term1_G = curve.multiply_binary_left_to_right(term1, curve.G)
    term2_Q = curve.multiply_binary_left_to_right(term2, Q)
    R = curve.add_points(term1_G, term2_Q)
    
    print(f"  term1 * G = {hex(term1)} * G = {term1_G}")
    print(f"  term2 * Q = {hex(term2)} * Q = {term2_Q}")
    print(f"  R = term1 * G + term2 * Q = {R}")
    
    # Шаг 6: Если R = O, то возвратить НЕТ
    print(f"\nШАГ 6: Проверка R ≠ O")
    if R.is_infinity():
        print(f"   R = O - возвращаем НЕТ")
        return False
    print(f"   R ≠ O - продолжаем проверку")
    
    # Шаг 7: Установить t ← ⟨belt-hash(OID(h) ‖ ⟨R⟩2l ‖ H)⟩l
    print(f"\nШАГ 7: Вычисление t")
    
    # Кодируем OID если не предоставлен
    if oid_numbers is None:
        oid_numbers = [1, 2, 112, 0, 2, 0, 34, 101, 31, 81]
    
    OID_h = _encode_oid(oid_numbers)
    print(f"  OID(h) = {OID_h.hex()}")
    
    # Форматируем R
    R_bytes = _format_number(R.x, 2*l, curve.endian) + _format_number(R.y, 2*l, curve.endian)
    print(f"  ⟨R⟩{2*l} = {R_bytes.hex()}")
    
    # Вычисляем belt-hash
    t_input = OID_h + R_bytes + H
    print(f"  Вход для belt-hash: OID(h) ‖ ⟨R⟩{2*l} ‖ H")
    print(f"                      = {t_input.hex()}")
    
    t_hash = belt_hash(t_input)
    print(f"  belt-hash(...) = {t_hash.hex()}")
    
    # Берем первые l бит
    t = t_hash[:s0_byte_length]
    print(f"  t = ⟨belt-hash(...)⟩{l} = {t.hex()}")
    
    # Шаг 8: Если S0 ≠ t, то возвратить НЕТ
    print(f"\nШАГ 8: Сравнение S0 и t")
    print(f"  S0 = {S0.hex()}")
    print(f"  t  = {t.hex()}")
    
    if S0 != t:
        print(f"S0 ≠ t - возвращаем НЕТ")
        return False
    print(f"S0 = t - подпись верна")
    
    # Шаг 9: Возвратить ДА
    print(f"\nПОДПИСЬ ВЕРНА")
    return True

def test_signature_verification():
    """Тестирование полного цикла генерации и проверки подписи"""
    print("ТЕСТИРОВАНИЕ ПОЛНОГО ЦИКЛА ПОДПИСИ")
    print("=" * 70)
    
    # Создаем кривую
    curve = EllipticCurve(None, None, None, None)
    
    # Генерируем ключевую пару
    d = random.randint(1, curve.q - 1)
    Q = curve.multiply_binary_left_to_right(d, curve.G)
    
    print(f"Личный ключ: {hex(d)}")
    print(f"Открытый ключ: {Q}")
    print()
    
    # Тестовое сообщение
    message = b"Test message for signature verification"
    
    print(f"Сообщение: {message}")
    print()
    
    try:
        # Генерация подписи
        print("ГЕНЕРАЦИЯ ПОДПИСИ:")
        signature_result = generate_ecdsa_signature(
            d=d,
            M=message,
            curve=curve,
            oid_numbers=[1, 2, 112, 0, 2, 0, 34, 101, 31, 81]
        )
        
        # Извлекаем только байтовую подпись S из результата
        if isinstance(signature_result, tuple) and len(signature_result) == 3:
            S, S0, S1 = signature_result
            print(f"Подпись S: {S.hex()}")
            print(f"Длина S: {len(S)} байт")
            print(f"S0: {S0.hex()}")
            print(f"S1: {S1.hex()}")
        else:
            S = signature_result
            print(f"Подпись S: {S.hex()}")
        
        print("\n" + "=" * 70)
        
        # Проверка подписи (должна пройти)
        print("ПРОВЕРКА ПОДПИСИ (корректная):")
        result1 = verify_ecdsa_signature(
            Q=Q,
            M=message,
            S=S,  # Передаем только байтовую подпись S
            curve=curve,
            oid_numbers=[1, 2, 112, 0, 2, 0, 34, 101, 31, 81]
        )
        
        print(f"\nРезультат проверки корректной подписи: {' ПРОШЛА' if result1 else ' НЕ ПРОШЛА'}")
        
        print("\n" + "=" * 70)
        
        # Проверка с измененным сообщением (должна не пройти)
        wrong_message = message + b"modified"
        print("ПРОВЕРКА ПОДПИСИ (измененное сообщение):")
        result2 = verify_ecdsa_signature(
            Q=Q,
            M=wrong_message,
            S=S,  # Передаем только байтовую подпись S
            curve=curve
        )
        
        print(f"\nРезультат проверки с измененным сообщением: {' ПРОШЛА (ОШИБКА!)' if result2 else ' НЕ ПРОШЛА (ОК)'}")
        
        print("\n" + "=" * 70)
        
        # Проверка с поврежденной подписью (должна не пройти)
        damaged_S = S[:-1] + bytes([S[-1] ^ 0x01])  # Изменяем последний байт
        print("🔍 ПРОВЕРКА ПОДПИСИ (поврежденная подпись):")
        result3 = verify_ecdsa_signature(
            Q=Q,
            M=message,
            S=damaged_S,  # Передаем поврежденную подпись
            curve=curve
        )
        
        print(f"\nРезультат проверки поврежденной подписи: {' ПРОШЛА (ОШИБКА!)' if result3 else ' НЕ ПРОШЛА (ОК)'}")
        
        # Итоговый отчет
        print("\n" + "=" * 70)
        print("ИТОГОВЫЙ ОТЧЕТ:")
        print(f"✓ Корректная подпись: {'ПРОШЛА' if result1 else 'НЕ ПРОШЛА'}")
        print(f"✓ Измененное сообщение: {'НЕ ПРОШЛА' if not result2 else 'ПРОШЛА (ОШИБКА)'}")
        print(f"✓ Поврежденная подпись: {'НЕ ПРОШЛА' if not result3 else 'ПРОШЛА (ОШИБКА)'}")
        
        if result1 and not result2 and not result3:
            print("\nВСЕ ТЕСТЫ ПРОЙДЕНЫ УСПЕШНО!")
        else:
            print("\nНЕКОТОРЫЕ ТЕСТЫ НЕ ПРОЙДЕНЫ!")
            
    except Exception as e:
        print(f"Ошибка: {e}")



if __name__ == "__main__":
    test_signature_verification()