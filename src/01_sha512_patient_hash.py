import hashlib
import secrets

def pseudonymize_patient_id(patient_id: str, salt: str) -> str:
    # Combine the secret salt and patient ID before hashing
    salted_input = f"{salt}:{patient_id}".encode("utf-8")
    return hashlib.sha512(salted_input).hexdigest()

if __name__ == "__main__":
    # Generate a 16-byte random salt (in production, store this securely in a vault)
    hospital_salt = secrets.token_hex(16)
    sample_ids = ["PAT-1001", "PAT-1002", "PAT-1001"]  # Notice duplicate ID to test consistency

    print(f"Hospital Secret Salt: {hospital_salt}\n")
    for pid in sample_ids:
        hashed_id = pseudonymize_patient_id(pid, hospital_salt)
        print(f"Raw ID: {pid} -> Pseudonymized: {hashed_id[:24]}... (128 chars total)")
