\# Privacy-Preserving Clinical Risk Pipeline (Split-Key SHA-512 + Leak-Free ML)

A GDPR-inspired, privacy-by-design Machine Learning pipeline demonstrating \*\*dual-authorization cryptographic data governance\*\*, \*\*automated PII redaction\*\*, and \*\*leak-free clinical modeling\*\* on Electronic Health Record (EHR) data.

\## Why This is important (Healthcare \& Regulated AI)

In real clinical environments (e.g., EU/German hospital Trusted Research Environments), Data Scientists and Annotators cannot access raw patient identifiers. Furthermore, uncurated clinical exports often contain duplicate records that cause severe train/test data leakage.

\## Architecture \& Security Workflow

1\. \*\*Zero-Trust Split-Key Gate:\*\* Requires simultaneous authorization from two independent parties (`Hospital Key` + `Ethics Board Key`), verified via \*\*SHA-512 cryptographic hashing\*\*.

2\. \*\*Role-Based Column Governance:\*\* Dynamically strips direct PII (`patient\_id`, `patient\_name`) by matching `SHA-512(role:column)` against approved policy hashes.

3\. \*\*Data Hygiene \& Deduplication:\*\* Identifies and removes 723 duplicate patient entries (`1,025 -> 302` unique records) \*before\* splitting to prevent model memorization.

4\. \*\*Interpretable Clinical Modeling:\*\* Trains a depth-constrained Random Forest classifier and ranks validated cardiovascular risk drivers.

\## Key Results (Validated on Unique Patient Cohort)

\* \*\*PII Exposure:\*\* 0% (All identifiers stripped prior to ML ingestion)

\* \*\*ROC-AUC:\*\* `0.853` | \*\*Accuracy:\*\* `77.05%` (Leak-free baseline)

\* \*\*Top Clinical Risk Drivers:\*\*

&#x20; 1. `cp` (Chest Pain Type): `18.3%`

&#x20; 2. `thalach` (Max Heart Rate): `13.5%`

&#x20; 3. `ca` (Major Vessels Colored): `11.3%`

&#x20; 4. `thal` (Thalassemia Defect): `10.1%`

&#x20; 5. `oldpeak` (ST Depression): `9.8%`


\## Reading Log

My research papers on electronic Health Records data security and privacy-preserving using machine learning techniques.

## How It All Connects: End-to-End Clinical Data Security
This repository explores how modern cryptographic and privacy-preserving techniques protect Electronic Health Records (EHRs) across their entire lifecycle—from hospital intake to distributed AI based training:

```mermaid
flowchart TD
    A[Patient EHR Intake] -->|Paper 01: Salted SHA-512| B(Pseudonymized ID & Integrity Hash)
    B -->|Paper 03: Partial-Key Encryption| C[(Distributed Cloud Storage)]
    C -->|Cloud Key + Doctor Key| D{Authorized In-Memory Access}
    D -->|Single Hospital Training| E[In-Memory Clinical ML: 80.54%]
    D -->|Multi-Hospital Collaboration| F[Paper 02: Federated Learning FedAvg]
    F --> G[Global Heart Disease Model: 78.60%]
```
### Lifecycle Breakdown
1. **Identity & Integrity at Intake (Paper 01):** Patient identifiers are pseudonymized using salted **SHA-512** (`01_sha512_patient_hash.py`) so records can be linked across visits without exposing raw patient IDs.
2. **Zero-Trust Cloud Storage & In-Memory ML (Paper 03):** Clinical records are encrypted and protected by **split partial keys** (`03_partial_key_ehr.py`). Neither the cloud provider nor a single practitioner can unlock the data alone—records are decrypted strictly in RAM after SHA-512 tamper verification (**5.26 ms** encrypt / **4.96 ms** decrypt / **80.54%** accuracy).
3. **Cross-Hospital AI Without Sharing Raw Data (Paper 02):** When multiple hospitals collaborate to improve diagnostics, **Federated Learning** (`02_federated_kaggle_heart.py`) averages only learned model weights—improving accuracy from **78.21%** (local) to **78.60%** (global) while raw patient records stay behind hospital firewalls.

| # | Paper Title | Key Concepts | Summary | Hands-On Code & Benchmark |
| :--- | :--- | :--- | :--- | :--- |
| 01 | An Efficient CH-Based Authentication and Authorization for Secure EHR Using DF-BCrypt and Hashed Access Structure | Authentication, SHA-512 Hash Tree, Elliptic Curve Cryptography | [Notes](./journals/ch-df-bcrypt-ehr.md) | [`01_sha512_patient_hash.py`](./src/01_sha512_patient_hash.py) — Salted SHA-512 patient ID pseudonymization |
| 02 | Federated Learning for Smart Healthcare: A Survey | Federated Learning, Healthcare AI, Data Privacy | [Notes](./journals/federated-learning-healthcare.md) | [`federated_kaggle_heart.py`](./src/federated_kaggle_heart.py) — FedAvg on `heart.csv` (**78.60%** global vs. 78.21% local) |
| 03 | PDHSMICK: Partial Key-Based Secure EHRs with Distributed Cloud (MI-CRYSTALS-Kyber) | Post-Quantum Cryptography, Partial Key Sharing, Distributed Cloud | [Notes](./journals/pdhsmick-kyber-ehr.md) | [`partial_key_ehr.py`](./src/partial_key_ehr.py) — PoC on `heart.csv` (**5.26 ms** encrypt, **4.96 ms** decrypt, **80.54%** in-memory ML) |

## How to Run Locally (Windows PowerShell)

1. **Clone the repository:**
   ```powershell
   git clone https://github.com/prathismanian/secure-ehrs.git
   cd secure-ehrs
   ```

2. **Run the zero-dependency security & ML scripts (Python 3.10+ standard library only):**
   ```powershell
   python src/01_sha512_patient_hash.py
   python src/partial_key_ehr.py
   ```

3. **Run the Federated Learning simulations (requires `numpy`, `pandas`, `scikit-learn`):**
   ```powershell
   pip install -r requirements.txt
   python src/federated_learning_demo.py
   python src/federated_kaggle_heart.py
   ```





