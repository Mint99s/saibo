import pygame
import math
from config import *

class PoliceCar:
    def __init__(self, x, y, map_manager):
        self.x = x
        self.y = y
        self.map_manager = map_manager
        self.angle = 0
        self.speed = POLICE_SPEED
        self.is_chasing = False
        self.chase_target = None
        
        # Load image
        self.original_image = pygame.image.load("assets/police_car.png").convert_alpha()
        self.original_image = pygame.transform.scale(self.original_image, (POLICE_WIDTH, POLICE_HEIGHT))
        self.image = self.original_image
        self.rect = self.image.get_rect(center=(self.x, self.y))
        
        # Siren animation
        self.siren_timer = 0
        self.siren_active = False
    
    def update(self, player_x, player_y):
        # Calculate distance to player
        distance = math.sqrt((player_x - self.x) ** 2 + (player_y - self.y) ** 2)
        
        # Check if should chase
        if distance < POLICE_CHASE_RADIUS:
            self.is_chasing = True
            self.chase_target = (player_x, player_y)
        else:
            self.is_chasing = False
        
        if self.is_chasing and self.chase_target:
            # Calculate angle to target
            target_angle = math.degrees(math.atan2(
                self.chase_target[1] - self.y,
                self.chase_target[0] - self.x
            )) + 90
            
            # Smoothly rotate towards target
            angle_diff = target_angle - self.angle
            while angle_diff > 180:
                angle_diff -= 360
            while angle_diff < -180:
                angle_diff += 360
            
            rotation_speed = 3
            if abs(angle_diff) > rotation_speed:
                if angle_diff > 0:
                    self.angle += rotation_speed
                else:
                    self.angle -= rotation_speed
            else:
                self.angle = target_angle
            
            # Keep angle within 0-360
            self.angle = self.angle % 360
            
            # Move forward
            radians = math.radians(self.angle - 90)
            new_x = self.x + math.cos(radians) * self.speed
            new_y = self.y + math.sin(radians) * self.speed
            
            # Check if on road
            if self.map_manager.is_on_road(new_x, new_y):
                self.x = new_x
                self.y = new_y
        else:
            # Patrol mode - just move slowly forward
            radians = math.radians(self.angle - 90)
            new_x = self.x + math.cos(radians) * (self.speed * 0.5)
            new_y = self.y + math.sin(radians) * (self.speed * 0.5)
            
            if not self.map_manager.is_on_road(new_x, new_y):
                # Turn around if off road
                self.angle = (self.angle + 180) % 360
            else:
                self.x = new_x
                self.y = new_y
        
        # Update siren animation
        self.siren_timer += 1
        if self.siren_timer > 15:
            self.siren_timer = 0
            self.siren_active = not self.siren_active
        
        # Update image and rect
        self.image = pygame.transform.rotate(self.original_image, -self.angle)
        self.rect = self.image.get_rect(center=(self.x, self.y))
    
    def draw(self, screen, camera_x, camera_y):
        # Draw the car
        screen.blit(self.image, (self.rect.x - camera_x, self.rect.y - camera_y))
        
        # Draw siren lights when chasing
        if self.is_chasing:
            siren_x = self.rect.centerx - camera_x
            siren_y = self.rect.centery - camera_y - 30
            
            # Alternating red and blue lights
            if self.siren_active:
                pygame.draw.circle(screen, (255, 0, 0, 150), (siren_x - 10, siren_y), 8)
                pygame.draw.circle(screen, (0, 100, 255, 100), (siren_x + 10, siren_y), 8)
            else:
                pygame.draw.circle(screen, (0, 100, 255, 150), (siren_x - 10, siren_y), 8)
                pygame.draw.circle(screen, (255, 0, 0, 100), (siren_x + 10, siren_y), 8)
    
    def get_rect(self):
        return self.rect

class PoliceManager:
    def __init__(self, map_manager):
        self.map_manager = map_manager
        self.police_cars = []
        self._spawn_police()
    
    def _spawn_police(self):
        """Spawn initial police cars"""
        for _ in range(POLICE_COUNT):
            x, y = self.map_manager.get_random_road_position()
            car = PoliceCar(x, y, self.map_manager)
            self.police_cars.append(car)
    
    def update(self, player_x, player_y):
        """Update all police cars"""
        for car in self.police_cars:
            car.update(player_x, player_y)
    
    def draw(self, screen, camera_x, camera_y):
        """Draw all police cars"""
        for car in self.police_cars:
            car.draw(screen, camera_x, camera_y)
    
    def check_collision(self, player_rect):
        """Check collision between player and any police car"""
        for car in self.police_cars:
            if player_rect.colliderect(car.get_rect()):
                return True
        return False
    
    def is_any_chasing(self):
        """Check if any police car is currently chasing"""
        return any(car.is_chasing for car in self.police_cars)
    
    def get_police_cars(self):
        return self.police_cars
