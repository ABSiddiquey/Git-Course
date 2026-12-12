



import pickle
from collections import OrderedDict
import numpy as np
import torch
import matplotlib.pyplot as plt
from flwr.common import ndarrays_to_parameters, parameters_to_ndarrays, FitRes, Status, Code
from flwr.server.client_proxy import ClientProxy
from flwr.server.strategy import FedAvg, FedMedian
from model import IoTIntrusionMLP, get_model_size_bytes, train_local, evaluate_global

with open("data/processed/fl_data.pkl", "rb") as f:
    DATA = pickle.load(f)

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
NORMAL_IDX = DATA["classes"].index("Normal") if "Normal" in DATA["classes"] else 0

def get_weights(model):
    return [val.cpu().numpy() for _, val in model.state_dict().items()]

def set_weights(model, weights):
    params_dict = zip(model.state_dict().keys(), weights)
    state_dict = OrderedDict({k: torch.tensor(v) for k, v in params_dict})
    model.load_state_dict(state_dict, strict=True)

class DummyClientProxy(ClientProxy):
    def get_properties(self, ins, timeout, group_id):
        pass
    def get_parameters(self, ins, timeout, group_id):
        pass
    def fit(self, ins, timeout, group_id):
        pass
    def evaluate(self, ins, timeout, group_id):
        pass
    def reconnect(self, ins, timeout, group_id):
        pass

def run_experiment(name, strategy_type="fedavg", malicious_ids=None, num_rounds=12):
    malicious_ids = malicious_ids or []
    f1_history = []
    
    global_model = IoTIntrusionMLP(DATA["num_features"], DATA["num_classes"])
    model_bytes = get_model_size_bytes(global_model)

    strategy_cls = FedMedian if strategy_type == "fedmedian" else FedAvg
    strategy = strategy_cls(fraction_fit=1.0, min_fit_clients=10, min_available_clients=10)

    current_params = ndarrays_to_parameters(get_weights(global_model))
    proxies = [DummyClientProxy(str(cid)) for cid in range(10)]

    # Evaluate initial untrained model (Round 0)
    init_f1 = evaluate_global(global_model, DATA["X_test"], DATA["y_test"], device=DEVICE)
    f1_history.append(init_f1)
    print(f"[{name}] Round 00 | Global Macro F1: {init_f1:.4f}")

    for server_round in range(1, num_rounds + 1):
        results = []
        weights_in = parameters_to_ndarrays(current_params)

        for cid in range(8):
            X_c, y_c = DATA["partitions"][cid]
            local_model = IoTIntrusionMLP(DATA["num_features"], DATA["num_classes"])
            set_weights(local_model, weights_in)

            train_local(
                local_model, X_c, y_c,
                epochs=2, batch_size=256, device=DEVICE,
                poison=(cid in malicious_ids), normal_class_idx=NORMAL_IDX
            )

            fit_res = FitRes(
                status=Status(code=Code.OK, message="OK"),
                parameters=ndarrays_to_parameters(get_weights(local_model)),
                num_examples=len(X_c),
                metrics={},
            )
            results.append((proxies[cid], fit_res))

        # Aggregate weights using official Flower FedAvg or FedMedian strategy
        aggregated_params, _ = strategy.aggregate_fit(server_round, results, [])
        current_params = aggregated_params

        set_weights(global_model, parameters_to_ndarrays(current_params))
        f1 = evaluate_global(global_model, DATA["X_test"], DATA["y_test"], device=DEVICE)
        f1_history.append(f1)
        print(f"[{name}] Round {server_round:02d} | Global Macro F1: {f1:.4f}")

    total_comm_mb = (model_bytes * 8 * 2 * num_rounds) / (1024 ** 2)
    print(f"[{name}] Total Bandwidth Used: {total_comm_mb:.2f} MB\n")
    return f1_history, total_comm_mb

if __name__ == "__main__":
    print(f"Running on device: {DEVICE}")
    f1_clean, bw = run_experiment("1_FedAvg_Clean", "fedavg", malicious_ids=[])
    f1_attack, _ = run_experiment("2_FedAvg_Poisoned", "fedavg", malicious_ids=[0, 1])
    f1_defend, _ = run_experiment("3_FedMedian_Defense", "fedmedian", malicious_ids=[0, 1])

    plt.figure(figsize=(8, 5))
    rounds = range(len(f1_clean))
    plt.plot(rounds, f1_clean, marker="o", label="FedAvg (Clean Baseline)")
    plt.plot(rounds, f1_attack, marker="x", linestyle="--", label="FedAvg (2 Compromised Gateways)")
    plt.plot(rounds, f1_defend, marker="s", label="FedMedian Defense (2 Compromised Gateways)")
    plt.title(f"Federated IoT IDS Robustness (Total FL Bandwidth: {bw:.2f} MB)")
    plt.xlabel("Federated Communication Round")
    plt.ylabel("Global Macro F1-Score")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig("results/federated_ids_comparison.png", dpi=300)
    print("Saved plot to results/federated_ids_comparison.png")
