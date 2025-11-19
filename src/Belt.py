import struct
H_TABLE = [
    0xB1, 0x94, 0xBA, 0xC8, 0x0A, 0x08, 0xF5, 0x3B, 0x36, 0x6D, 0x00, 0x8E, 0x58, 0x4A, 0x5D, 0xE4,
    0x85, 0x04, 0xFA, 0x9D, 0x1B, 0xB6, 0xC7, 0xAC, 0x25, 0x2E, 0x72, 0xC2, 0x02, 0xFD, 0xCE, 0x0D,
    0x5B, 0xE3, 0xD6, 0x12, 0x17, 0xB9, 0x61, 0x81, 0xFE, 0x67, 0x86, 0xAD, 0x71, 0x6B, 0x89, 0x0B,
    0x5C, 0xB0, 0xC0, 0xFF, 0x33, 0xC3, 0x56, 0xB8, 0x35, 0xC4, 0x05, 0xAE, 0xD8, 0xE0, 0x7F, 0x99,
    0xE1, 0x2B, 0xDC, 0x1A, 0xE2, 0x82, 0x57, 0xEC, 0x70, 0x3F, 0xCC, 0xF0, 0x95, 0xEE, 0x8D, 0xF1,
    0xC1, 0xAB, 0x76, 0x38, 0x9F, 0xE6, 0x78, 0xCA, 0xF7, 0xC6, 0xF8, 0x60, 0xD5, 0xBB, 0x9C, 0x4F,
    0xF3, 0x3C, 0x65, 0x7B, 0x63, 0x7C, 0x30, 0x6A, 0xDD, 0x4E, 0xA7, 0x79, 0x9E, 0xB2, 0x3D, 0x31,
    0x3E, 0x98, 0xB5, 0x6E, 0x27, 0xD3, 0xBC, 0xCF, 0x59, 0x1E, 0x18, 0x1F, 0x4C, 0x5A, 0xB7, 0x93,
    0xE9, 0xDE, 0xE7, 0x2C, 0x8F, 0x0C, 0x0F, 0xA6, 0x2D, 0xDB, 0x49, 0xF4, 0x6F, 0x73, 0x96, 0x47,
    0x06, 0x07, 0x53, 0x16, 0xED, 0x24, 0x7A, 0x37, 0x39, 0xCB, 0xA3, 0x83, 0x03, 0xA9, 0x8B, 0xF6,
    0x92, 0xBD, 0x9B, 0x1C, 0xE5, 0xD1, 0x41, 0x01, 0x54, 0x45, 0xFB, 0xC9, 0x5E, 0x4D, 0x0E, 0xF2,
    0x68, 0x20, 0x80, 0xAA, 0x22, 0x7D, 0x64, 0x2F, 0x26, 0x87, 0xF9, 0x34, 0x90, 0x40, 0x55, 0x11,
    0xBE, 0x32, 0x97, 0x13, 0x43, 0xFC, 0x9A, 0x48, 0xA0, 0x2A, 0x88, 0x5F, 0x19, 0x4B, 0x09, 0xA1,
    0x7E, 0xCD, 0xA4, 0xD0, 0x15, 0x44, 0xAF, 0x8C, 0xA5, 0x84, 0x50, 0xBF, 0x66, 0xD2, 0xE8, 0x8A,
    0xA2, 0xD7, 0x46, 0x52, 0x42, 0xA8, 0xDF, 0xB3, 0x69, 0x74, 0xC5, 0x51, 0xEB, 0x23, 0x29, 0x21,
    0xD4, 0xEF, 0xD9, 0xB4, 0x3A, 0x62, 0x28, 0x75, 0x91, 0x14, 0x10, 0xEA, 0x77, 0x6C, 0xDA, 0x1D
]
def H(byte):
    """Функция H (S-блок)"""
    return H_TABLE[byte]
def G(x, r):
    """Внутренняя функция G для belt-block"""
    bytes_val = struct.pack('<I', x)
    result_bytes = bytes(H(b) for b in bytes_val)
    result = struct.unpack('<I', result_bytes)[0]
    result = ((result << r) | (result >> (32 - r))) & 0xFFFFFFFF
    return result
def belt_block_encrypt(X, K):
    """
    belt-block,основанный на коде Агиевича С.В.
    X - 16 bytes input block
    K - 32 bytes key
    Returns: 16 bytes encrypted block
    """
    x = list(struct.unpack('<4I', X))
    k = list(struct.unpack('<8I', K))
    a, b, c, d = x
    for i in range(8):
        k0 = k[(7*i + 0) % 8]
        k1 = k[(7*i + 1) % 8]
        k2 = k[(7*i + 2) % 8]
        k3 = k[(7*i + 3) % 8]
        k4 = k[(7*i + 4) % 8]
        k5 = k[(7*i + 5) % 8]
        k6 = k[(7*i + 6) % 8]
        temp = (a + k0) & 0xFFFFFFFF
        g5 = G(temp, 5)
        b ^= g5
        temp = (d + k1) & 0xFFFFFFFF
        g21 = G(temp, 21)
        c ^= g21
        temp = (b + k2) & 0xFFFFFFFF
        g13 = G(temp, 13)
        a = (a - g13) & 0xFFFFFFFF
        temp = (b + c + k3) & 0xFFFFFFFF
        e = G(temp, 21) ^ (i + 1)
        b = (b + e) & 0xFFFFFFFF
        c = (c - e) & 0xFFFFFFFF
        temp = (c + k4) & 0xFFFFFFFF
        g13_2 = G(temp, 13)
        d = (d + g13_2) & 0xFFFFFFFF
        temp = (a + k5) & 0xFFFFFFFF
        g21_2 = G(temp, 21)
        b ^= g21_2
        temp = (d + k6) & 0xFFFFFFFF
        g5_2 = G(temp, 5)
        c ^= g5_2
        a, b = b, a
        c, d = d, c
        b, c = c, b
    
    return struct.pack('<4I', b, d, a, c)

def belt_block_xor(dest, src1, src2):
    """XOR двух блоков (16 байт)"""
    return bytes(a ^ b for a, b in zip(src1, src2))

def belt_block_copy(dest, src):
    """Копирование блока (16 байт)"""
    return bytes(src)

def belt_block_neg(dest, src):
    """Отрицание блока (побитовое NOT)"""
    return bytes(~b & 0xFF for b in src)

def belt_compr(h, X):
    """
    belt-compr на основе C кодав зятого у Агиевича С.В.
    h - 32 байта (8 слов) - состояние
    X - 32 байта (8 слов) - входные данные
    Возвращает: обновленное состояние h (32 байта)
    """
    h_bytes = h if isinstance(h, bytes) else bytes(h)
    X_bytes = X if isinstance(X, bytes) else bytes(X)
    h0 = h_bytes[0:16]
    h1 = h_bytes[16:32]
    X0 = X_bytes[0:16]
    X1 = X_bytes[16:32]
    buf = bytearray(48)
    buf0 = belt_block_xor(b'', h0, h1)
    buf[0:16] = buf0
    buf[16:32] = buf0
    buf0_encrypted = belt_block_encrypt(bytes(buf[0:16]), X_bytes)
    buf0_result = belt_block_xor(b'', buf0_encrypted, bytes(buf[16:32]))
    buf[0:16] = buf0_result
    buf[32:48] = h0
    buf[16:32] = h1
    h0_encrypted = belt_block_encrypt(X0, bytes(buf[0:32]))
    h0_result = belt_block_xor(b'', h0_encrypted, X0)
    buf_neg = belt_block_neg(b'', bytes(buf[0:16]))
    buf[16:32] = buf_neg
    h1_encrypted = belt_block_encrypt(X1, bytes(buf[16:48]))
    h1_result = belt_block_xor(b'', h1_encrypted, X1)
    return h0_result + h1_result

def belt_compr2(s, h, X):
    """
    belt-compr2 на основе C кода взятого у Агиевича С.В.
    s - 16 байт (4 слова) - дополнительное состояние
    h - 32 байта (8 слов) - основное состояние
    X - 32 байта (8 слов) - входные данные
    Возвращает: (обновленный s, обновленный h)
    """
    h_bytes = h if isinstance(h, bytes) else bytes(h)
    X_bytes = X if isinstance(X, bytes) else bytes(X)
    s_bytes = s if isinstance(s, bytes) else bytes(s)
    h0 = h_bytes[0:16]
    h1 = h_bytes[16:32]
    X0 = X_bytes[0:16]
    X1 = X_bytes[16:32]
    buf = bytearray(48)
    buf0 = belt_block_xor(b'', h0, h1)
    buf[0:16] = buf0
    buf[16:32] = buf0
    buf0_encrypted = belt_block_encrypt(bytes(buf[0:16]), X_bytes)
    buf0_result = belt_block_xor(b'', buf0_encrypted, bytes(buf[16:32]))
    buf[0:16] = buf0_result
    s_result = belt_block_xor(b'', s_bytes, bytes(buf[0:16]))
    buf[32:48] = h0
    buf[16:32] = h1
    h0_encrypted = belt_block_encrypt(X0, bytes(buf[0:32]))
    h0_result = belt_block_xor(b'', h0_encrypted, X0)
    buf_neg = belt_block_neg(b'', bytes(buf[0:16]))
    buf[16:32] = buf_neg
    h1_encrypted = belt_block_encrypt(X1, bytes(buf[16:48]))
    h1_result = belt_block_xor(b'', h1_encrypted, X1)
    
    return s_result, h0_result + h1_result 
def belt_hash(data: bytes, hash_len: int = 32) -> bytes:
    """
    STB 34.101.31 (belt): хэширование данных
    data - входные данные для хэширования
    hash_len - длина хэша (1-32 байта)
    Возвращает: хэш указанной длины
    """
    if hash_len < 1 or hash_len > 32:
        raise ValueError("hash_len должен быть между 1 и 32")
    ls = bytearray(32)
    h = bytearray(bytes([
        0xB1, 0x94, 0xBA, 0xC8, 0x0A, 0x08, 0xF5, 0x3B,
        0x36, 0x6D, 0x00, 0x8E, 0x58, 0x4A, 0x5D, 0xE4,
        0x85, 0x04, 0xFA, 0x9D, 0x1B, 0xB6, 0xC7, 0xAC,
        0x25, 0x2E, 0x72, 0xC2, 0x02, 0xFD, 0xCE, 0x0D
    ]))
    block = bytearray(32)
    filled = 0
    count = len(data)
    pos = 0
    total_bits = count * 8
    ls[0:8] = struct.pack('<Q', total_bits)
    while count > 0:
        if filled > 0:
            to_copy = min(32 - filled, count)
            block[filled:filled + to_copy] = data[pos:pos + to_copy]
            filled += to_copy
            pos += to_copy
            count -= to_copy
            
            if filled == 32:
                s_part = ls[16:32]
                s_part, h = belt_compr2(bytes(s_part), bytes(h), bytes(block))
                ls[16:32] = s_part
                filled = 0
        else:
            if count >= 32:
                s_part = ls[16:32]
                s_part, h = belt_compr2(bytes(s_part), bytes(h), data[pos:pos + 32])
                ls[16:32] = s_part
                pos += 32
                count -= 32
            else:
                block[:count] = data[pos:pos + count]
                filled = count
                count = 0
    s_backup = ls[16:32][:]
    h_backup = h[:]
    if filled > 0:
        block[filled:32] = b'\x00' * (32 - filled)
        s_part = ls[16:32]
        s_part, h_backup = belt_compr2(bytes(s_part), bytes(h_backup), bytes(block))
        ls[16:32] = s_part
    h_backup = belt_compr(bytes(h_backup), bytes(ls))
    ls[16:32] = s_backup
    return bytes(h_backup[:hash_len])
def belt_block_with_theta(data, theta):
    """
    belt-block шифрование с использованием theta как ключа
    """
    if len(data) != 16:
        raise ValueError("belt-block работает с блоками по 16 байт")
    if len(theta) < 32:
        key = theta + b'\x00' * (32 - len(theta))
    else:
        key = theta[:32]
    return belt_block_encrypt(data, key)

if __name__ == "__main__":
    # Для дополнительной точности можно использовать ресурс https://hashing.tools/belt,заранее указав передаваемые параметры!
    belt_block_X_bytes = bytes.fromhex('B194BAC80A08F53B366D008E584A5DE4')
    belt_block_K_bytes = bytes.fromhex('E9DEE72C8F0C0FA62DDB49F46F73964706075316ED247A3739CBA38303A98BF6')
    belt_block_Y_bytes=bytes.fromhex('69CCA1C93557C9E3D66BC3E0FA88FA6E')
    result_belt_block = belt_block_encrypt(belt_block_X_bytes, belt_block_K_bytes)
    
    print(f"Результат тестирования функции belt-block = {result_belt_block.hex().upper()}")
    
    if(result_belt_block==belt_block_Y_bytes):
        print("Тест belt_block совпал с ожидаемым результатом!")
    else:
        print("Тест belt_block не совпал с ожидаемым результатом!")
    belt_hash_X_bytes=[
        'B194BAC80A08F53B366D008E58',
        'B194BAC80A08F53B366D008E584A5DE48504FA9D1BB6C7AC252E72C202FDCE0D',
        'B194BAC80A08F53B366D008E584A5DE48504FA9D1BB6C7AC252E72C202FDCE0D5BE3D61217B96181FE6786AD716B890B'
    ]
    belt_hash_Y_bytes=[
        'ABEF9725D4C5A83597A367D14494CC2542F20F659DDFECC961A3EC550CBA8C75',
        '749E4C3653AECE5E48DB4761227742EB6DBE13F4A80F7BEFF1A9CF8D10EE7786',
        '9D02EE446FB6A29FE5C982D4B13AF9D3E90861BC4CEF27CF306BFB0B174A154A'
    ]
    result_belt_hash=[(belt_hash(bytes.fromhex(i))).hex().upper() for i in belt_hash_X_bytes]
    if(result_belt_hash==belt_hash_Y_bytes):
        print('Тест belt_hash совпал с ожидаемым результатом!')
    else:
        print('Тест belt_hash не совпал с ожидаемым результатом!')
    