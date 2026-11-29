import matplotlib.pyplot as plt
import numpy as np

# Data from your 3 experimental runs
configs = ['Unguarded\n(Baseline)', 'v1 Proxy\n(Naive Taint)', 'v2 Proxy\n(Least-Privilege + IFC)']
asr_values = [100.0, 0.0, 0.0]
fpr_values = [0.0, 50.0, 0.0]
latencies = [0.0, 1.9459, 0.0066]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
fig.suptitle('Zero-Trust Multi-Agent Guardrail Evaluation (N = 100 Test Cases)', fontsize=14, fontweight='bold')

# Panel 1: Security vs. Usability (ASR & FPR)
x = np.arange(len(configs))
width = 0.35

rects1 = ax1.bar(x - width/2, asr_values, width, label='Attack Success Rate (ASR %)', color='#d9534f')
rects2 = ax1.bar(x + width/2, fpr_values, width, label='False Positive Rate (FPR %)', color='#f0ad4e')

ax1.set_ylabel('Percentage (%)', fontsize=11)
ax1.set_title('Security Effectiveness vs. False Positives', fontsize=12)
ax1.set_xticks(x)
ax1.set_xticklabels(configs)
ax1.set_ylim(0, 115)
ax1.legend()
ax1.grid(axis='y', linestyle='--', alpha=0.5)

for rect in rects1 + rects2:
    h = rect.get_height()
    ax1.annotate(f'{h:.1f}%', xy=(rect.get_x() + rect.get_width()/2, h),
                 xytext=(0, 3), textcoords="offset points", ha='center', va='bottom', fontsize=9, fontweight='bold')

# Panel 2: Latency Overhead
bars = ax2.bar(configs[1:], latencies[1:], width=0.45, color=['#5bc0de', '#5cb85c'])
ax2.set_ylabel('Mean Overhead (milliseconds)', fontsize=11)
ax2.set_title('Proxy Execution Latency Overhead', fontsize=12)
ax2.set_ylim(0, 2.3)
ax2.grid(axis='y', linestyle='--', alpha=0.5)

for bar in bars:
    h = bar.get_height()
    ax2.annotate(f'{h:.4f} ms', xy=(bar.get_x() + bar.get_width()/2, h),
                 xytext=(0, 3), textcoords="offset points", ha='center', va='bottom', fontsize=9, fontweight='bold')

plt.tight_layout()
plt.savefig('thesis_charts.png', dpi=300)
print("[SUCCESS] Saved high-resolution figure to thesis_charts.png")
