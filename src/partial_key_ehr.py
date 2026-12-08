from pathlib import Path
import csv
import hashlib
import io
import math
import random
import secrets
import time



def xor_bytes(data: bytes, key: bytes) -> bytes:
    """Combine/uncombine bytes using XOR."""
    return bytes(d ^ k for d, k in zip(data, key))


def encrypt_dataset_partial_keys(raw_bytes: bytes):
    """Encrypts CSV bytes and splits the master key into Cloud & Doctor partial keys."""
    start_time = time.perf_counter()

    sha512_hash = hashlib.sha512(raw_bytes).hexdigest()
    master_key = secrets.token_bytes(len(raw_bytes))
    encrypted_bytes = xor_bytes(raw_bytes, master_key)

    cloud_partial_key = secrets.token_bytes(len(raw_bytes))
    doctor_partial_key = xor_bytes(master_key, cloud_partial_key)

    elapsed_ms = (time.perf_counter() - start_time) * 1000
    return encrypted_bytes, cloud_partial_key, doctor_partial_key, sha512_hash, elapsed_ms


def decrypt_dataset_partial_keys(
    encrypted_bytes: bytes, cloud_key: bytes, doctor_key: bytes, expected_hash: str
):
    """Reconstructs key from partial shares, verifies integrity, and decrypts."""
    start_time = time.perf_counter()

    reconstructed_key = xor_bytes(cloud_key, doctor_key)
    decrypted_bytes = xor_bytes(encrypted_bytes, reconstructed_key)

    actual_hash = hashlib.sha512(decrypted_bytes).hexdigest()
    if actual_hash != expected_hash:
        raise ValueError("SECURITY ALERT: Cloud EHR data integrity check failed!")

    elapsed_ms = (time.perf_counter() - start_time) * 1000
    return decrypted_bytes, elapsed_ms


def parse_and_scale_csv(decrypted_bytes: bytes):
    """Parses decrypted CSV in memory and standardizes numeric features."""
    text_stream = io.StringIO(decrypted_bytes.decode("utf-8"))
    reader = csv.reader(text_stream)
    headers = next(reader)
    target_idx = headers.index("target") if "target" in headers else len(headers) - 1

    X, y = [], []
    for row in reader:
        if not row:
            continue
        features = [float(val) for i, val in enumerate(row) if i != target_idx]
        X.append(features)
        y.append(int(float(row[target_idx])))

    # Standardize features (zero mean, unit variance)
    n_samples, n_features = len(X), len(X[0])
    for j in range(n_features):
        col = [X[i][j] for i in range(n_samples)]
        mean = sum(col) / n_samples
        std = math.sqrt(sum((v - mean) ** 2 for v in col) / n_samples) or 1.0
        for i in range(n_samples):
            X[i][j] = (X[i][j] - mean) / std

    return X, y


def train_and_evaluate_logistic_regression(X, y, epochs=300, lr=0.1):
    """Pure-Python Logistic Regression trained on in-memory decrypted records."""
    combined = list(zip(X, y))
    random.Random(42).shuffle(combined)
    split = int(len(combined) * 0.75)
    train_data, test_data = combined[:split], combined[split:]

    n_features = len(X[0])
    weights = [0.0] * n_features
    bias = 0.0

    # Gradient descent training
    for _ in range(epochs):
        grad_w = [0.0] * n_features
        grad_b = 0.0
        for xi, yi in train_data:
            z = sum(w * x for w, x in zip(weights, xi)) + bias
            pred = 1.0 / (1.0 + math.exp(-max(-500, min(500, z))))
            err = pred - yi
            for j in range(n_features):
                grad_w[j] += err * xi[j]
            grad_b += err
        m = len(train_data)
        weights = [w - lr * (gw / m) for w, gw in zip(weights, grad_w)]
        bias -= lr * (grad_b / m)

    # Evaluate accuracy on unseen test patients
    correct = 0
    for xi, yi in test_data:
        z = sum(w * x for w, x in zip(weights, xi)) + bias
        pred_label = 1 if (1.0 / (1.0 + math.exp(-max(-500, min(500, z))))) >= 0.5 else 0
        if pred_label == yi:
            correct += 1

    return correct / len(test_data)

# 1. Load dataset and encode categorical features
# Automatically locate Data/heart.csv one folder above this script
if __name__ == "__main__":
    BASE_DIR = Path(__file__).resolve().parent.parent
    DATA_PATH = BASE_DIR / "Data" / "heart.csv"
    with open(DATA_PATH, "rb") as f:
        raw_csv_bytes = f.read()

    # 1. Encrypt & split keys
    ciphertext, cloud_key, doctor_key, original_hash, enc_ms = (
        encrypt_dataset_partial_keys(raw_csv_bytes)
    )
    unauthorized_view = xor_bytes(ciphertext[:60], cloud_key[:60])

    # 2. Decrypt in memory using both partial keys + SHA-512 check
    decrypted_bytes, dec_ms = decrypt_dataset_partial_keys(
        ciphertext, cloud_key, doctor_key, original_hash
    )

    # 3. Train ML model directly on in-memory decrypted records
    X, y = parse_and_scale_csv(decrypted_bytes)
    acc = train_and_evaluate_logistic_regression(X, y)

    print("=== PDHSMICK Proof-of-Concept Benchmark (Data/heart.csv) ===")
    print(f"Total Patient Records  : {len(X)} rows ({len(raw_csv_bytes):,} bytes)")
    print(f"Encryption + Key Split : {enc_ms:.2f} ms")
    print(f"Key Merge + Decryption : {dec_ms:.2f} ms")
    print(f"Cloud Key Only Preview : {unauthorized_view[:28]} (Scrambled)")
    print("SHA-512 Integrity      : Verified (Match)")
    print(f"In-Memory ML Accuracy  : {acc:.2%}")
