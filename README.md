# Privacy-Preserving Federated Intrusion Detection for IoT Networks

A lightweight, Byzantine-resilient Federated Learning (FL) Intrusion Detection System (IDS) built with **PyTorch** and **Flower (`flwr`)** on the **UNSW-NB15** network traffic dataset.

Designed at the intersection of **Communications Engineering, Data Science, and Cybersecurity**, this project investigates how distributed IoT gateways can collaboratively detect multi-class cyberattacks without centralizing sensitive packet logs—while defending against compromised insider nodes and quantifying wireless bandwidth overhead.

---

## Key Highlights & Engineering Contributions

* **Privacy-Preserving Edge Training:** Trains a compact 3-layer MLP (`~25,000` parameters, `<130 KB`) across distributed IoT gateways without raw traffic ever leaving local devices.
* **Realistic Non-IID Traffic Heterogeneity:** Uses Dirichlet distributions (\(\alpha = 0.5\) and \(\alpha = 1.0\)) to simulate uneven attack distributions across gateways (e.g., certain nodes experiencing primarily DoS traffic while others encounter Exploits or Reconnaissance).
* **Adversarial Resilience (Poisoning vs. Defense):** Simulates an insider label-flipping attack where compromised gateways relabel malicious flows as `Normal`, comparing standard `FedAvg` against Byzantine-robust aggregation (`FedMedian` and `FedTrimmedAvg`).
* **Communications Bandwidth Profiling:** Tracks exact uplink/downlink model transmission volume per round to evaluate feasibility over resource-constrained IoT links.

---

## System Architecture

```text
+-------------------------------------------------------------------+
|                  Central Aggregation Server                       |
|        Strategies: FedAvg | FedMedian | FedTrimmedAvg             |
+-------------------------------------------------------------------+
         ^                        ^                        ^
         |  Model Weights         |  Model Weights         |  Poisoned Weights
         |  (~130 KB / round)     |  (~130 KB / round)     |  (Label-Flipped)
         v                        v                        v
+-----------------+      +-----------------+      +-----------------+
|  IoT Gateway 1  |      |  IoT Gateway 2  |      | Compromised GW  |
|  (Local Flow    |      |  (Local Flow    |      | (Adversarial    |
|   Data - NonIID)|      |   Data - NonIID)|      |  Node)          |
+-----------------+      +-----------------+      +-----------------+
