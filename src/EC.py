from EC_Point import Point
from typing import Tuple
import random
import os
from Jac_point import JacobianPoint
from Belt import belt_hash,belt_block_with_theta
class EllipticCurve:
    """Рабочая эллиптическая кривая для лабораторной работы"""
    
    # # Тестовые параметры (NIST P-256) Параметры в BigEndian
    # DEFAULT_P = "0xFFFFFFFF00000001000000000000000000000000FFFFFFFFFFFFFFFFFFFFFFFF"
    # DEFAULT_A = "0xFFFFFFFF00000001000000000000000000000000FFFFFFFFFFFFFFFFFFFFFFFC"
    # DEFAULT_B = "0x5AC635D8AA3A93E7B3EBBD55769886BC651D06B0CC53B0F63BCE3C3E27D2604B"
    # DEFAULT_Q = "0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551"
    # Тестовые параметры (СТБ 34.101.45) Параметры в LittleEndian
    DEFAULT_P = "0x43FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF"
    DEFAULT_A = "0x40FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF"
    DEFAULT_B = "0xF1039CD66B7D2EB253928B976950F54CBEFBD8E4AB3AC1D2EDA8F315156CCE77"
    DEFAULT_Q = "0x07663D2699BF5A7EFC4DFB0DD68E5CD9FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF"
    def __init__(self, p=None, a=None, b=None, q=None, endian='little'):
        if endian == 'big':
            self.p = p if p is not None else int(self.DEFAULT_P,16)
            self.a = a if a is not None else int(self.DEFAULT_A,16)
            self.b = b if b is not None else int(self.DEFAULT_B,16)
            self.q = q if q is not None else int(self.DEFAULT_Q,16)
        elif endian == 'little':
            self.p = p if p is not None else int(self.convert_hex_endian(self.DEFAULT_P),16)
            self.a = a if a is not None else int(self.convert_hex_endian(self.DEFAULT_A),16)
            self.b = b if b is not None else int(self.convert_hex_endian(self.DEFAULT_B),16)
            self.q = q if q is not None else int(self.convert_hex_endian(self.DEFAULT_Q),16)
        else:
            raise ValueError('Ошибка в передаче порядка байт')
        discriminant = (4 * pow(self.a, 3, self.p) + 27 * pow(self.b, 2, self.p)) % self.p
        if(discriminant==0):
            raise ValueError('Дискриминат кривой равен нулю-задание кривой ошибочно!')
        self.endian = endian
        # self.G = self.compute_base_point()
    @classmethod
    def convert_hex_endian(self,hex_str):
        """
        Конвертирует hex-строку между BE и LE
        self:кривая
        hex_str: строка в формате '0x...' или '...'
        """
        if hex_str.startswith('0x'):
            hex_str = hex_str[2:]
        if len(hex_str) % 2 != 0:
            hex_str = '0' + hex_str
        bytes_data = bytes.fromhex(hex_str)
        return '0x' + bytes_data[::-1].hex()
    
    def compute_base_point(self):
        """Вычисление корректной базовой точки"""
        legendre = pow(self.b, (self.p - 1) // 2, self.p)
        if legendre != 1:
            raise ValueError("b не является квадратичным вычетом")
        # Вычисляем yG = b^((p+1)/4) mod p
        exponent = (self.p + 1) // 4
        yG = pow(self.b, exponent, self.p)
        return Point(0, yG)
    
    def is_on_curve(self, point):
        """Проверка принадлежности точки кривой"""
        if point.is_infinity():
            return True
        left = pow(point.y, 2, self.p)
        right = (pow(point.x, 3, self.p) + self.a * point.x + self.b) % self.p
        return left == right
    
    def add_points(self, P1, P2):
        """Сложение точек"""
        if P1.is_infinity():
            return P2
        if P2.is_infinity():
            return P1
        if(self.is_on_curve(P1)!=True or self.is_on_curve(P2)!=True):
            raise ValueError('Одна из точек не принадлежит кривой!') 
        x1, y1 = P1.x, P1.y
        x2, y2 = P2.x, P2.y
        
        if x1 == x2:
            if y1 == y2:
                return self.point_double(P1)
            else:
                return Point.infinity()
        else:
            s = ((y2 - y1) * pow(x2 - x1, -1, self.p)) % self.p
            x3 = (s * s - x1 - x2) % self.p
            y3 = (s * (x1 - x3) - y1) % self.p
            return Point(x3, y3)
    
    def point_double(self, P):
        """Удвоение точки"""
        if P.is_infinity():
            return Point.infinity()
        if(self.is_on_curve(P)!=True):
            raise ValueError('Точка не принадлежит кривой!') 
        x, y = P.x, P.y
        
        if y == 0:
            return Point.infinity()
        
        s = ((3 * x * x + self.a) * pow(2 * y, -1, self.p)) % self.p
        x3 = (s * s - 2 * x) % self.p
        y3 = (s * (x - x3) - y) % self.p
        return Point(x3, y3)
    
    
    def neg_point(self, P):
        """Отрицание точки"""
        if(self.is_on_curve(P)!=True):
            raise ValueError('Точка не принадлежит кривой!') 
        if P.is_infinity():
            return Point.infinity()
        return Point(P.x, (-P.y) % self.p)

    #Генерация ключевой пары
    def generate_key_pair(self) -> Tuple[int, Point]:
        """
        Генерация ключевой пары согласно СТБ 34.101.45, п. 6.2.2
        
        Возвращает:
            (d, Q) - закрытый ключ и открытый ключ (точка на кривой)
        """
        d = random.randint(1, self.q - 1)
        P=self.compute_base_point()
        Q = self.multiply_binary_left_to_right(d,P)
        if(self.is_on_curve(Q)):
            print(self.is_on_curve(Q))
            return d, Q
        else:
            print('Ошибка в генерации ключа!')
        return None,Point(None,None)
    def check_public_key(self,keys):
        """
        Проверка публичного ключа
        Args:
            keys:набор ключей
        Возвращает:
            True/False
        """
        Q=keys[1]
        if not (0 <= Q.x < self.p and 0 <= Q.y < self.p):
            return False
        left = pow(Q.y, 2, self.p)
        right = (pow(Q.x, 3, self.p) + self.a * Q.x + self.b) % self.p
        return left==right

    #Методы  вычисления кратной точки

    # Бинарный метод слева направо
    def multiply_binary_left_to_right(self, k, P:Point):
        """
        Бинарный метод слева направо
        
        Args:
            k: скаляр (целое число)
            P: точка на кривой
            
        Returns:
            k*P - результат умножения
        """
        if k == 0 or P.is_infinity():
            return Point.infinity()
        
        if k < 0:
            return self.multiply_binary_left_to_right(-k, self.neg_point(P))
        k_bits = bin(k)[2:]
        
        Q = Point.infinity()
        
        for bit in k_bits:
            Q = self.point_double(Q)
            if bit == '1':
                Q = self.add_points(Q, P)
        
        return Q
    # Бинарный метод справа налево
    def multiply_binary_right_to_left(self, k, P:Point):
        """
        Бинарный метод справа налево
        
        Args:
            k: скаляр (целое число)
            P: точка на кривой
            
        Returns:
            k*P - результат умножения
        """
        if k == 0 or P.is_infinity():
            return Point.infinity()
        
        if k < 0:
            return self.multiply_binary_right_to_left(-k, self.neg_point(P))
        
        Q = Point.infinity()
        R = P
        
        while k > 0:
            if k & 1:  # если младший бит = 1
                Q = self.add_points(Q, R)
            R = self.point_double(R)
            k >>= 1  # сдвиг вправо
        
        return Q
    # Умножение Naf
    def multiply_NAF(self,d,P:Point):
        """
        Умножение Naf
        
        Args:
            k: скаляр (целое число)
            P: точка на кривой
            
        Returns:
            k*P - результат умножения
        """
        if d == 0 or P.is_infinity():
            return Point.infinity()
        naf=[]
        while d>0:
            if d&1:
                dig=2-(d%4)
                d-=dig
                naf.append(dig)
            else:
                naf.append(0)
            d//=2
        Q = Point.infinity()
        for digit in reversed(naf):
            Q = self.point_double(Q)
            if digit == 1:
                Q = self.add_points(Q, P)
            elif digit == -1:
                Q = self.add_points(Q, self.neg_point(P))
        
        return Q
    # Оконный метод умножения точки на скаляр
    def multiply_window_method(self,d, P, w=4):
        """
        Оконный метод умножения точки на скаляр
        
        Args:
            k: скаляр
            P: точка на кривой
            curve: объект эллиптической кривой
            w: размер окна (2, 3, 4, ...)
            
        Returns:
            k*P - результат умножения
        """
        if d == 0 or P.is_infinity():
            return Point.infinity()
        if d < 0:
            return self.multiply_window_method(-d, self.neg_point(P), w)
        precomputed=[]
        # 1P
        precomputed.append(P)
        
        # 2P
        P2 = (P)
        precomputed.append(P2)
        current = P
        for i in range(2, 1 << w):
            current = self.add_points(current, P)
            precomputed.append(current)
        
        # Преобразуем k в систему счисления с основанием 2^w
        digits = []
        temp = d
        base = 1 << w  # 2^w
        
        while temp > 0:
            digits.append(temp % base)
            temp //= base
        
        # Если digits пуст, значит k = 0
        if not digits:
            return Point.infinity()
        
        # Инициализируем результат самой старшей цифрой
        result = precomputed[digits[-1]] if digits[-1] != 0 else Point.infinity()
        
        # Обрабатываем остальные цифры от старших к младшим
        for i in range(len(digits) - 2, -1, -1):
            # w удвоений
            for _ in range(w):
                result = self.point_double(result)
            
            # Добавляем точку, соответствующую текущей цифре
            if digits[i] != 0:
                result = self.add_points(result, precomputed[digits[i]])
        
        return result
    def multiply_sliding_window_perfect(self, k, P, w=4):
            """
            Метод умножения точки на скаляр со скользящим окном
            Args:
                k: скаляр
                P: точка на кривой
                curve: объект эллиптической кривой
                w: размер окна (2, 3, 4, ...)
                
            Returns:
                k*P - результат умножения
            """
            if k == 0 or P.is_infinity():
                return Point.infinity()
            
            if k < 0:
                return self.multiply_sliding_window_perfect(-k, self.neg_point(P), w)
            
            # Предвычисление
            precomputed = {}
            precomputed[1] = P
            P2 = self.point_double(P)
            
            current = P
            for i in range(1, 1 << (w - 1)):
                current = self.add_points(current, P2)
                odd_value = 2 * i + 1
                precomputed[odd_value] = current
            
            k_bits = bin(k)[2:]
            n = len(k_bits)
            Q = Point.infinity()
            
            i = 0
            while i < n:
                if k_bits[i] == '0':
                    Q = self.point_double(Q)
                    i += 1
                else:
                    j = i
                    while j < min(n - 1, i + w - 1) and k_bits[j + 1] == '1':
                        j += 1
                    
                    window_val = int(k_bits[i:j + 1], 2)
                    window_len = j - i + 1
                    for _ in range(window_len):
                        Q = self.point_double(Q)
                    if window_val in precomputed:
                        Q = self.add_points(Q, precomputed[window_val])
                    else:
                        temp = self.multiply_binary_left_to_right(window_val, P)
                        Q = self.add_points(Q, temp)
                    
                    i = j + 1
            
            return Q
    # Умножение с использование аддитивной цепочки
    def additive_chain_multiple(self,k,P):
        """
        Вычисление кратной точки с помощью аддитивной цепочки
        Args:
                k: скаляр
                P: точка на кривой
            Returns:
                k*P - результат умножения
        """
        chain=self.generate_additive_chain(k)
        if not chain or chain[0] != 1:
            raise ValueError("Аддитивная цепочка должна начинаться с 1")
        points = {1: P}
        for i in range(1, len(chain)):
            a_i = chain[i]
            found = False
            for j in range(i):
                a_j = chain[j]
                a_k = a_i - a_j
                
                if a_k in points:
                    points[a_i] = self.add_points(points[a_j], points[a_k])
                    found = True
                    break
            
            if not found:
                for j in range(i):
                    a_j = chain[j]
                    if 2 * a_j == a_i:
                        points[a_i] = self.point_double(points[a_j])
                        found = True
                        break
            
            if not found:
                raise ValueError(f"Не удалось найти представление для a_{i} = {a_i}")
        
        return points[chain[-1]]
    # Умножение с использованием якобиановых координат
    def jacobian_double(self, P):
        """
        Удвоение точки в якобиановых координатах
        """
        if P.is_infinity():
            return P
        
        X1, Y1, Z1 = P.X, P.Y, P.Z
        p = self.p
        
        if Y1 == 0:
            return JacobianPoint(1, 1, 0, self)
        
        # Упрощенные формулы для удвоения
        XX = (X1 * X1) % p
        YY = (Y1 * Y1) % p
        YYYY = (YY * YY) % p
        ZZ = (Z1 * Z1) % p
        
        # M = 3*XX + a*ZZ²
        M = (3 * XX + self.a * ZZ * ZZ) % p
        
        # X3 = M² - 2*S
        S = (4 * X1 * YY) % p
        X3 = (M * M - 2 * S) % p
        
        # Y3 = M*(S - X3) - 8*YYYY
        Y3 = (M * (S - X3) - 8 * YYYY) % p
        
        # Z3 = 2*Y1*Z1
        Z3 = (2 * Y1 * Z1) % p
        
        return JacobianPoint(X3, Y3, Z3, self)
    def jacobian_add(self, P, Q):
        """
        Сложение двух точек в якобиановых координатах
        """
        if P.is_infinity():
            return Q
        if Q.is_infinity():
            return P
        
        X1, Y1, Z1 = P.X, P.Y, P.Z
        X2, Y2, Z2 = Q.X, Q.Y, Q.Z
        p = self.p
        
        Z1Z1 = (Z1 * Z1) % p
        Z2Z2 = (Z2 * Z2) % p
        U1 = (X1 * Z2Z2) % p
        U2 = (X2 * Z1Z1) % p
        S1 = (Y1 * Z2 * Z2Z2) % p
        S2 = (Y2 * Z1 * Z1Z1) % p
        
        if U1 == U2:
            if S1 == S2:
                return self.jacobian_double(P)
            else:
                return JacobianPoint(1, 1, 0, self)
        
        H = (U2 - U1) % p
        I = (4 * H * H) % p
        J = (H * I) % p
        r = (2 * (S2 - S1)) % p
        V = (U1 * I) % p
        
        X3 = (r * r - J - 2 * V) % p
        Y3 = (r * (V - X3) - 2 * S1 * J) % p
        Z3 = ((Z1 + Z2) * (Z1 + Z2) - Z1Z1 - Z2Z2) % p
        Z3 = (Z3 * H) % p
        
        return JacobianPoint(X3, Y3, Z3, self)
    def scalar_multiply_jacobian(self, k, point):
        """
        Умножение точки на скаляр в якобиановых координатах
        Использует алгоритм double-and-add
        """
        if k == 0 or point.is_infinity():
            return JacobianPoint(1, 1, 0, self)
        
        # Конвертируем точку в якобиановы координаты
        P_jac = JacobianPoint.from_affine(point, self)
        result = JacobianPoint(1, 1, 0, self)  # Бесконечно удаленная
        
        # Обрабатываем биты скаляра
        while k > 0:
            if k & 1:
                result = self.jacobian_add(result, P_jac)
            P_jac = self.jacobian_double(P_jac)
            k >>= 1
        
        return result
    
    #Методы  проверки параметров ЭК
    def check_self_parametrs(self, seed_hex='5E38010000000000'):
        """
        Алгоритма проверки параметров эллиптической кривой с поддержкой разных порядков байт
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
        l = 128
        condition_2_1 = l in [128, 192, 256]
        p_condition = 2**(2*l - 1) < self.p < 2**(2*l)
        q_condition = 2**(2*l - 1) < self.q < 2**(2*l)
        condition_2_2 = p_condition and q_condition
        condition_2_3_p = _is_prime(self.p)
        condition_2_3_q = _is_prime(self.q)
        condition_2_3 = condition_2_3_p and condition_2_3_q
        condition_2_4 = (self.p % 4 == 3)
        condition_2_5 = (self.p != self.q)
        condition_2_6 = True
        for m in range(1, 51):
            if pow(self.p, m, self.q) == 1:
                condition_2_6 = False
                break
        
        # Если нарушено любое условие из шага 2
        step2_conditions = [condition_2_1, condition_2_2, condition_2_3, condition_2_4, condition_2_5, condition_2_6]
        if not all(step2_conditions):
            print("Нарушены условия 2 шага")
            return False        
        print("Все условия шага 2 выполнены")
        print("ШАГ 3: Формирование t")
        t = self.format_number(self.p, 2*l, self.endian) + self.format_number(self.a, 2*l, self.endian)
        print("ШАГ 4: Вычисление B и B с чертой")
        seed_clean = seed_hex.replace('0x', '').replace(' ', '')
        seed_bytes = bytes.fromhex(seed_clean)
        
        # Если порядок байт big-endian, преобразуем seed соответствующим образом
        if self.endian == 'big':
            seed_int = int.from_bytes(seed_bytes, 'big')
            seed_bytes = seed_int.to_bytes(8, 'big')
        else:  # little-endian
            seed_int = int.from_bytes(seed_bytes, 'little')
            seed_bytes = seed_int.to_bytes(8, 'little')
        input1 = t + seed_bytes
        hash1 = belt_hash(input1)
        seed_plus_1_int = (seed_int + 1) % (2**64)
        if self.endian == 'big':
            seed_plus_1 = seed_plus_1_int.to_bytes(8, 'big')
        else:
            seed_plus_1 = seed_plus_1_int.to_bytes(8, 'little')
        
        input2 = t + seed_plus_1
        hash2 = belt_hash(input2)
        B_bytes = hash1 + hash2
        B_bar = int.from_bytes(B_bytes, self.endian)
        B_bar_mod_p = B_bar % self.p
        print("ШАГ 5: Проверка условий")
        condition_5_1 = (0 < self.a < self.p) and (0 < self.b < self.p)
        condition_5_2 = (self.b % self.p == B_bar_mod_p)
        discriminant = (4 * pow(self.a, 3, self.p) + 27 * pow(self.b, 2, self.p)) % self.p
        condition_5_3 = (discriminant != 0)
        legendre_symbol = pow(self.b, (self.p - 1) // 2, self.p)
        condition_5_4 = (legendre_symbol == 1)
        # Условие 5.5: G = (0, b^((p+1)/4) mod p)
        expected_y = pow(self.b, (self.p + 1) // 4, self.p)
        condition_5_5 = (self.G.x == 0 and self.G.y == expected_y)
        qG = self.multiply_binary_left_to_right(self.q, self.G)
        condition_5_6 = qG.is_infinity()
        step5_conditions = [condition_5_1, condition_5_2, condition_5_3, condition_5_4, condition_5_5, condition_5_6]
        if not all(step5_conditions):
            print("Нарушены условия шага 5!")
            return False        
        print("Все проверки выполнены")
        return True
    
    @staticmethod
    #Форматирование числа в байтовую строку заданной битовой длины с учетом порядка байт
    def format_number(num, bit_length, endian='little'):
        """Форматирование числа в байтовую строку заданной битовой длины с учетом порядка байт"""
        byte_length = (bit_length + 7) // 8
        if num.bit_length() > bit_length:
            raise ValueError(f"Число {hex(num)} не помещается в {bit_length} бит")
        result = num.to_bytes(byte_length, endian)
        return result
    def format_number_teta(self, num, bit_length, endian='little'):
        """Форматирование числа в байтовую строку"""
        byte_length = (bit_length + 7) // 8
        return num.to_bytes(byte_length, endian)
    # Алгоритм генерации одноразового личного ключа
    def generate_ephemeral_private_key(self, d, t=None, n=2, oid_numbers=None):
            """
            Алгоритм генерации одноразового личного ключа
            
            Параметры:
            d - личный ключ (integer)
            t - произвольные данные (bytes)
            n - параметр (2)(l/64)
            oid_numbers - числа OID [d1, d2, ..., dn]
            
            Возвращает:
            k - одноразовый личный ключ
            """
            q = self.q
            if t is None:
                t = os.urandom(32)
            l = 128
            if oid_numbers is None:
                oid_numbers = [1, 2, 112, 0, 2, 0, 34, 101, 31, 81]
            
            OID_h = self.encode_oid(oid_numbers)
            d_bytes = self.format_number_teta(d, 2*l, self.endian)
            theta_input = OID_h + d_bytes + t
            theta = belt_hash(theta_input)
            block_size = 16 
            total_blocks_needed = n * block_size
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
            for i in range(1, 3):
                s = r[0]
                belt_result = belt_block_with_theta(s, theta)
                if self.endian == 'little':
                    i_128 = i.to_bytes(16, 'little')
                else:
                    i_128 = i.to_bytes(16, 'big')
                r_n = r[n-1]
                r_n_minus_1 = bytes(a ^ b ^ c for a, b, c in zip(belt_result, r_n, i_128))
                r[n-2] = r_n_minus_1
                r[n-1] = s
            k_bytes = b''.join(r)
            if self.endian == 'little':
                k_int = int.from_bytes(k_bytes, 'little')
            else:
                k_int = int.from_bytes(k_bytes, 'big')
            
            k = (k_int % (q - 1)) + 1
            if not (1 <= k <= q - 1):
                raise ValueError(f"k вне диапазона: 1 ≤ {k} ≤ {q-1}")
            
            print(f"\nОдноразовый личный ключ сгенерирован: {hex(k)}")
            return k
    # Алгоритм генерации ЭЦП
    def generate_ecdsa_signature(self,d, M,oid_numbers=None):
        """
        Алгоритм выработки электронной цифровой подписи
        
        Параметры:
        d - личный ключ (integer)
        M - сообщение (bytes)
        curve - объект эллиптической кривой
        oid_numbers - числа OID [d1, d2, ...] (опционально)
        
        Возвращает:
        S - подпись (bytes): S0 ‖ S1
        """
        q = self.q
        l = 128
        H = belt_hash(M)
        k = random.randint(1, q - 1)
        R = self.multiply_binary_left_to_right(k, self.G)
        if oid_numbers is None:
            oid_numbers = [1, 2, 112, 0, 2, 0, 34, 101, 31, 81]
        OID_h = self.encode_oid(oid_numbers)
        R_bytes = self.format_number(R.x, 2*l, self.endian) + self.format_number(R.y, 2*l, self.endian)
        s0_input = OID_h + R_bytes + H
        s0_hash = belt_hash(s0_input)
        s0_byte_length = (l + 7) // 8
        S0 = s0_hash[:s0_byte_length]
        H_bar = int.from_bytes(H, self.endian)
        S0_bar = int.from_bytes(S0, self.endian)
        term1 = (k - H_bar) % q
        term2 = (S0_bar + (1 << l)) % q
        term3 = (term2 * d) % q
        s1_value = (term1 - term3) % q
        S1 = self.format_number(s1_value, 2*l, self.endian)
        S = S0 + S1
        print(f"\nЭЦП ВЫРАБОТАНА УСПЕШНО")
        return S
    # Алгоритм проверки ЭЦП
    def verify_ecdsa_signature(self,Q, M, S, oid_numbers=None):
        """
        Алгоритм проверки электронной цифровой подписи
        
        Параметры:
        Q - открытый ключ (Point)
        M - сообщение (bytes)
        S - подпись (bytes): S0 ‖ S1
        curve - объект эллиптической кривой
        oid_numbers - числа OID [d1, d2, ...]
        
        Возвращает:
        bool - True если подпись верна, False иначе
        """
        q = self.q
        l = 128
        expected_bit_length = 3 * l
        actual_bit_length = len(S) * 8
        if actual_bit_length != expected_bit_length:
            return False
        s0_byte_length = (l + 7) // 8
        s1_byte_length = (2*l + 7) // 8
        S0 = S[:s0_byte_length]
        S1 = S[s0_byte_length:s0_byte_length + s1_byte_length]
        S1_bar = int.from_bytes(S1, self.endian)
        if S1_bar >= q:
            return False
        H = belt_hash(M)
        H_bar = int.from_bytes(H, self.endian)
        S0_bar = int.from_bytes(S0, self.endian)
        term1 = (S1_bar + H_bar) % q
        term2 = (S0_bar + (1 << l)) % q
        term1_G = self.multiply_binary_left_to_right(term1, self.G)
        term2_Q = self.multiply_binary_left_to_right(term2, Q)
        R = self.add_points(term1_G, term2_Q)
        if R.is_infinity():
            return False
        if oid_numbers is None:
            oid_numbers = [1, 2, 112, 0, 2, 0, 34, 101, 31, 81]
        OID_h = self.encode_oid(oid_numbers)
        R_bytes = self.format_number(R.x, 2*l, self.endian) + self.format_number(R.y, 2*l, self.endian)
        t_input = OID_h + R_bytes + H
        t_hash = belt_hash(t_input)
        t = t_hash[:s0_byte_length]
        if S0 != t:
            return False
        print(f"\nПодпись верна")
        return True
    # Создание аддитивной цепочки и цепочки Бауэра(Только при реализации одного из методов,я понял что цепочки Бауэра так никому не оказались нужны)
    @staticmethod
    def brauer_chain(d, base=2):

        """
        Генерация цепочки Брауэра для числа k
        
        Цепочка Брауэра - последовательность чисел, где каждый элемент
        является суммой двух предыдущих, используется для эффективного
        вычисления степеней.
        
        Args:
            k: целевое число
            base: основание системы счисления (обычно 2^w)
            
        Returns:
            Список чисел цепочки Брауэра
        """
        if d == 0:
            return [0]
        if d == 1:
            return [1]
        digits = []
        temp = d
        while temp > 0:
            digits.append(temp % base)
            temp //= base
        def build_chain(current_k):
            if current_k < base:
                return list(range(1, current_k + 1))
            k_prime = current_k // base
            prime_chain = build_chain(k_prime)
            result_chain = prime_chain.copy()
            multiple = k_prime
            for _ in range(base.bit_length() - 1):
                multiple *= 2
                if multiple <= current_k:
                    result_chain.append(multiple)
            if current_k not in result_chain:
                result_chain.append(current_k)
            
            return result_chain
        
        return sorted(build_chain(d))
    def shamir_trick(self,d, P, e, Q):
        """
        Детальная реализация трюка Шамира с проверками
        """
        if P is None or Q is None:
            raise ValueError("Точки P и Q не могут быть None")
        if P.is_infinity():
            return self.multiply_binary_left_to_right(e, Q)
        if Q.is_infinity():
            return self.multiply_binary_left_to_right(d, P)
        R = self.add_points(P, Q)
        U = Point.infinity()
        d_bits = d.bit_length() if d > 0 else 1
        e_bits = e.bit_length() if e > 0 else 1
        l = max(d_bits, e_bits)
        print(f"Вычисление трюка Шамира: {d}*P + {e}*Q")
        print(f"Битовая длина: d={d_bits}, e={e_bits}, max={l}")
        for i in range(l - 1, -1, -1):
            U = self.point_double(U)
            di = (d >> i) & 1
            ei = (e >> i) & 1
            bit_info = f"Бит {i}: d[{i}]={di}, e[{i}]={ei}"
            if di and ei:
                U = self.add_points(U, R)
            elif di:
                U = self.add_points(U, P)
            elif ei:
                U = self.add_points(U, Q)
            else:
                print(f"{bit_info} -> U = 2*U")
        
        return U
    @staticmethod
    def generate_additive_chain(k):
        """
        Генерация аддитивной цепочки для числа k
        Возвращает список [a0, a1, ..., an] где a0=1, an=k
        """
        if k == 1:
            return [1]
        chain = [1]
        current = 1
        
        while current < k:
            if 2 * current <= k:
                chain.append(2 * current)
                current *= 2
            else:
                diff = k - current
                for elem in reversed(chain):
                    if elem <= diff:
                        chain.append(current + elem)
                        current += elem
                        break
        
        return chain
    #Кодирование OID согласно ГОСТ 34.973(примечание из СТБ 34.101.45)
    def encode_oid(self, oid_numbers):
        """
        Кодирование OID согласно ГОСТ 34.973
        
        Параметры:
        oid_numbers - список чисел идентификатора [d1, d2, ..., dn]
        Возвращает:
        bytes - закодированный OID
        """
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
        encoded_numbers.extend(self.encode_single_oid_number(first_number))
        for number in remaining_numbers:
            encoded_numbers.extend(self.encode_single_oid_number(number))
        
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
        
        OID_D = b'\x06' + L + V
        
        return OID_D
    def encode_single_oid_number(self, number):
            """
            Кодирование одного числа OID
            """
            if number == 0:
                return [0]
            
            # Разбиваем число на байты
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

if __name__=='__main__':
    # ec1=EllipticCurve(None,None,None,None)
    # result_jac = ec1.scalar_multiply_jacobian(ec1.q, ec1.G)
    # print(f"q = {hex(ec1.q)}")
    # print(f"Результат q * G: {result_jac}")
    # print(f"Является бесконечно удаленной: {result_jac.is_infinity()}")
    # keys=(ec1.generate_key_pair())
    # ephernal_key=ec1.generate_ephemeral_private_key(keys[0])
    # print(ephernal_key)
    # signature=ec1.generate_ecdsa_signature(keys[0],b'Aga,Ugu,Ich kuesste deine Schwester!')
    # print(signature.hex())
    # print(ec1.verify_ecdsa_signature(keys[1],b'Aga,Ugu,Ich kuesste deine Schwester!',signature))
    # P = ec1.G
    # Q = ec1.multiply_binary_left_to_right(2, P)
    # d = 13
    # e = 7
    
    # #Шамир
    # result_shamir = ec1.shamir_trick(d, P, e, Q)
    # result_normal = ec1.add_points(ec1.multiply_binary_left_to_right(d, P), ec1.multiply_binary_left_to_right(e, Q))
    # print(f"Результат трюка Шамира: {result_shamir}")
    # print(f"Обычный результат: {result_normal}")
    # if(result_normal==result_shamir):
    #     print('Результаты совпали!')
    # else:
    #     print('Результаты не совпали!')
    print((11 + 1) / 4)
    ec2=EllipticCurve(11,8,10)
    res=ec2.multiply_binary_left_to_right(7,Point(2,1))
    print(res)