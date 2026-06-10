import pygame
import sys
import threading
import time
import random
import os
import json

from message_bus import MessageBus
from metrics import Metrics
from signal_node import SignalNode
from vehicle import Vehicle

# Configuration
SIM_MODE = os.environ.get('SIM_MODE', 'distributed') # 'distributed' or 'centralized'
SIM_DURATION = 120

pygame.init()

screenWidth = 1400
screenHeight = 800
screenSize = (screenWidth, screenHeight)
screen = pygame.display.set_mode(screenSize)
pygame.display.set_caption(f"Traffic Simulation - {SIM_MODE.capitalize()} Mode")

background = pygame.image.load('images/mod_int.png')
redSignal = pygame.image.load('images/signals/red.png')
yellowSignal = pygame.image.load('images/signals/yellow.png')
greenSignal = pygame.image.load('images/signals/green.png')
font = pygame.font.Font(None, 30)
hud_font = pygame.font.Font(None, 28)

signalCoods = [(530, 230), (810, 230), (810, 570), (530, 570)]
signalTimerCoods = [(530, 210), (810, 210), (810, 550), (530, 550)]
vehicleCountCoods = [(480, 210), (880, 210), (880, 550), (480, 550)]

directionNumbers = {0: 'right', 1: 'down', 2: 'left', 3: 'up'}
vehicleTypes = {0: 'car', 1: 'bus', 2: 'truck', 3: 'rickshaw', 4: 'bike', 5: 'ambulance', 6: 'firetruck', 7: 'police'}

shared_data = {
    'vehicles': {'right': {0: [], 1: [], 2: [], 'crossed': 0}, 'down': {0: [], 1: [], 2: [], 'crossed': 0},
                 'left': {0: [], 1: [], 2: [], 'crossed': 0}, 'up': {0: [], 1: [], 2: [], 'crossed': 0}},
    'states': {0: "RED", 1: "RED", 2: "RED", 3: "RED"},
    'color_lock': threading.Lock(),
    'vehicle_lock': threading.Lock(),
    'simulation': pygame.sprite.Group(),
    'metrics': Metrics(),
    'running': True
}

class FixedTimingController(threading.Thread):
    def __init__(self, shared_data, metrics):
        super().__init__()
        self.shared_data = shared_data
        self.metrics = metrics
        self.running = True
        self.current_green = 0
        self.cycle_time = 10 # Seconds per signal
        
    def run(self):
        while self.running:
            # Current signal to Green
            with self.shared_data['color_lock']:
                for i in range(4):
                    self.shared_data['states'][i] = "RED"
                self.shared_data['states'][self.current_green] = "GREEN"
                self.metrics.log_decision()
            
            time.sleep(self.cycle_time)
            
            # Yellow phase
            with self.shared_data['color_lock']:
                self.shared_data['states'][self.current_green] = "YELLOW"
                self.metrics.log_decision()
            
            time.sleep(2)
            
            self.current_green = (self.current_green + 1) % 4

def update_stops():
    from vehicle import defaultStop, gap
    with shared_data['vehicle_lock']:
        for direction in directionNumbers.values():
            for lane in range(3):
                lane_vehicles = shared_data['vehicles'][direction][lane]
                first_not_crossed_idx = -1
                for j in range(len(lane_vehicles)):
                    if lane_vehicles[j].crossed == 0:
                        first_not_crossed_idx = j
                        break
                
                if first_not_crossed_idx != -1:
                    lane_vehicles[first_not_crossed_idx].stop = defaultStop.get(direction, 500)
                    for j in range(first_not_crossed_idx + 1, len(lane_vehicles)):
                        prev = lane_vehicles[j-1]
                        curr = lane_vehicles[j]
                        if direction == 'right':
                            curr.stop = prev.stop - prev.currentImage.get_rect().width - gap
                        elif direction == 'left':
                            curr.stop = prev.stop + prev.currentImage.get_rect().width + gap
                        elif direction == 'down':
                            curr.stop = prev.stop - prev.currentImage.get_rect().height - gap
                        elif direction == 'up':
                            curr.stop = prev.stop + prev.currentImage.get_rect().height + gap

def spawn_emergency(vehicle_type):
    lane_number = 1
    direction_number = random.choice([0, 1, 2, 3])
    will_turn = 0
    Vehicle(lane_number, vehicle_type, direction_number, directionNumbers[direction_number], will_turn, shared_data)

def generateVehicles():
    while shared_data['running']:
        # Occasional emergency spawn
        if random.random() < 0.02:
            vehicle_type = random.randint(5, 7) # Forced emergency
        else:
            vehicle_type = random.randint(0, 4)
            
        if vehicle_type >= 5:  # Emergency vehicles
            lane_number = 1  
            will_turn = 0
            direction_number = random.choice([0, 1, 2, 3])  
            Vehicle(lane_number, vehicleTypes[vehicle_type], direction_number, directionNumbers[direction_number], will_turn, shared_data)
        else:
            lane_number = 0 if vehicle_type == 4 else random.randint(1, 2)
            will_turn = 1 if lane_number == 2 and random.randint(0, 4) <= 2 else 0
            direction_number = random.choice([0, 1, 2, 3])
            Vehicle(lane_number, vehicleTypes[vehicle_type], direction_number, directionNumbers[direction_number], will_turn, shared_data)
        time.sleep(0.5) # Faster spawning

def snapshot_loop(bus):
    while shared_data['running']:
        # Collect queue lengths
        queue_lengths = {}
        with shared_data['vehicle_lock']:
            for i in range(4):
                direction = directionNumbers[i]
                count = 0
                for lane in range(3):
                    for v in shared_data['vehicles'][direction][lane]:
                        if v.crossed == 0:
                            count += 1
                queue_lengths[i] = count
        
        msg_count = bus.get_and_reset_message_count() if bus else 0
        shared_data['metrics'].log_snapshot(queue_lengths, msg_count)
        time.sleep(1.0)

def export_results():
    metrics_data = shared_data['metrics'].get_metrics()
    metrics_data['mode'] = SIM_MODE
    
    filename = f'results_{SIM_MODE}.json'
    with open(filename, 'w') as f:
        json.dump(metrics_data, f, indent=4)
    
    # Also save to results.json for the latest run
    with open('results.json', 'w') as f:
        json.dump(metrics_data, f, indent=4)
        
    print(f"Simulation results ({SIM_MODE}) exported successfully to {filename}")

def main():
    num_signals = 4
    bus = None
    nodes = []
    controller = None
    
    if SIM_MODE == 'distributed':
        bus = MessageBus(num_signals)
        for i in range(num_signals):
            node = SignalNode(i, bus, shared_data['metrics'], shared_data)
            node.start()
            nodes.append(node)
    else:
        # Centralized mode
        controller = FixedTimingController(shared_data, shared_data['metrics'])
        controller.start()

    gen_thread = threading.Thread(target=generateVehicles, daemon=True)
    gen_thread.start()

    snapshot_thread = threading.Thread(target=snapshot_loop, args=(bus,), daemon=True)
    snapshot_thread.start()

    button_width, button_height = 150, 40
    btn_amb_rect = pygame.Rect(1200, 20, button_width, button_height)
    btn_fire_rect = pygame.Rect(1200, 70, button_width, button_height)
    btn_pol_rect = pygame.Rect(1200, 120, button_width, button_height)

    clock = pygame.time.Clock()
    start_sim_time = time.time()
    while shared_data['running']:
        # Auto-quit after SIM_DURATION
        if time.time() - start_sim_time > SIM_DURATION:
            shared_data['running'] = False
            export_results()
            break

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                shared_data['running'] = False
                export_results()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if btn_amb_rect.collidepoint(event.pos):
                    spawn_emergency('ambulance')
                elif btn_fire_rect.collidepoint(event.pos):
                    spawn_emergency('firetruck')
                elif btn_pol_rect.collidepoint(event.pos):
                    spawn_emergency('police')
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_a:
                    spawn_emergency('ambulance')
                elif event.key == pygame.K_f:
                    spawn_emergency('firetruck')
                elif event.key == pygame.K_p:
                    spawn_emergency('police')
                elif event.key == pygame.K_q:
                    shared_data['running'] = False
                    export_results()

        screen.blit(background, (0, 0))

        # Render signals
        for i in range(num_signals):
            state = shared_data['states'][i]
            if state == "GREEN":
                screen.blit(greenSignal, signalCoods[i])
            elif state == "YELLOW":
                screen.blit(yellowSignal, signalCoods[i])
            else:
                screen.blit(redSignal, signalCoods[i])
                
            # Signal ID label
            id_text = font.render(f"Sig {i+1}", True, (255, 255, 255), (0, 0, 0))
            screen.blit(id_text, (signalCoods[i][0] + 5, signalCoods[i][1] - 25))

            # Info text
            with shared_data['vehicle_lock']:
                crossed = shared_data['vehicles'][directionNumbers[i]]['crossed']
            v_text = font.render(str(crossed), True, (0, 0, 0), (255, 255, 255))
            screen.blit(v_text, vehicleCountCoods[i])

        # HUD
        mode_text = "Distributed / Message Passing" if SIM_MODE == 'distributed' else "Centralized / Fixed Timing"
        mode_label = hud_font.render(f"ARCHITECTURE: {mode_text}", True, (255, 255, 0))
        screen.blit(mode_label, (50, 20))
        
        metrics_data = shared_data['metrics'].get_metrics()
        throughput_text = hud_font.render(f"Throughput: {metrics_data['total_throughput']:.2f} veh/s", True, (255, 255, 255))
        screen.blit(throughput_text, (50, 50))
        
        wait_text = hud_font.render(f"Avg Wait Time: {metrics_data['avg_wait_time']:.2f} s", True, (255, 255, 255))
        screen.blit(wait_text, (50, 80))

        y_off = 110
        for em, rt in metrics_data['emergency_response'].items():
            rt_text = hud_font.render(f"{em.capitalize()} Response: {rt:.2f} s", True, (255, 100, 100))
            screen.blit(rt_text, (50, y_off))
            y_off += 30

        if SIM_MODE == 'distributed':
            lat_text = hud_font.render(f"Avg Msg Latency: {metrics_data['message_latency']:.4f} s", True, (100, 255, 100))
            screen.blit(lat_text, (50, y_off))

        # Draw emergency buttons
        pygame.draw.rect(screen, (200, 50, 50), btn_amb_rect)
        pygame.draw.rect(screen, (200, 100, 50), btn_fire_rect)
        pygame.draw.rect(screen, (50, 50, 200), btn_pol_rect)
        
        amb_txt = hud_font.render("🚑 Ambulance", True, (255, 255, 255))
        fire_txt = hud_font.render("🚒 Fire Truck", True, (255, 255, 255))
        pol_txt = hud_font.render("🚓 Police", True, (255, 255, 255))
        
        screen.blit(amb_txt, (btn_amb_rect.x + 10, btn_amb_rect.y + 10))
        screen.blit(fire_txt, (btn_fire_rect.x + 10, btn_fire_rect.y + 10))
        screen.blit(pol_txt, (btn_pol_rect.x + 10, btn_pol_rect.y + 10))

        # Check for active emergencies
        active_emergencies = {}
        with shared_data['vehicle_lock']:
            for direction in directionNumbers.values():
                for lane in range(3):
                    for v in shared_data['vehicles'][direction][lane]:
                        if v.crossed == 0 and v.vehicleClass in ['ambulance', 'firetruck', 'police']:
                            active_emergencies[v.vehicleClass] = v.direction_number

        # Visual feedback for active emergencies
        y_alert = 50
        for em_type, dir_num in active_emergencies.items():
            em_name = em_type.replace('_', ' ').title()
            alert_txt = font.render(f"⚠️ {em_name} Priority Active (Signal {dir_num+1})!", True, (255, 0, 0))
            screen.blit(alert_txt, (screenWidth//2 - 150, y_alert))
            y_alert += 30
            
            sig_coord = signalCoods[dir_num]
            pygame.draw.rect(screen, (255, 0, 0), (sig_coord[0]-5, sig_coord[1]-5, 40, 90), 3)

        update_stops()

        # Render vehicles & Cleanup
        vehicles_list = list(shared_data['simulation'])
        for vehicle in vehicles_list:
            screen.blit(vehicle.currentImage, [vehicle.x, vehicle.y])
            vehicle.move()
            if vehicle.x > screenWidth + 100 or vehicle.x < -100 or \
               vehicle.y > screenHeight + 100 or vehicle.y < -100:
                vehicle.kill()
                with shared_data['vehicle_lock']:
                    lane_list = shared_data['vehicles'][vehicle.direction][vehicle.lane]
                    if vehicle in lane_list:
                        lane_list.remove(vehicle)
                        for idx, v in enumerate(lane_list):
                            v.index = idx

        pygame.display.update()
        clock.tick(60)

    if SIM_MODE == 'distributed':
        for node in nodes:
            node.running = False
            node.join()
    else:
        if controller:
            controller.running = False
            controller.join()

if __name__ == '__main__':
    main()

