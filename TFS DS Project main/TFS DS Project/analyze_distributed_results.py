import json
import matplotlib.pyplot as plt
import numpy as np
import os

# Use a professional style
plt.style.use('seaborn-v0_8-muted')

def load_data(mode='distributed'):
    filename = f'results_{mode}.json'
    if os.path.exists(filename):
        with open(filename, 'r') as f:
            return json.load(f)
    return None

def plot_waiting_time(data):
    if not data: return
    plt.figure(figsize=(10, 6))
    ts = data['time_series']
    plt.plot(ts['timestamps'], ts['avg_wait_times'], color='#2ecc71', linewidth=2.5, label='Distributed Signal Control')
    plt.fill_between(ts['timestamps'], ts['avg_wait_times'], color='#2ecc71', alpha=0.1)
    
    plt.xlabel('Simulation Time (seconds)', fontsize=12)
    plt.ylabel('Avg Waiting Time (seconds)', fontsize=12)
    plt.title('Distributed Traffic Signal: Average Waiting Time', fontsize=14, fontweight='bold')
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.tight_layout()
    plt.savefig('project_waiting_time.png', dpi=300)
    plt.close()

def plot_throughput(data):
    if not data: return
    plt.figure(figsize=(10, 6))
    ts = data['time_series']
    
    # Raw throughput
    plt.scatter(ts['timestamps'], ts['throughput'], color='#3498db', alpha=0.3, s=15, label='Raw Throughput')
    
    # Moving average for trend
    if len(ts['throughput']) > 5:
        smooth = np.convolve(ts['throughput'], np.ones(5)/5, mode='valid')
        plt.plot(ts['timestamps'][2:-2], smooth, color='#2980b9', linewidth=3, label='Throughput Trend')

    plt.xlabel('Simulation Time (seconds)', fontsize=12)
    plt.ylabel('Vehicles Cleared / Second', fontsize=12)
    plt.title('System Throughput Performance', fontsize=14, fontweight='bold')
    plt.legend()
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.tight_layout()
    plt.savefig('project_throughput.png', dpi=300)
    plt.close()

def plot_emergency(data):
    if not data: return
    plt.figure(figsize=(10, 6))
    types = ['ambulance', 'firetruck', 'police']
    labels = ['Ambulance', 'Fire Truck', 'Police']
    vals = [data['emergency_response'].get(t, 0) for t in types]
    
    colors = ['#e74c3c', '#e67e22', '#f1c40f']
    bars = plt.bar(labels, vals, color=colors, width=0.6, edgecolor='black', alpha=0.8)
    
    # Add values on top of bars
    for bar in bars:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2., height + 0.1, f'{height:.2f}s', ha='center', va='bottom', fontweight='bold')

    plt.ylabel('Mean Response Time (seconds)', fontsize=12)
    plt.title('Emergency Vehicle Priority Response', fontsize=14, fontweight='bold')
    plt.grid(axis='y', linestyle='--', alpha=0.6)
    plt.ylim(0, max(vals) * 1.3 if vals and max(vals) > 0 else 5)
    plt.tight_layout()
    plt.savefig('project_emergency_response.png', dpi=300)
    plt.close()

def plot_queue_lengths(data):
    if not data: return
    plt.figure(figsize=(10, 6))
    ts = data['time_series']
    colors = ['#1abc9c', '#3498db', '#9b59b6', '#e67e22']
    
    for i in range(4):
        plt.plot(ts['timestamps'], ts['queue_lengths'][str(i)], label=f'Signal {i+1} ({["Right", "Down", "Left", "Up"][i]})', color=colors[i], linewidth=1.5)
    
    plt.xlabel('Simulation Time (seconds)', fontsize=12)
    plt.ylabel('Active Queue Length (Vehicles)', fontsize=12)
    plt.title('Distributed Load Balancing: Queue Lengths per Signal', fontsize=14, fontweight='bold')
    plt.legend(loc='upper right')
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.tight_layout()
    plt.savefig('project_queue_length.png', dpi=300)
    plt.close()

def plot_message_overhead(data):
    if not data: return
    plt.figure(figsize=(10, 6))
    ts = data['time_series']
    plt.fill_between(ts['timestamps'], ts['messages_count'], color='#95a5a6', alpha=0.3)
    plt.plot(ts['timestamps'], ts['messages_count'], color='#7f8c8d', linewidth=2)
    
    plt.xlabel('Simulation Time (seconds)', fontsize=12)
    plt.ylabel('Messages Exchanged / Second', fontsize=12)
    plt.title('Inter-Signal Communication Overhead', fontsize=14, fontweight='bold')
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.tight_layout()
    plt.savefig('project_message_overhead.png', dpi=300)
    plt.close()

def plot_fairness(data):
    if not data: return
    plt.figure(figsize=(10, 6))
    
    waits_per_signal = {0: [], 1: [], 2: [], 3: []}
    for entry in data['waiting_times_all']:
        waits_per_signal[entry['signal_id']].append(entry['wait_time'])
    
    avg_waits = [np.mean(waits_per_signal[i]) if waits_per_signal[i] else 0 for i in range(4)]
    signals = ['Signal 1 (Right)', 'Signal 2 (Down)', 'Signal 3 (Left)', 'Signal 4 (Up)']
    
    plt.barh(signals, avg_waits, color='#16a085', alpha=0.8)
    plt.xlabel('Average Waiting Time (seconds)', fontsize=12)
    plt.title('Fairness Analysis: Wait Time per Signal Node', fontsize=14, fontweight='bold')
    plt.axvline(x=np.mean(avg_waits), color='#c0392b', linestyle='--', label='Global Average')
    plt.legend()
    plt.grid(axis='x', linestyle='--', alpha=0.6)
    plt.tight_layout()
    plt.savefig('project_fairness.png', dpi=300)
    plt.close()

def generate_interpretation(data):
    print("\n--- DISTRIBUTED MODEL PERFORMANCE SUMMARY ---\n")
    print(f"* Final Avg Waiting Time: {data['avg_wait_time']:.2f} seconds")
    print(f"* Total Throughput Cleared: {data['vehicles_cleared']} vehicles")
    print(f"* System Throughput Rate: {data['total_throughput']:.2f} veh/sec")
    
    em_resp = data['emergency_response']
    avg_em = sum(em_resp.values()) / len(em_resp) if em_resp else 0
    print(f"* Mean Emergency Response Time: {avg_em:.2f} seconds")
    
    total_msgs = sum(data['time_series']['messages_count'])
    print(f"* Total Messages Exchanged: {total_msgs} messages")
    print(f"* Signal Decisions Logged: {data['signal_decisions']} state changes")
    
    print("\n[Analysis Complete] Graphs saved with 'project_' prefix.")

def main():
    data = load_data('distributed')
    if not data:
        print("Error: No distributed simulation data found. Please run 'simulation.py' first.")
        return
        
    print("Generating project-specific graphs (Distributed Model Only)...")
    
    plot_waiting_time(data)
    plot_throughput(data)
    plot_emergency(data)
    plot_queue_lengths(data)
    plot_message_overhead(data)
    plot_fairness(data)
    
    generate_interpretation(data)

if __name__ == "__main__":
    main()

