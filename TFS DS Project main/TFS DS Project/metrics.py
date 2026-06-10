import threading
import time

class Metrics:
    def __init__(self):
        self.lock = threading.Lock()
        self.start_time = time.time()
        
        # Time-series data
        self.time_series = {
            'timestamps': [],
            'avg_wait_times': [],
            'throughput': [],
            'queue_lengths': {0: [], 1: [], 2: [], 3: []}, # per signal
            'messages_count': [], # messages per unit time
            'vehicles_cleared_cumulative': []
        }
        
        # Event-based data
        self.waiting_times = [] # All waiting times recorded
        self.emergency_events = [] # List of {type, response_time, timestamp}
        self.message_latencies = []
        self.decisions_count = 0
        self.vehicles_cleared_total = 0
        
        # For throughput calculation
        self.last_cleared_count = 0
        self.last_throughput_calc = self.start_time

    def add_wait_time(self, wait_time, signal_id):
        with self.lock:
            self.waiting_times.append({
                'wait_time': wait_time,
                'signal_id': signal_id,
                'timestamp': time.time() - self.start_time
            })
            self.vehicles_cleared_total += 1

    def add_emergency_response(self, em_type, response_time):
        with self.lock:
            self.emergency_events.append({
                'type': em_type,
                'response_time': response_time,
                'timestamp': time.time() - self.start_time
            })

    def add_message_latency(self, latency):
        with self.lock:
            self.message_latencies.append(latency)

    def log_decision(self):
        with self.lock:
            self.decisions_count += 1

    def log_snapshot(self, queue_lengths, messages_sent):
        """Called periodically to log simulation state snapshots."""
        with self.lock:
            current_time = time.time() - self.start_time
            self.time_series['timestamps'].append(current_time)
            
            # Queue lengths
            for sig_id, length in queue_lengths.items():
                self.time_series['queue_lengths'][sig_id].append(length)
            
            # Avg wait time so far
            all_waits = [w['wait_time'] for w in self.waiting_times]
            avg_wait = sum(all_waits) / len(all_waits) if all_waits else 0.0
            self.time_series['avg_wait_times'].append(avg_wait)
            
            # Throughput (vehicles per second in the last interval)
            time_diff = current_time - (self.last_throughput_calc - self.start_time)
            if time_diff >= 1.0:
                cleared_diff = self.vehicles_cleared_total - self.last_cleared_count
                throughput = cleared_diff / time_diff
                self.time_series['throughput'].append(throughput)
                self.last_cleared_count = self.vehicles_cleared_total
                self.last_throughput_calc = time.time()
            elif self.time_series['throughput']:
                self.time_series['throughput'].append(self.time_series['throughput'][-1])
            else:
                self.time_series['throughput'].append(0.0)
                
            self.time_series['messages_count'].append(messages_sent)
            self.time_series['vehicles_cleared_cumulative'].append(self.vehicles_cleared_total)

    def get_metrics(self):
        with self.lock:
            current_time = time.time() - self.start_time
            all_waits = [w['wait_time'] for w in self.waiting_times]
            avg_wait = sum(all_waits) / len(all_waits) if all_waits else 0.0
            total_throughput = self.vehicles_cleared_total / max(1.0, current_time)
            avg_lat = sum(self.message_latencies) / len(self.message_latencies) if self.message_latencies else 0.0
            
            em_responses = {'ambulance': [], 'firetruck': [], 'police': []}
            for ev in self.emergency_events:
                em_responses[ev['type']].append(ev['response_time'])
            
            avg_em_responses = {}
            for k, v in em_responses.items():
                avg_em_responses[k] = sum(v) / len(v) if v else 0.0

            return {
                "avg_wait_time": avg_wait,
                "total_throughput": total_throughput,
                "emergency_response": avg_em_responses,
                "emergency_events": self.emergency_events,
                "message_latency": avg_lat,
                "signal_decisions": self.decisions_count,
                "vehicles_cleared": self.vehicles_cleared_total,
                "time_series": self.time_series,
                "waiting_times_all": self.waiting_times
            }

