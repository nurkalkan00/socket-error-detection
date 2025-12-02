import socket

# Kontrol bilgisi üretimi
def to_bits(text: str) -> str:
    return ''.join(format(ord(c), '08b') for c in text)

def parity_bit(bits: str, parity_type: str = "even") -> str:
    ones = bits.count('1')
    if parity_type == "even": return '0' if ones % 2 == 0 else '1'
    else: return '1' if ones % 2 == 0 else '0'

def parity2d(text: str, row_len: int = 8, parity_type: str = "even") -> str:
    bits = to_bits(text)
    pad_len = (-len(bits)) % row_len
    if pad_len: bits += '0' * pad_len
    rows = [bits[i:i + row_len] for i in range(0, len(bits), row_len)]
    row_par = ''.join(parity_bit(r, parity_type) for r in rows)
    col_par = ''.join(parity_bit(''.join(r[j] for r in rows), parity_type) for j in range(row_len))
    return f"{row_par}:{col_par}"

def crc16_ccitt(data: bytes, poly: int = 0x1021, init: int = 0xFFFF) -> int:
    crc = init
    for b in data:
        crc ^= (b << 8)
        for _ in range(8):
            if crc & 0x8000: crc = ((crc << 1) & 0xFFFF) ^ poly
            else: crc = (crc << 1) & 0xFFFF
    return crc

def crc16_text(text: str) -> str:
    val = crc16_ccitt(text.encode('utf-8'))
    return format(val, '04X')

def hamming74_encode_nibble(nib_bits: str) -> str:
    a, b, c, d = map(int, nib_bits)
    p1 = (a ^ b ^ d) & 1
    p2 = (a ^ c ^ d) & 1
    p4 = (b ^ c ^ d) & 1
    return f"{p1}{p2}{a}{p4}{b}{c}{d}"

def hamming74_control(text: str) -> str:
    bits = to_bits(text)
    chunks = [bits[i:i + 4] for i in range(0, len(bits), 4)]
    if len(chunks[-1]) < 4: chunks[-1] += '0' * (4 - len(chunks[-1]))
    return ''.join(hamming74_encode_nibble(ch) for ch in chunks)

def ip_checksum(text: str) -> str:
    data = text.encode('utf-8')
    if len(data) % 2 == 1: data += b'\x00'
    s = 0
    for i in range(0, len(data), 2):
        w = (data[i] << 8) + data[i + 1]
        s += w
        s = (s & 0xFFFF) + (s >> 16)
    checksum = ~s & 0xFFFF
    return format(checksum, '04X')

def recompute_control(data: str, method: str) -> str:
    m = method.upper()
    if m == "PARITY": return parity_bit(to_bits(data), "even")
    elif m == "PARITY2D": return parity2d(data, row_len=8, parity_type="even")
    elif m == "CRC16": return crc16_text(data)
    elif m == "HAMMING74": return hamming74_control(data)
    elif m == "CHECKSUM": return ip_checksum(data)
    else: return ""

# Alım ve karşılaştırma
def main():
    HOST = '127.0.0.1'
    PORT = 6000
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.connect((HOST, PORT))
    packet = client.recv(65536).decode()
    client.close()

    try:
        data, method, incoming_control = packet.split("|", 3)
    except ValueError:
        print("Packet format error.")
        return

    computed = recompute_control(data, method)
    print(f"Received Data : {data}")
    print(f"Method : {method}")
    print(f"Sent Check Bits : {incoming_control}")
    print(f"Computed Check Bits : {computed}")
    print("Status : DATA CORRECT" if incoming_control == computed else "Status : DATA CORRUPTED")

if __name__ == "__main__":
    main()
