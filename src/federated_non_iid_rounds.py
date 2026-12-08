"""Journal 2: Multi-Round FedAvg on Non-IID (Age-Skewed) Hospital Silos.

Simulates a realistic clinical scenario where Hospital A treats older patients
and Hospital B treats younger patients. Demonstrates how iterative Federated
Averaging overcomes demographic bias where standalone local models fail.
"""

from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import SGDClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

# 1. Load dataset cleanly from any working directory
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "Data" / "heart.csv"

df = pd.read_csv(DATA_PATH).drop_duplicates().reset_index(drop=True)
target_col = "target" if "target" in df.columns else df.columns[-1]

X = pd.get_dummies(df.drop(columns=[target_col]), drop_first=True)
y = df[target_col].values
classes = np.unique(y)

# 2. Hold out a balanced, unseen test set representing the general population
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42, stratify=y
)

# 3. Create a Non-IID (Demographic Skew) split across two hospitals
# Hospital A: Older patients (age >= 55) | Hospital B: Younger patients (age < 55)
age_col = "age" if "age" in X_train.columns else "Age"
older_mask = X_train[age_col] >= 55

hosp_A_X_raw, hosp_A_y = X_train[older_mask], y_train[older_mask]
hosp_B_X_raw, hosp_B_y = X_train[~older_mask], y_train[~older_mask]

# 4. Local Feature Scaling inside each hospital silo
scaler_A = StandardScaler().fit(hosp_A_X_raw)
hosp_A_X = scaler_A.transform(hosp_A_X_raw)

scaler_B = StandardScaler().fit(hosp_B_X_raw)
hosp_B_X = scaler_B.transform(hosp_B_X_raw)

# 5. Federated Normalization (Pool mean & variance without sharing raw records)
n_A, n_B = len(hosp_A_X), len(hosp_B_X)
total_samples = n_A + n_B

global_scaler = StandardScaler()
global_scaler.mean_ = (
    n_A * scaler_A.mean_ + n_B * scaler_B.mean_
) / total_samples
global_scaler.var_ = (
    n_A * (scaler_A.var_ + (scaler_A.mean_ - global_scaler.mean_) ** 2)
    + n_B * (scaler_B.var_ + (scaler_B.mean_ - global_scaler.mean_) ** 2)
) / total_samples
global_scaler.scale_ = np.sqrt(global_scaler.var_)

# In multi-round FedAvg, hospitals normalize local batches using the shared
# global scale so gradient updates live in the exact same coordinate space
hosp_A_X_aligned = global_scaler.transform(hosp_A_X_raw)
hosp_B_X_aligned = global_scaler.transform(hosp_B_X_raw)
X_test_federated = global_scaler.transform(X_test)

# 6. Train Standalone Local Baselines (on each hospital's own skewed data)
local_A = SGDClassifier(loss="log_loss", max_iter=1000, random_state=42).fit(
    hosp_A_X, hosp_A_y
)
local_B = SGDClassifier(loss="log_loss", max_iter=1000, random_state=42).fit(
    hosp_B_X, hosp_B_y
)

# 7. Initialize Global Model on the central server (zero raw data required)
n_features = X_train.shape[1]
global_model = SGDClassifier(loss="log_loss", random_state=42)
global_model.classes_ = classes
global_model.coef_ = np.zeros((1, n_features))
global_model.intercept_ = np.zeros(1)

# 8. Multi-Round Federated Averaging (FedAvg)
rounds = 15
for _ in range(rounds):
  # Broadcast current global weights to both hospitals
  client_A = SGDClassifier(
      loss="log_loss", learning_rate="constant", eta0=0.01, random_state=42
  )
  client_B = SGDClassifier(
      loss="log_loss", learning_rate="constant", eta0=0.01, random_state=42
  )

  for client in (client_A, client_B):
    client.classes_ = classes
    client.coef_ = global_model.coef_.copy()
    client.intercept_ = global_model.intercept_.copy()

  # Each hospital performs a local gradient step on its private patients
  client_A.partial_fit(hosp_A_X_aligned, hosp_A_y)
  client_B.partial_fit(hosp_B_X_aligned, hosp_B_y)

  # Server aggregates weights proportionally by hospital sample size
  global_model.coef_ = (
      n_A * client_A.coef_ + n_B * client_B.coef_
  ) / total_samples
  global_model.intercept_ = (
      n_A * client_A.intercept_ + n_B * client_B.intercept_
  ) / total_samples

# 9. Print Comparative Clinical Results
print(f"Loaded {len(df)} unique patient records (Target: '{target_col}')")
print(
    f"Hospital A (Age >= 55): {n_A} patients | Hospital B (Age < 55): {n_B}"
    " patients"
)
print("-" * 62)
print(
    "Hospital A Alone Accuracy (Biased) :"
    f" {accuracy_score(y_test, local_A.predict(scaler_A.transform(X_test))):.2%}"
)
print(
    "Hospital B Alone Accuracy (Biased) :"
    f" {accuracy_score(y_test, local_B.predict(scaler_B.transform(X_test))):.2%}"
)
print(
    f"Federated Global Accuracy ({rounds} Rounds):"
    f" {accuracy_score(y_test, global_model.predict(X_test_federated)):.2%}"
)
