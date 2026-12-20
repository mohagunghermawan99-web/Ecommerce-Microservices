import jwt
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

# Secret key harus sama antara generator token, service_pesanan, dan service_pembayaran
JWT_SECRET = "rahasia-super-aman-unuja-2026"
JWT_ALGORITHM = "HS256"

class SimpleUser:
    def __init__(self, user_id):
        self.id = user_id
        self.is_authenticated = True

class CustomJWTAuthentication(BaseAuthentication):
    def authenticate_header(self, request):
        # Baris ini memaksa DRF mengembalikan 401 Unauthorized (bukan 403)
        return "Bearer realm='api'"

    def authenticate(self, request):
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            raise AuthenticationFailed("Token JWT tidak ditemukan")

        token = auth_header.split(" ")[1]
        try:
            # Otomatis memverifikasi signature dan klaim 'exp' (kedaluwarsa)
            payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
            return (SimpleUser(payload.get("user_id")), token)
        except jwt.ExpiredSignatureError:
            raise AuthenticationFailed("Token JWT sudah kedaluwarsa (expired)")
        except jwt.InvalidTokenError:
            raise AuthenticationFailed("Tanda tangan token JWT tidak valid")