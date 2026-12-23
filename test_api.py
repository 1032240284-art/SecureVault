
from io import BytesIO

from backend.app import app


def run_api_tests():

    client = app.test_client()

    original_content = (
        b"This is a confidential SecureVault API test."
    )

    password = "SecureVault@Test123"

    print("\n1. Testing backend health...")

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json["status"] == "healthy"

    print("PASS: Backend is healthy.")

    print("\n2. Testing file encryption...")

    response = client.post(
        "/api/encrypt",
        data={
            "password": password,
            "file": (
                BytesIO(original_content),
                "sample.txt"
            )
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 200, response.json

    encrypted_result = response.json

    print("PASS: File encrypted.")

    print("\n3. Testing encrypted file download...")

    encrypted_download = client.get(
        encrypted_result["download_url"]
    )

    assert encrypted_download.status_code == 200

    encrypted_content = encrypted_download.data

    assert encrypted_content != original_content

    print("PASS: Encrypted file downloaded.")

    print("\n4. Testing file decryption...")

    response = client.post(
        "/api/decrypt",
        data={
            "password": password,
            "file": (
                BytesIO(encrypted_content),
                "sample.txt.svault"
            )
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 200, response.json

    decrypted_result = response.json

    print("PASS: File decrypted.")

    print("\n5. Testing restored file...")

    restored_download = client.get(
        decrypted_result["download_url"]
    )

    assert restored_download.status_code == 200
    assert restored_download.data == original_content

    print("PASS: Original content restored.")

    print("\n6. Testing incorrect password...")

    response = client.post(
        "/api/decrypt",
        data={
            "password": "WrongPassword123",
            "file": (
                BytesIO(encrypted_content),
                "sample.txt.svault"
            )
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 400

    print("PASS: Incorrect password rejected.")

    print("\n7. Testing activity history...")

    response = client.get("/api/history")

    assert response.status_code == 200

    history = response.json["history"]

    assert len(history) >= 3

    print("PASS: Activity history recorded.")

    print("\n================================")
    print("ALL BACKEND API TESTS PASSED!")
    print("================================")


if __name__ == "__main__":
    run_api_tests()
