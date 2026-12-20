import datetime
import jwt

JWT_SECRET = "rahasia-super-aman-unuja-2026"

# 1. Token Valid (berlaku 24 jam)
valid_payload = {
    "user_id": 1,
    "username": "mahasiswa_unuja",
    "exp": datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=24)
}
valid_token = jwt.encode(valid_payload, JWT_SECRET, algorithm="HS256")

# 2. Token Kedaluwarsa (sudah expired 1 jam yang lalu)
expired_payload = {
    "user_id": 1,
    "username": "mahasiswa_unuja",
    "exp": datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=1)
}
expired_token = jwt.encode(expired_payload, JWT_SECRET, algorithm="HS256")

print("=== TOKEN VALID ===")
print(valid_token)
print("\n=== TOKEN EXPIRED (KEDALUWARSA) ===")
print(expired_token)