


import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset
from sklearn.metrics import f1_score

class IoTIntrusionMLP(nn.Module):
    def __init__(self, num_features, num_classes):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(num_features, 128),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(128, 64),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(64, num_classes),
        )

    def forward(self, x):
        return self.net(x)

def get_model_size_bytes(model):
    return sum(p.numel() * p.element_size() for p in model.parameters())

def train_local(model, X, y, epochs=2, batch_size=256, lr=1e-3, device="cpu", poison=False, normal_class_idx=0):
    model.to(device)
    model.train()
    y_mod = y.copy()

    # Label-flipping poisoning attack: compromised gateway disguises attacks as Normal traffic
    if poison:
        y_mod[:] = normal_class_idx

    loader = DataLoader(
        TensorDataset(torch.tensor(X), torch.tensor(y_mod, dtype=torch.long)),
        batch_size=batch_size,
        shuffle=True,
    )
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)
    criterion = nn.CrossEntropyLoss()

    for _ in range(epochs):
        for bx, by in loader:
            bx, by = bx.to(device), by.to(device)
            optimizer.zero_grad()
            loss = criterion(model(bx), by)
            loss.backward()
            optimizer.step()

def evaluate_global(model, X_test, y_test, device="cpu"):
    model.to(device)
    model.eval()
    loader = DataLoader(
        TensorDataset(torch.tensor(X_test), torch.tensor(y_test, dtype=torch.long)),
        batch_size=1024,
    )
    preds, targets = [], []
    with torch.no_grad():
        for bx, by in loader:
            out = model(bx.to(device))
            preds.extend(out.argmax(dim=1).cpu().numpy())
            targets.extend(by.numpy())
    macro_f1 = f1_score(targets, preds, average="macro", zero_division=0)
    return float(macro_f1)