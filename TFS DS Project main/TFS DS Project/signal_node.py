import threading
import time

class SignalNode(threading.Thread):
    def __init__(self, signal_id, message_bus, metrics, shared_data):
        super().__init__()
        self.signal_id = signal_id
        self.message_bus = message_bus
        self.metrics = metrics
        self.shared_data = shared_data # contains 'vehicles', 'states', 'color_lock', 'vehicle_lock'
        self.state = "RED" # "RED", "YELLOW", "GREEN"
        self.running = True
        self.neighbors_state = {}
        self.last_green_time = 0
        self.last_state_change = time.time()
        self.color_lock = shared_data['color_lock']
        self.direction = {0: 'right', 1: 'down', 2: 'left', 3: 'up'}[self.signal_id]
        
    def run(self):
        while self.running:
            self.process_messages()
            self.broadcast_state()
            self.make_decision()
            time.sleep(0.1)

    def get_local_data(self):
        queue_len = 0
        avg_speed = 0.0
        emergency = None
        speeds = []
        with self.shared_data['vehicle_lock']:
            for lane in range(3):
                vehicles = self.shared_data['vehicles'][self.direction][lane]
                for v in vehicles:
                    if v.crossed == 0:
                        queue_len += 1
                        speeds.append(v.speed)
                        if v.vehicleClass in ['ambulance', 'firetruck', 'police']:
                            if emergency is None or self.em_priority(v.vehicleClass) > self.em_priority(emergency):
                                emergency = v.vehicleClass
        if speeds:
            avg_speed = sum(speeds) / len(speeds)
        return queue_len, avg_speed, emergency

    def em_priority(self, em_type):
        # 1 is highest, 3 is lowest, 4 is no emergency
        prio = {'ambulance': 1, 'firetruck': 2, 'police': 3, None: 4}
        return prio.get(em_type, 4)

    def broadcast_state(self):
        queue_len, avg_speed, emergency = self.get_local_data()
        msg = {
            "signal_id": self.signal_id,
            "queue_length": queue_len,
            "avg_speed": avg_speed,
            "emergency": emergency,
            "state": self.state,
            "timestamp": time.time(),
            "override": (emergency == 'ambulance')
        }
        self.message_bus.broadcast(self.signal_id, msg)

    def process_messages(self):
        msgs = self.message_bus.receive_messages(self.signal_id)
        for msg in msgs:
            latency = time.time() - msg['timestamp']
            self.metrics.add_message_latency(latency)
            self.neighbors_state[msg['signal_id']] = msg
            
            # Immediate reaction to neighbor ambulance override
            if msg.get('override') and self.state != "RED":
                _, _, my_em = self.get_local_data()
                if my_em == 'ambulance':
                    # Tie break by signal ID
                    if self.signal_id > msg['signal_id']:
                        with self.color_lock:
                            print(f"[LOG] Signal {self.signal_id+1}: Yielding to Neighbor {msg['signal_id']+1} ambulance (tie-break). Switching to RED.")
                            self.set_state("RED")
                else:
                    with self.color_lock:
                        print(f"[LOG] Signal {self.signal_id+1}: AMBULANCE OVERRIDE. Neighbor {msg['signal_id']+1} has highest priority. Switching to RED.")
                        self.set_state("RED")

    def make_decision(self):
        queue_len, avg_speed, emergency = self.get_local_data()
        my_prio_val = self.em_priority(emergency)
        
        # AMBULANCE IMMEDIATE OVERRIDE (Priority 1)
        if my_prio_val == 1:
            tie_break_yield = False
            for n_id, n_data in self.neighbors_state.items():
                if time.time() - n_data['timestamp'] > 2: continue
                if n_data.get('override'):
                    if self.signal_id > n_id:
                        tie_break_yield = True
                        break
                        
            if not tie_break_yield:
                if self.state != "GREEN":
                    with self.color_lock:
                        print(f"[LOG] Signal {self.signal_id+1}: AMBULANCE DETECTED (Priority 1)! Forcing GREEN.")
                        self.set_state("GREEN")
                        self.last_green_time = time.time()
                return
            else:
                if self.state != "RED":
                    with self.color_lock:
                        self.set_state("RED")
                return

        # Priority definition for other cases: (EmergencyPrio, QueueLen, NodeID)
        # We want to MINIMIZE EmergencyPrio, then MAXIMIZE QueueLen
        def get_prio(node_id, em, ql):
            return (self.em_priority(em), -ql, node_id)
            
        my_prio = get_prio(self.signal_id, emergency, queue_len)
        
        highest_prio_neighbor = None
        best_neighbor_prio = (5, 0, 10) # Default: No emergency, 0 queue
        any_green_or_yellow = False
        neighbor_ambulance = False
        
        for n_id, n_data in self.neighbors_state.items():
            if time.time() - n_data['timestamp'] > 2:
                continue
            if n_data['state'] in ['GREEN', 'YELLOW']:
                any_green_or_yellow = True
            if n_data.get('override'):
                neighbor_ambulance = True
            
            n_prio = get_prio(n_id, n_data['emergency'], n_data['queue_length'])
            if n_prio < best_neighbor_prio:
                best_neighbor_prio = n_prio
                highest_prio_neighbor = n_id

        # If a neighbor has an ambulance, I MUST be RED
        if neighbor_ambulance:
            if self.state != "RED":
                with self.color_lock:
                    self.set_state("RED")
            return

        with self.color_lock:
            # Re-read global state
            actual_any_gy = any(s in ["GREEN", "YELLOW"] for idx, s in self.shared_data['states'].items() if idx != self.signal_id)
            if actual_any_gy:
                any_green_or_yellow = True

            if self.state == "GREEN":
                yield_needed = False
                
                # Yield if neighbor has STRICTLY HIGHER priority (lower value)
                if best_neighbor_prio[0] < my_prio[0]:
                    yield_needed = True
                elif queue_len == 0 and best_neighbor_prio[1] < 0 and (time.time() - self.last_state_change) > 2:
                    yield_needed = True
                elif (time.time() - self.last_green_time) > min(20, max(5, queue_len)) and best_neighbor_prio[1] < 0:
                    yield_needed = True
                elif best_neighbor_prio < my_prio and (time.time() - self.last_green_time) > 10:
                    yield_needed = True
                    
                if yield_needed:
                    if best_neighbor_prio[0] < 4:
                        self.set_state("RED") # Emergency neighbor: RED immediately
                    else:
                        self.set_state("YELLOW")
                        threading.Thread(target=self.yellow_to_red).start()

            elif self.state == "RED":
                if not any_green_or_yellow:
                    # I should go green if I am the best or have an emergency
                    if (my_prio < best_neighbor_prio or my_prio_val < 4) and queue_len > 0:
                        self.set_state("GREEN")
                        self.last_green_time = time.time()

    def yellow_to_red(self):
        time.sleep(3)
        with self.color_lock:
            if self.state == "YELLOW":
                self.set_state("RED")

    def set_state(self, new_state):
        self.state = new_state
        self.last_state_change = time.time()
        self.shared_data['states'][self.signal_id] = new_state
        self.metrics.log_decision()
