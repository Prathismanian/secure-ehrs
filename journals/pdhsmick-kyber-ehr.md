# Paper 03: PDHSMICK — Partial Key-Based Secure EHRs with Distributed Cloud Applying MI-CRYSTALS-Kyber

- **Authors:** Prathima Subramanian, R. Durga (2023)
- **Journal:** Computer Software and Media Applications (Vol. 6, Issue 1)
- **Key Concepts:** Post-Quantum Cryptography, Partial Key Sharing, Distributed Cloud Storage, Integrity Verification

## 1. Problem Statement
Cloud-based Electronic Health Record (EHR) systems face single points of failure, high retrieval latency, and long-term risks from future quantum computers ("Harvest Now, Decrypt Later"). If a central server or single encryption key is compromised, sensitive patient histories are exposed.

## 2. Proposed Architecture (PDHSMICK)
- **Post-Quantum Encryption (CRYSTALS-Kyber):** Uses lattice-based cryptography to protect medical records against both classical and quantum attacks.
- **Partial Key Sharing & Mimetic Interpolation (MI):** Splits decryption keys across authorized parties (e.g., cloud storage and practitioner) so no single entity can unlock patient records alone.
- **Distributed Cloud Storage:** Distributes encrypted EHR fragments across multiple cloud nodes to eliminate single points of failure.

## 3. Hands-On Proof-of-Concept Benchmark (`src/partial_key_ehr.py`)
To connect this framework to clinical data science, I implemented a zero-dependency proof-of-concept simulation on `Data/heart.csv` (1,025 patient records / 38,114 bytes):
- **At-Rest Security:** Patient records are encrypted and protected by split partial keys (`cloud_key` + `doctor_key`); testing `cloud_key` alone yields unreadable scrambled bytes.
- **Performance:** Encryption + key splitting took **5.26 ms**; key reconstruction + decryption took **4.96 ms**.
- **Integrity Verification:** SHA-512 hash verification confirmed zero tampering before loading data.
- **Zero-Disk-Exposure ML:** Decrypted records were parsed strictly in RAM (never written unencrypted to disk) to train a Logistic Regression model achieving **80.54% accuracy**.

*(Note: This script simulates PDHSMICK's partial-key access control and SHA-512 integrity workflow rather than full lattice-based Kyber key exchange.)*
