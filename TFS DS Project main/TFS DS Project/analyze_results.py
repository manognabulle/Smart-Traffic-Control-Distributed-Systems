import json
import matplotlib.pyplot as plt
import os

def generate_plots():
    if not os.path.exists('results.json') or not os.path.exists('collision_report.json'):
        print("Required JSON files missing. Run simulation first.")
        return

    with open('results.json', 'r') as f:
        results = json.load(f)

    with open('collision_report.json', 'r') as f:
        collisions = json.load(f)

    # 1. Waiting Time
    plt.figure()
    plt.bar(['Avg Wait Time'], [results.get('avg_wait_time', 0)], color='blue')
    plt.title('Average Waiting Time')
    plt.ylabel('Seconds')
    plt.savefig('waiting_time_plot.png')
    
    # 2. Throughput
    plt.figure()
    plt.bar(['Throughput'], [results.get('throughput', 0)], color='green')
    plt.title('Vehicle Throughput')
    plt.ylabel('Vehicles per Second')
    plt.savefig('throughput_plot.png')

    # 3. Collision Plot
    plt.figure()
    c_types = list(collisions['collisions_per_type'].keys())
    c_counts = list(collisions['collisions_per_type'].values())
    plt.bar(c_types, c_counts, color='red')
    plt.title('Collisions per Vehicle Type')
    plt.ylabel('Count')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig('collision_plot.png')

    # 4. Emergency Response
    plt.figure()
    em_res = results.get('emergency_response', {})
    plt.bar(list(em_res.keys()), list(em_res.values()), color='orange')
    plt.title('Emergency Response Time')
    plt.ylabel('Seconds')
    plt.savefig('emergency_response_plot.png')
    
    print("All plots generated successfully.")

if __name__ == '__main__':
    generate_plots()
