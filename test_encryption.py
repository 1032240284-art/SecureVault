
import tempfile
from pathlib import Path

from backend.encryption import encrypt_file, decrypt_file


def run_tests():

    with tempfile.TemporaryDirectory() as temp:

        folder = Path(temp)

        original = folder / "sample.txt"
        encrypted = folder / "sample.txt.svault"
        decrypted = folder / "restored.txt"
        wrong_output = folder / "wrong.txt"
        tampered = folder / "tampered.svault"
        tampered_output = folder / "tampered_restored.txt"

        password = "SecureVault@123"

        # Create sample file
        original.write_text(
            "This is my confidential SecureVault test file.",
            encoding="utf-8"
        )

        print("\n1. Testing encryption...")

        encrypt_file(original, encrypted, password)

        assert encrypted.exists()
        assert encrypted.read_bytes() != original.read_bytes()

        print("   PASS: File encrypted successfully.")

        print("\n2. Testing correct password...")

        decrypt_file(encrypted, decrypted, password)

        assert decrypted.read_bytes() == original.read_bytes()

        print("   PASS: File decrypted successfully.")

        print("\n3. Testing incorrect password...")

        try:
            decrypt_file(
                encrypted,
                wrong_output,
                "WrongPassword123"
            )
            raise AssertionError("Wrong password was accepted.")

        except ValueError:
            print("   PASS: Incorrect password rejected.")

        print("\n4. Testing file tampering...")

        damaged_data = bytearray(encrypted.read_bytes())
        damaged_data[-1] ^= 1

        tampered.write_bytes(damaged_data)

        try:
            decrypt_file(
                tampered,
                tampered_output,
                password
            )
            raise AssertionError("Modified file was accepted.")

        except ValueError:
            print("   PASS: Modified file rejected.")

        print("\n================================")
        print("ALL ENCRYPTION TESTS PASSED!")
        print("================================")


if __name__ == "__main__":
    run_tests()
