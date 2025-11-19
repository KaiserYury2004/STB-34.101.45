from EC import EllipticCurve
from Belt import belt_hash,belt_block_encrypt
import random
import os
import struct

import os
import random

# Вспомогательные функции
def encode_oid(oid_numbers):
    """
    Кодирование OID согласно ГОСТ 34.973
    """
    if len(oid_numbers) < 2:
        raise ValueError("OID должен содержать минимум 2 числа")
    
    d1, d2 = oid_numbers[0], oid_numbers[1]
    if d1 not in [0, 1, 2]:
        raise ValueError("d1 должен быть 0, 1 или 2")
    if d1 in [0, 1] and d2 >= 40:
        raise ValueError("При d1=0 или 1, d2 должен быть < 40")
    
    # Первые два числа кодируются как 40*d1 + d2
    first_number = 40 * d1 + d2
    remaining_numbers = oid_numbers[2:]
    encoded_numbers = []
    encoded_numbers.extend(encode_single_oid_number(first_number))
    
    for number in remaining_numbers:
        encoded_numbers.extend(encode_single_oid_number(number))
    
    V = bytes(encoded_numbers)
    l = len(V)
    
    # Кодируем длину V
    if l < 128:
        L = bytes([l])
    else:
        # Представляем длину в base-256
        bytes_repr = []
        temp = l
        while temp > 0:
            bytes_repr.append(temp & 0xFF)
            temp //= 256
        bytes_repr.reverse()
        r = len(bytes_repr) - 1
        L = bytes([129 + r]) + bytes(bytes_repr)
    
    # Формирование окончательного OID
    OID_D = b'\x06' + L + V
    
    return OID_D

def encode_single_oid_number(number):
    """
    Кодирование одного числа OID
    """
    if number == 0:
        return [0]
    
    # Для чисел 0-127 кодируем одним байтом
    if number < 128:
        return [number]
    
    parts = []
    n = number
    while n > 0:
        parts.append(n % 128)
        n //= 128
    
    parts.reverse()
    
    encoded = []
    for i, part in enumerate(parts):
        if i < len(parts) - 1:
            encoded.append(part | 0x80)  # Устанавливаем старший бит
        else:
            encoded.append(part)  # Последний байт без старшего бита
    
    return encoded

def belt_block_with_theta(data, theta):
    """
    belt-block шифрование с использованием theta как ключа
    """
    if len(data) != 16:
        raise ValueError("belt-block работает с блоками по 16 байт")
    
    # Используем theta как ключ (дополняем/обрезаем до 32 байт)
    if len(theta) < 32:
        key = theta + b'\x00' * (32 - len(theta))
    else:
        key = theta[:32]
    
    # Используем готовую функцию belt_block_encrypt
    return belt_block_encrypt(data, key)

def format_number(num, bit_length, endian='little'):
    """Форматирование числа в байтовую строку"""
    byte_length = (bit_length + 7) // 8
    return num.to_bytes(byte_length, endian)

def find_minimal_l(p):
    """Найти минимальное l такое, что p < 2^(2l)"""
    l = 1
    while p >= 2**(2*l):
        l += 1
    return l

# Основная функция генерации одноразового ключа
def generate_ephemeral_private_key(d, curve, t=None, n=2, oid_numbers=None):
    """
    Алгоритм генерации одноразового личного ключа
    
    Параметры:
    d - личный ключ (integer)
    curve - объект эллиптической кривой
    t - произвольные данные (bytes)
    n - параметр (2, 3 или 4)
    oid_numbers - числа OID [d1, d2, ..., dn]
    
    Возвращает:
    k - одноразовый личный ключ
    """
    print("=" * 70)
    print("ГЕНЕРАЦИЯ ОДНОРАЗОВОГО ЛИЧНОГО КЛЮЧА")
    print("=" * 70)
    
    q = curve.q
    
    # Шаг 1: Выбрать t произвольным образом
    if t is None:
        t = os.urandom(32)
    print(f"ШАГ 1: t = {t.hex()} (длина: {len(t)} байт)")
    
    # Шаг 2: Установить θ ← belt-hash(OID(h) ‖ ⟨d⟩2l ‖ t)
    l = find_minimal_l(curve.p)
    
    # Кодируем OID
    if oid_numbers is None:
        # OID для belt-hash согласно примеру: {1 2 112 0 2 0 34 101 31 81}
        oid_numbers = [1, 2, 112, 0, 2, 0, 34, 101, 31, 81]
    
    OID_h = encode_oid(oid_numbers)
    print(f"OID(h) = {OID_h.hex()}")
    print(f"OID числа: {oid_numbers}")
    
    # Форматируем d с учетом порядка байт
    d_bytes = format_number(d, 2*l, curve.endian)
    print(f"⟨d⟩{2*l} = {d_bytes.hex()} ({curve.endian}-endian)")
    
    # Вычисляем θ
    theta_input = OID_h + d_bytes + t
    print(f"Вход для belt-hash: OID(h) ‖ ⟨d⟩{2*l} ‖ t")
    print(f"                    = {theta_input.hex()}")
    
    theta = belt_hash(theta_input)
    print(f"ШАГ 2: θ = belt-hash(...) = {theta.hex()}")
    
    # Шаг 3: Установить r ← H (используем θ как H)
    block_size = 16  # 128 бит = 16 байт
    total_blocks_needed = n * block_size
    
    # Дополняем θ до нужного размера
    if len(theta) < total_blocks_needed:
        H_padded = theta + b'\x00' * (total_blocks_needed - len(theta))
    else:
        H_padded = theta[:total_blocks_needed]
    
    r = []
    for i in range(n):
        start_idx = i * block_size
        end_idx = start_idx + block_size
        r_block = H_padded[start_idx:end_idx]
        r.append(r_block)
    
    print(f"ШАГ 3: r ← H (θ разделен на {n} блоков по 128 бит)")
    for i, r_block in enumerate(r):
        print(f"       r[{i+1}] = {r_block.hex()}")
    
    # Шаг 4: Для i = 1 до 2 выполнить:
    for i in range(1, 3):
        print(f"\nШАГ 4.{i}:")
        
        # Вычисляем s в зависимости от n
        if n == 2:
            s = r[0]
            print(f"  n=2: s ← r1 = {s.hex()}")
            
        elif n == 3:
            s = bytes(a ^ b for a, b in zip(r[0], r[1]))
            print(f"  n=3: s ← r1 ⊕ r2 = {s.hex()}")
            r[0] = r[1]
            print(f"       r1 ← r2 = {r[0].hex()}")
            
        elif n == 4:
            s_temp = bytes(a ^ b for a, b in zip(r[0], r[1]))
            s = bytes(a ^ b for a, b in zip(s_temp, r[2]))
            print(f"  n=4: s ← r1 ⊕ r2 ⊕ r3 = {s.hex()}")
            r[0] = r[1]
            r[1] = r[2]
            print(f"       r1 ← r2 = {r[0].hex()}")
            print(f"       r2 ← r3 = {r[1].hex()}")
        else:
            raise ValueError(f"Неподдерживаемое n: {n}")
        
        # r_{n-1} ← belt-block(s, θ) ⊕ r_n ⊕ ⟨i⟩128
        belt_result = belt_block_with_theta(s, theta)
        print(f"  belt-block(s, θ) = {belt_result.hex()}")
        
        # ⟨i⟩128 с учетом порядка байт
        if curve.endian == 'little':
            i_128 = i.to_bytes(16, 'little')
        else:
            i_128 = i.to_bytes(16, 'big')
        print(f"  ⟨{i}⟩128 = {i_128.hex()} ({curve.endian}-endian)")
        
        r_n = r[n-1]
        print(f"  r{n} = {r_n.hex()}")
        
        # Вычисляем r_{n-1}
        r_n_minus_1 = bytes(a ^ b ^ c for a, b, c in zip(belt_result, r_n, i_128))
        r[n-2] = r_n_minus_1
        
        print(f"  r{n-1} ← belt-block(s, θ) ⊕ r{n} ⊕ ⟨{i}⟩128")
        print(f"       = {belt_result.hex()} ⊕ {r_n.hex()} ⊕ {i_128.hex()}")
        print(f"       = {r_n_minus_1.hex()}")
        
        # r_n ← s
        r[n-1] = s
        print(f"  r{n} ← s = {s.hex()}")
        
        # Вывод текущего состояния
        print(f"  Текущее состояние r:")
        for j, r_block in enumerate(r):
            print(f"    r[{j+1}] = {r_block.hex()}")
    
    # Шаг 5: Установить k ← r̄ (числовое представление r)
    k_bytes = b''.join(r)
    
    # r̄ - числовое представление байтовой строки r
    if curve.endian == 'little':
        k_int = int.from_bytes(k_bytes, 'little')
    else:
        k_int = int.from_bytes(k_bytes, 'big')
    
    k = (k_int % (q - 1)) + 1
    
    print(f"\nШАГ 5: k ← r̄")
    print(f"       r = {k_bytes.hex()}")
    print(f"       r̄ = {hex(k_int)} ({curve.endian}-endian)")
    print(f"       k = r̄ mod (q-1) + 1 = {hex(k)}")
    
    # Проверка диапазона
    if not (1 <= k <= q - 1):
        raise ValueError(f"k вне диапазона: 1 ≤ {k} ≤ {q-1}")
    
    print(f"\n Одноразовый личный ключ сгенерирован: {hex(k)}")
    return k

# Функция для тестирования OID кодирования
def test_oid_encoding():
    """Тестирование кодирования OID"""
    print("ТЕСТИРОВАНИЕ OID КОДИРОВАНИЯ")
    print("=" * 70)
    
    # Пример из спецификации: {1 2 112 0 2 0 34 101 31 81}
    oid_numbers = [1, 2, 112, 0, 2, 0, 34, 101, 31, 81]
    encoded_oid = encode_oid(oid_numbers)
    
    print(f"OID числа: {oid_numbers}")
    print(f"Закодированный OID: {encoded_oid.hex()}")
    print(f"Ожидаемый результат: 06092a7000020022651f51")
    print(f"Совпадение: {'✓' if encoded_oid.hex() == '06092a7000020022651f51' else '✗'}")

# Основное тестирование
def test_ephemeral_key_generation():
    """Тестирование алгоритма генерации одноразового ключа"""
    print("ТЕСТИРОВАНИЕ ГЕНЕРАЦИИ ОДНОРАЗОВОГО КЛЮЧА")
    print("=" * 70)
    
    # Создаем кривую
    curve = EllipticCurve(None, None, None, None)
    
    # Тестовый личный ключ
    d = random.randint(1, curve.q - 1)
    print(f"Личный ключ d: {hex(d)}")
    print(f"Порядок кривой q: {hex(curve.q)}")
    print()
    
    # Тестируем с разными n
    test_cases = [
        (2, "n=2"),
        (3, "n=3"), 
        (4, "n=4")
    ]
    
    for n, description in test_cases:
        print(f"\n{'='*60}")
        print(f"ТЕСТ: {description}")
        print(f"{'='*60}")
        
        try:
            # OID для belt-hash
            oid_numbers = [1, 2, 112, 0, 2, 0, 34, 101, 31, 81]
            
            k = generate_ephemeral_private_key(
                d=d,
                curve=curve,
                t=b'\x01' * 32,  # Фиксированный t для воспроизводимости
                n=n,
                oid_numbers=oid_numbers
            )
            
            print(f"\n{'='*20} РЕЗУЛЬТАТ {'='*20}")
            print(f" Успех: k = {hex(k)}")
            assert 1 <= k <= curve.q - 1, f"Ключ вне диапазона: {k}"
            print(f" Проверка диапазона: 1 ≤ {k} ≤ {curve.q-1}")
            
        except Exception as e:
            print(f" Ошибка: {e}")

# Дополнительные утилиты
def generate_ephemeral_key_simple(d, curve, message=None, context=None):
    """
    Упрощенная версия генерации одноразового ключа
    """
    if message is None:
        message = os.urandom(32)
    
    # Формируем t из контекста и хеша сообщения
    message_hash = belt_hash(message)
    if context:
        t = context + message_hash
    else:
        t = message_hash
    
    return generate_ephemeral_private_key(d, curve, t=t, n=2)

if __name__ == "__main__":
    # Тест OID кодирования
    test_oid_encoding()
    
    print("\n" + "="*70)
    
    # Тести генерации ключа
    test_ephemeral_key_generation()