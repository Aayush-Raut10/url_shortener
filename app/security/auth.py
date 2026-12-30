from pwdlib import PasswordHash


def get_password_hash(plain_password: str) ->str:
    return PasswordHash.recommended().hash(plain_password)


def verify_password(plain_password: str, hashed_password):
    return PasswordHash.recommended().verify(plain_password, hashed_password)
