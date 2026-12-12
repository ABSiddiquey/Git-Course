import os
import pickle
import numpy as np
import pandas as pd

from sklearn.preprocessing import StandardScaler, LabelEncoder


def load_and_partition(num_clients=8, alpha=0.5, seed=42):
    """
    Load UNSW-NB15 dataset, preprocess it, and create
    Non-IID federated learning partitions using Dirichlet distribution.

    Parameters:
        num_clients (int): Number of federated clients/gateways.
        alpha (float): Dirichlet concentration parameter.
        seed (int): Random seed for reproducibility.
    """

    np.random.seed(seed)

    # =====================================================
    # Load datasets
    # =====================================================
    train_df = pd.read_csv("data/UNSW_NB15_training-set.csv")
    test_df = pd.read_csv("data/UNSW_NB15_testing-set.csv")

    # =====================================================
    # Remove non-predictive columns
    # =====================================================
    drop_cols = ["id", "label"]

    train_df = train_df.drop(
        columns=[col for col in drop_cols if col in train_df.columns]
    )

    test_df = test_df.drop(
        columns=[col for col in drop_cols if col in test_df.columns]
    )

    # =====================================================
    # Encode target labels (attack categories)
    # =====================================================
    label_encoder = LabelEncoder()

    y_train = label_encoder.fit_transform(
        train_df["attack_cat"].astype(str)
    )

    y_test = label_encoder.transform(
        test_df["attack_cat"].astype(str)
    )

    num_classes = len(label_encoder.classes_)

    # =====================================================
    # Separate features and target
    # =====================================================
    X_train_raw = train_df.drop(columns=["attack_cat"])
    X_test_raw = test_df.drop(columns=["attack_cat"])

    # =====================================================
    # One-hot encode categorical features
    # =====================================================
    combined = pd.concat([X_train_raw, X_test_raw], axis=0)

    combined = pd.get_dummies(
        combined,
        columns=["proto", "service", "state"],
        drop_first=True
    )

    X_train_encoded = combined.iloc[:len(X_train_raw)]
    X_test_encoded = combined.iloc[len(X_train_raw):]

    X_train_encoded = X_train_encoded.values.astype(np.float32)
    X_test_encoded = X_test_encoded.values.astype(np.float32)

    # =====================================================
    # Normalize features
    # =====================================================
    scaler = StandardScaler()

    X_train = scaler.fit_transform(X_train_encoded).astype(np.float32)
    X_test = scaler.transform(X_test_encoded).astype(np.float32)

    # =====================================================
    # Create Non-IID partitions using Dirichlet distribution
    # =====================================================
    client_indices = [[] for _ in range(num_clients)]

    for class_id in range(num_classes):

        class_indices = np.where(y_train == class_id)[0]
        np.random.shuffle(class_indices)

        proportions = np.random.dirichlet(
            np.repeat(alpha, num_clients)
        )

        split_points = (
            np.cumsum(proportions) * len(class_indices)
        ).astype(int)[:-1]

        class_splits = np.split(class_indices, split_points)

        for client_id, split in enumerate(class_splits):
            client_indices[client_id].extend(split.tolist())

    # =====================================================
    # Build client datasets
    # =====================================================
    partitions = []

    for client_id in range(num_clients):

        indices = np.array(client_indices[client_id])
        np.random.shuffle(indices)

        partitions.append(
            (X_train[indices], y_train[indices])
        )

        print(
            f"Gateway {client_id}: "
            f"{len(indices)} network flows"
        )

    # =====================================================
    # Save processed federated dataset
    # =====================================================
    os.makedirs("data/processed", exist_ok=True)

    output = {
        "partitions": partitions,
        "X_test": X_test,
        "y_test": y_test,
        "num_features": X_train.shape[1],
        "num_classes": num_classes,
        "classes": list(label_encoder.classes_),
    }

    with open("data/processed/fl_data.pkl", "wb") as file:
        pickle.dump(output, file)

    print(
        f"\nSaved {num_clients} Non-IID partitions "
        f"({X_train.shape[1]} features, "
        f"{num_classes} classes)."
    )


if __name__ == "__main__":
    load_and_partition()