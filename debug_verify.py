from input import hash_password, verify_password
import hashlib

h = hash_password('password')
print('stored repr:', repr(h))
print('verify_password:', verify_password(h, 'password'))
algo, rounds_s, salt_hex, hash_hex = h.split('$')
rounds = int(rounds_s)
salt = bytes.fromhex(salt_hex)
expected = bytes.fromhex(hash_hex)

dk = hashlib.pbkdf2_hmac('sha256', b'password', salt, rounds)
print('expected_len', len(expected), 'dk_len', len(dk))
print('compare_digest', hashlib.compare_digest(dk, expected))
print('expected.hex()==dk.hex()', expected.hex() == dk.hex())
print('expected.hex()[:64]=', expected.hex()[:64])
print('dk.hex()[:64]=', dk.hex()[:64])
