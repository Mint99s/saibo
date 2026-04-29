import pygame
import random
import math
from config import *

class TrafficCar:
    def __init__(self, x, y, map_manager):
        self.x = x
        self.y = y
        self.map_manager = map_manager
        
        # Random direction (0=up, 90=right, 180=down, 270=left)
        self.angle = random.choice([0, 90, 180, 270])
        self.speed = random.uniform(TRAFFIC_SPEED_MIN, TRAFFIC_SPEED_MAX)
        
        # Load image
        self.original_image = pygame.image.load("assets/traffic_car.png").convert_alpha()
        self.original_image = pygame.transform.scale(self.original_image, (TRAFFIC_WIDTH, TRAFFIC_HEIGHT))
        self.image = pygame.transform.rotate(self.original_image, -self.angle)
        self.rect = self.image.get_rect(center=(self.x, self.y))
    
    def update(self):
        # Calculate movement based on angle
        radians = math.radians(self.angle - 90)
        new_x = self.x + math.cos(radians) * self.speed
        new_y = self.y + math.sin(radians) * self.speed
        
        # Check if we're still on road - if not, try to turn
        if not self.map_manager.is_on_road(new_x, new_y):
            # At intersection, randomly change direction
            if self.map_manager.is_on_road(self.x, self.y):
                # Try different directions
                possible_angles = []
                for test_angle in [0, 90, 180, 270]:
                    if test_angle != self.angle:
                        test_rad = math.radians(test_angle - 90)
                        test_x = self.x + math.cos(test_rad) * self.speed * 2
                        test_y = self.y + math.sin(test_rad) * self.speed * 2
                        if self.map_manager.is_on_road(test_x, test_y):
                            possible_angles.append(test_angle)
                
                if possible_angles:
                    self.angle = random.choice(possible_angles)
                    self.image = pygame.transform.rotate(self.original_image, -self.angle)
            else:
                # Reverse direction
                self.angle = (self.angle + 180) % 360
                self.image = pygame.transform.rotate(self.original_image, -self.angle)
        else:
            self.x = new_x
            self.y = new_y
        
        self.rect = self.image.get_rect(center=(self.x, self.y))
    
    def draw(self, screen, camera_x, camera_y):
        screen.blit(self.image, (self.rect.x - camera_x, self.rect.y - camera_y))
    
    def get_rect(self):
        return self.rect

class TrafficManager:
    def __init__(self, map_manager):
        self.map_manager = map_manager
        self.traffic_cars = []
        self._spawn_traffic()
    
    def _spawn_traffic(self):
        """Spawn initial traffic cars"""
        for _ in range(TRAFFIC_COUNT):
            x, y = self.map_manager.get_random_road_position()
            car = TrafficCar(x, y, self.map_manager)
            self.traffic_cars.append(car)
    
    def update(self):
        """Update all traffic cars"""
        for car in self.traffic_cars:
            car.update()
    
    def draw(self, screen, camera_x, camera_y):
        """Draw all traffic cars"""
        for car in self.traffic_cars:
            car.draw(screen, camera_x, camera_y)
    
    def check_collision(self, player_rect):
        """Check collision between player and any traffic car"""
        for car in self.traffic_cars:
            if player_rect.colliderect(car.get_rect()):
                return True
        return False
    
    def get_traffic_cars(self):
        return self.traffic_cars
