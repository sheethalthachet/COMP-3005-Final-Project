# Sidharth Sajan (101338800)
# Kishaan: please use hash_password() in registration.

# Password hashing, so real passwords are never stored.
import getpass
import hashlib
import hmac
import secrets

ITERATIONS = 600000  # slows down guessing


# Creates the stored hash.
def hash_password(password, salt=None, iterations=ITERATIONS):
    salt = salt or secrets.token_hex(16)  # makes each hash unique
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), iterations).hex()
    return f"pbkdf2_sha256:{iterations}:{salt}:{digest}"


# Checks a typed password.
def verify_password(password, stored):
    try:
        _, iterations, salt, _ = stored.split(":")
        expected = hash_password(password, salt, int(iterations))
    except ValueError:
        return False  # badly formatted hash
    return hmac.compare_digest(expected.encode(), stored.encode())


# "python app/auth.py" prints a hash for sample data.
if __name__ == "__main__":
    print(hash_password(getpass.getpass("Password to hash: ")))
