# Sidharth Sajan (101338800)
# Next: Kishaan uses hash_password() in registration, and everyone uses it to make DML.sql passwords.

# Password hashing. Only the hash is saved in the database, never the real password.
import getpass
import hashlib
import hmac
import secrets

ITERATIONS = 600000  # repeats the hashing so passwords are slow to guess


# Turns a password into the text stored in password_hash.
def hash_password(password, salt=None, iterations=ITERATIONS):
    salt = salt or secrets.token_hex(16)  # random value so equal passwords look different
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), iterations).hex()
    return f"pbkdf2_sha256:{iterations}:{salt}:{digest}"


# Checks a typed password against a stored hash.
def verify_password(password, stored):
    try:
        _, iterations, salt, _ = stored.split(":")
        expected = hash_password(password, salt, int(iterations))
    except ValueError:
        return False  # stored value is not in our format
    return hmac.compare_digest(expected.encode(), stored.encode())


# Run "python app/auth.py" to get a hash for a sample user.
if __name__ == "__main__":
    print(hash_password(getpass.getpass("Password to hash: ")))
