import threading
import time
import pygame
import simulation

def tester():
    time.sleep(3)
    print("Simulating KEYDOWN 'A' (Ambulance)...")
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_a))
    time.sleep(2)
    print("Simulating KEYDOWN 'F' (Firetruck)...")
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_f))
    time.sleep(2)
    print("Simulating KEYDOWN 'P' (Police)...")
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_p))
    time.sleep(5)
    print("Sending QUIT event...")
    pygame.event.post(pygame.event.Event(pygame.QUIT))

if __name__ == '__main__':
    t = threading.Thread(target=tester, daemon=True)
    t.start()
    try:
        simulation.main()
    except SystemExit:
        pass
    print("Test run completed.")
