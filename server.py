import socket
import random

HOST = '127.0.0.1'
PORT1 = 5000   # Client1 (gönderici)
PORT2 = 6000   # Client2 (alıcı/denetleyici)

# Hata enjekte fonksiyonları
def bit_flip_text(text: str) -> str:
    bits = ''.join(format(ord(c), '08b') for c in text)
    if not bits: return text
    idx = random.randint(0, len(bits) - 1)
    flipped = '1' if bits[idx] == '0' else '0'
    bits = bits[:idx] + flipped + bits[idx + 1:]
    return ''.join(chr(int(bits[i:i + 8], 2)) for i in range(0, len(bits), 8))

def char_substitution(text: str) -> str:
    if not text: return text
    idx = random.randint(0, len(text) - 1)
    new_char = chr(random.randint(32, 126))
    return text[:idx] + new_char + text[idx + 1:]

def char_deletion(text: str) -> str:
    if not text: return text
    idx = random.randint(0, len(text) - 1)
    return text[:idx] + text[idx + 1:]

def char_insertion(text: str) -> str:
    idx = random.randint(0, len(text))
    new_char = chr(random.randint(32, 126))
    return text[:idx] + new_char + text[idx:]

def char_swapping(text: str) -> str:
    if len(text) < 2: return text
    idx = random.randint(0, len(text) - 2)
    return text[:idx] + text[idx + 1] + text[idx] + text[idx + 2:]

def multiple_bit_flips(text: str, k: int = 3) -> str:
    bits = ''.join(format(ord(c), '08b') for c in text)
    if not bits: return text
    idxs = random.sample(range(len(bits)), k=min(k, len(bits)))
    bits_list = list(bits)
    for i in idxs:
        bits_list[i] = '1' if bits_list[i] == '0' else '0'
    bits = ''.join(bits_list)
    return ''.join(chr(int(bits[i:i + 8], 2)) for i in range(0, len(bits), 8))

def burst_error(text: str, length: int = 5) -> str:
    if not text: return text
    start = random.randint(0, len(text) - 1)
    end = min(len(text), start + length)
    corrupted = ''.join(chr(random.randint(32, 126)) for _ in range(end - start))
    return text[:start] + corrupted + text[end:]

# Ana akış
def main():
    # Client1 bağlantısı
    server1 = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server1.bind((HOST, PORT1))
    server1.listen(1)
    print("Client1 bağlantısı bekleniyor...")
    conn1, addr1 = server1.accept()
    print(f"Client1 bağlandı: {addr1}")

    packet = conn1.recv(4096).decode()
    print(f"Server: Paket alındı: {packet}")
    conn1.close()
    server1.close()

    # Paket parçalama
    try:
        data, method, control = packet.split("|", 2)
    except ValueError:
        print("Server: Paket formatı hatalı, iletim iptal.")
        return

    # Hata yöntemi seçimi
    error_method = input("Hata yöntemi (NONE|BITFLIP|SUBSTITUTION|DELETION|INSERTION|SWAP|MULTIFLIP|BURST): ").strip().upper()
    if error_method == "BITFLIP":
        corrupted_data = bit_flip_text(data)
    elif error_method == "SUBSTITUTION":
        corrupted_data = char_substitution(data)
    elif error_method == "DELETION":
        corrupted_data = char_deletion(data)
    elif error_method == "INSERTION":
        corrupted_data = char_insertion(data)
    elif error_method == "SWAP":
        corrupted_data = char_swapping(data)
    elif error_method == "MULTIFLIP":
        corrupted_data = multiple_bit_flips(data, k=5)
    elif error_method == "BURST":
        corrupted_data = burst_error(data, length=5)
    else:
        corrupted_data = data  # NONE veya bilinmeyen

    corrupted_packet = f"{corrupted_data}|{method}|{control}"
    print(f"Server: Bozulmuş paket: {corrupted_packet}")

    # Client2 bağlantısı
    server2 = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server2.bind((HOST, PORT2))
    server2.listen(1)
    print("Server: Client2 bağlantısı bekleniyor...")
    conn2, addr2 = server2.accept()
    print(f"Client2 bağlandı: {addr2}")

    conn2.send(corrupted_packet.encode())
    print("Server: Paket Client2'ye gönderildi.")
    conn2.close()
    server2.close()

if __name__ == "__main__":
    main()
