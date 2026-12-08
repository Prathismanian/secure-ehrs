import numpy as np
from sklearn.datasets import make_classification
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

# 1. Create sample patient records (age, blood pressure, cholesterol, etc.)
X, y = make_classification(
    n_samples=400, n_features=6, n_informative=4, random_state=42
)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42
)

# 2. Split training data into TWO separate hospitals (raw data stays private!)
hospital_A_X, hospital_B_X = np.array_split(X_train, 2)
hospital_A_y, hospital_B_y = np.array_split(y_train, 2)

# 3. Each hospital trains its own local ML model independently
model_A = LogisticRegression().fit(hospital_A_X, hospital_A_y)
model_B = LogisticRegression().fit(hospital_B_X, hospital_B_y)

# 4. Federated Averaging (FedAvg): Central server averages ONLY the learned weights
global_model = LogisticRegression()
global_model.fit(
    X_train[:10], y_train[:10]
)  # Initialize model structure
global_model.coef_ = (model_A.coef_ + model_B.coef_) / 2
global_model.intercept_ = (model_A.intercept_ + model_B.intercept_) / 2

# 5. Compare accuracy on unseen test patients
print(
    f"Hospital A Alone Accuracy : {accuracy_score(y_test, model_A.predict(X_test)):.2%}"
)
print(
    f"Hospital B Alone Accuracy : {accuracy_score(y_test, model_B.predict(X_test)):.2%}"
)
print(
    f"Federated Global Accuracy : {accuracy_score(y_test, global_model.predict(X_test)):.2%}"
)
