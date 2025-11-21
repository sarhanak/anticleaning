
def get_val(c):
    if '0' <= c <= '9':
        return int(c)
    return ord(c) - ord('A') + 10

def get_char(v):
    if 0 <= v <= 9:
        return str(v)
    return chr(v - 10 + ord('A'))

gstin = "29ABCDE1234F2Z5"
chars = gstin[:14]
expected_check = gstin[14]
print(f"Testing {gstin}, expected check: {expected_check}")

def test_algo(factor_even, factor_odd, use_qr_sum):
    total = 0
    for i, c in enumerate(chars):
        val = get_val(c)
        factor = factor_even if i % 2 == 0 else factor_odd
        product = val * factor
        
        if use_qr_sum:
            term = (product // 36) + (product % 36)
        else:
            term = product
            
        total += term
        
    rem = total % 36
    check_val = (36 - rem) % 36
    check_char = get_char(check_val)
    return check_char

print("Trying (1, 2) with QR sum:", test_algo(1, 2, True))
print("Trying (2, 1) with QR sum:", test_algo(2, 1, True))
print("Trying (1, 2) without QR sum:", test_algo(1, 2, False))
print("Trying (2, 1) without QR sum:", test_algo(2, 1, False))

