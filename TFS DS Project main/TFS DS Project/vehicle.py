import pygame
import time
import os
import random

speeds = {'car': 2.25, 'bus': 1.8, 'truck': 1.8, 'rickshaw': 2, 'bike': 2.5, 'ambulance': 4.0, 'firetruck': 3.5, 'police': 3.0}

# Coordinates of start
x = {'right': [0, 0, 0], 'down': [755, 727, 697], 'left': [1400, 1400, 1400], 'up': [602, 627, 657]}
y = {'right': [348, 370, 398], 'down': [0, 0, 0], 'left': [498, 466, 436], 'up': [800, 800, 800]}

# Coordinates of stop lines
stopLines = {'right': 590, 'down': 330, 'left': 800, 'up': 535}
defaultStop = {'right': 580, 'down': 320, 'left': 810, 'up': 545}

stops = {'right': [580, 580, 580], 'down': [320, 320, 320], 'left': [810, 810, 810], 'up': [545, 545, 545]}

mid = {'right': {'x': 705, 'y': 445}, 'down': {'x': 695, 'y': 450}, 'left': {'x': 695, 'y': 425}, 'up': {'x': 695, 'y': 400}}
rotationAngle = 3

gap = 15
gap2 = 15

class Vehicle(pygame.sprite.Sprite):
    def __init__(self, lane, vehicleClass, direction_number, direction, will_turn, shared_data):
        pygame.sprite.Sprite.__init__(self)
        self.lane = lane
        self.vehicleClass = vehicleClass
        self.speed = speeds[vehicleClass]
        self.direction_number = direction_number
        self.direction = direction
        self.shared_data = shared_data
        
        # Image loading must be done first to know dimensions
        path = "images/" + direction + "/" + vehicleClass + ".png"
        if not os.path.exists(path):
            if vehicleClass in ['firetruck', 'police']:
                path = "images/" + direction + "/ambulance.png"
            else:
                path = "images/" + direction + "/car.png"
        
        try:
            self.originalImage = pygame.image.load(path).convert_alpha()
            colorkey = self.originalImage.get_at((0,0))
            self.originalImage.set_colorkey(colorkey)
        except:
            self.originalImage = pygame.Surface((30, 20))
            self.originalImage.fill((255, 0, 0) if vehicleClass == 'ambulance' else (0, 0, 255))
            
        self.currentImage = self.originalImage.copy()

        # Calculate Start coordinates to avoid overlap
        with self.shared_data['vehicle_lock']:
            lane_list = self.shared_data['vehicles'][self.direction][self.lane]
            if len(lane_list) > 0:
                last_v = lane_list[-1]
                if self.direction in ['left', 'right']:
                    gap_needed = last_v.currentImage.get_rect().width + gap2
                else:
                    gap_needed = last_v.currentImage.get_rect().height + gap2
            else:
                last_v = None

            if self.direction == 'right':
                self.x = min(-100, last_v.x - gap_needed) if last_v else -100
                self.y = y[self.direction][self.lane]
            elif self.direction == 'down':
                self.x = x[self.direction][self.lane]
                self.y = min(-100, last_v.y - gap_needed) if last_v else -100
            elif self.direction == 'left':
                self.x = max(1500, last_v.x + gap_needed) if last_v else 1500
                self.y = y[self.direction][self.lane]
            elif self.direction == 'up':
                self.x = x[self.direction][self.lane]
                self.y = max(900, last_v.y + gap_needed) if last_v else 900
            
            # Now add to shared data safely
            self.shared_data['vehicles'][direction][lane].append(self)

        self.crossed = 0
        self.willTurn = will_turn
        self.turned = 0
        self.rotateAngle = 0
        self.arrival_time = time.time()
        self.detection_time = time.time()
        
        if self.vehicleClass in ['ambulance', 'firetruck', 'police']:
            print(f"[LOG] {self.vehicleClass.capitalize()} DETECTED! Starting priority handling.")
            
        self.shift_x = 0
        self.shift_y = 0
        self.moving_aside = False
        self.current_speed = self.speed
        self.accel = 0.1
        self.decel = 0.15
        self.safe_gap = 25
        self.stop_gap = 10
        
        # Initial stop position
        if direction == 'right': self.stop = defaultStop.get(direction, 580)
        elif direction == 'left': self.stop = defaultStop.get(direction, 810)
        elif direction == 'down': self.stop = defaultStop.get(direction, 320)
        elif direction == 'up': self.stop = defaultStop.get(direction, 545)
        
        self.shared_data['simulation'].add(self)

    def render(self, screen):
        screen.blit(self.currentImage, (self.x, self.y))

    def move(self):
        prio_map = {'ambulance': 1, 'firetruck': 2, 'police': 3, None: 4}
        em_prio = prio_map.get(self.vehicleClass, 4)
        is_emergency = em_prio < 4
        
        # Crossing and Clearance Logic
        if self.crossed == 0:
            if (self.direction == 'right' and self.x > stopLines['right']) or \
               (self.direction == 'left' and self.x < stopLines['left']) or \
               (self.direction == 'up' and self.y < stopLines['up']) or \
               (self.direction == 'down' and self.y > stopLines['down']):
                self.crossed = 1
        elif self.crossed == 1:
            if (self.direction == 'right' and self.x > 800) or \
               (self.direction == 'left' and self.x < 590) or \
               (self.direction == 'up' and self.y < 330) or \
               (self.direction == 'down' and self.y > 535):
                self.crossed = 2
                self.record_metrics()
                # Do not return, allow the vehicle to continue moving off-screen

        # Move aside logic for emergency
        if not is_emergency:
            lane_vehicles = self.shared_data['vehicles'][self.direction][self.lane]
            for veh in lane_vehicles:
                if veh.vehicleClass in ['ambulance', 'firetruck', 'police']:
                    dist = 0
                    if self.direction == 'right': dist = veh.x - self.x
                    elif self.direction == 'left': dist = self.x - veh.x
                    elif self.direction == 'down': dist = veh.y - self.y
                    elif self.direction == 'up': dist = self.y - veh.y
                    
                    if -200 < dist < 150:
                        self.moving_aside = True
                        break
                    else:
                        self.moving_aside = False

        target_shift = 50 if self.moving_aside else 0
        # Asymptotic easing for buttery smooth lane shifts
        if self.direction in ['right', 'left']:
            self.shift_y += (target_shift - self.shift_y) * 0.1
            base_y = y[self.direction][self.lane]
            self.y = base_y + self.shift_y
        elif self.direction in ['up', 'down']:
            self.shift_x += (target_shift - self.shift_x) * 0.1
            base_x = x[self.direction][self.lane]
            self.x = base_x + self.shift_x

        # Speed Control
        target_speed = self.speed
        if is_emergency:
            target_speed = self.speed * 2.0
        
        current_state = self.shared_data['states'][self.direction_number]
        is_green = (current_state == "GREEN")
        
        if not is_green and self.crossed == 0:
            stop_dist = 20 # Braking buffer to prevent overshooting the stop line
            
            if is_emergency:
                effective_stop = defaultStop.get(self.direction)
            else:
                effective_stop = self.stop
                
            if self.direction == 'right' and self.x + self.currentImage.get_rect().width >= effective_stop - stop_dist:
                target_speed = 0
            elif self.direction == 'left' and self.x <= effective_stop + stop_dist:
                target_speed = 0
            elif self.direction == 'down' and self.y + self.currentImage.get_rect().height >= effective_stop - stop_dist:
                target_speed = 0
            elif self.direction == 'up' and self.y <= effective_stop + stop_dist:
                target_speed = 0

        # Collision avoidance
        lane_vehicles = self.shared_data['vehicles'][self.direction][self.lane]
        min_allowed_dist = float('inf')
        for veh in lane_vehicles:
            if veh == self: continue
            is_ahead = False
            dist = 0
            if self.direction == 'right':
                if veh.x > self.x:
                    is_ahead = True
                    dist = veh.x - (self.x + self.currentImage.get_rect().width)
            elif self.direction == 'left':
                if veh.x < self.x:
                    is_ahead = True
                    dist = self.x - (veh.x + veh.currentImage.get_rect().width)
            elif self.direction == 'down':
                if veh.y > self.y:
                    is_ahead = True
                    dist = veh.y - (self.y + self.currentImage.get_rect().height)
            elif self.direction == 'up':
                if veh.y < self.y:
                    is_ahead = True
                    dist = self.y - (veh.y + veh.currentImage.get_rect().height)
            
            if is_ahead:
                if is_emergency and veh.moving_aside: continue
                if dist < min_allowed_dist:
                    min_allowed_dist = dist
                    
                if dist < self.safe_gap:
                    # Intelligent Driver Model: Proportional speed reduction
                    if dist <= self.stop_gap:
                        target_speed = 0
                    else:
                        speed_factor = (dist - self.stop_gap) / (self.safe_gap - self.stop_gap)
                        target_speed = min(target_speed, veh.current_speed * speed_factor)

        # Apply speed
        if self.current_speed < target_speed:
            self.current_speed += self.accel
        elif self.current_speed > target_speed:
            self.current_speed -= self.decel
            if self.current_speed < 0: self.current_speed = 0
            
        # Hard bounds check to mathematically guarantee no overlaps
        if min_allowed_dist < self.current_speed + 2:
            self.current_speed = max(0, min_allowed_dist - 2)
        
        if self.direction == 'right': self.x += self.current_speed
        elif self.direction == 'left': self.x -= self.current_speed
        elif self.direction == 'down': self.y += self.current_speed
        elif self.direction == 'up': self.y -= self.current_speed

    def record_metrics(self):
        wait_time = time.time() - self.arrival_time
        self.shared_data['metrics'].add_wait_time(wait_time, self.direction_number)
        if self.vehicleClass in ['ambulance', 'firetruck', 'police']:
            response_time = time.time() - self.detection_time
            print(f"[LOG] {self.vehicleClass.capitalize()} Cleared! Response Time: {response_time:.2f}s")
            self.shared_data['metrics'].add_emergency_response(self.vehicleClass, response_time)
        with self.shared_data['vehicle_lock']:
            self.shared_data['vehicles'][self.direction]['crossed'] += 1
