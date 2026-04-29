import pygame
import math
from config import *

class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.angle = 0  # 0 is up, 90 is right, 180 is down, 270 is left
        self.speed = 0
        self.max_speed = PLAYER_MAX_SPEED
        self.acceleration = PLAYER_ACCELERATION
        self.friction = PLAYER_FRICTION
        self.rotation_speed = PLAYER_ROTATION_SPEED
        self.health = PLAYER_MAX_HEALTH
        self.max_health = PLAYER_MAX_HEALTH
        self.coins = PLAYER_STARTING_COINS
        self.armor = 0
        
        # Load image
        self.original_image = pygame.image.load("assets/player_bike.png").convert_alpha()
        self.original_image = pygame.transform.scale(self.original_image, (BIKE_WIDTH, BIKE_HEIGHT))
        self.image = self.original_image
        self.rect = self.image.get_rect(center=(x, y))
        
        # Upgrades
        self.speed_level = 1
        self.health_level = 1
        self.armor_level = 0
        
    def update(self, keys, map_manager):
        # Rotation
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.angle -= self.rotation_speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.angle += self.rotation_speed
        
        # Keep angle within 0-360
        self.angle = self.angle % 360
        
        # Acceleration/deceleration
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.speed = min(self.speed + self.acceleration, self.max_speed)
        elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.speed = max(self.speed - self.acceleration, -self.max_speed / 2)
        else:
            # Apply friction
            self.speed *= self.friction
        
        # Calculate new position
        radians = math.radians(self.angle - 90)
        new_x = self.x + math.cos(radians) * self.speed
        new_y = self.y + math.sin(radians) * self.speed
        
        # Check collision with buildings
        if not map_manager.is_colliding(new_x, new_y, BIKE_WIDTH - 10, BIKE_HEIGHT - 10):
            self.x = new_x
            self.y = new_y
        
        # Update rect and rotation
        self.image = pygame.transform.rotate(self.original_image, -self.angle)
        self.rect = self.image.get_rect(center=(self.x, self.y))
    
    def draw(self, screen, camera_x, camera_y):
        screen.blit(self.image, (self.rect.x - camera_x, self.rect.y - camera_y))
    
    def take_damage(self, amount):
        actual_damage = max(0, amount - self.armor)
        self.health -= actual_damage
        return self.health <= 0
    
    def add_coins(self, amount):
        self.coins += amount
    
    def spend_coins(self, amount):
        if self.coins >= amount:
            self.coins -= amount
            return True
        return False
    
    def upgrade_speed(self):
        if self.spend_coins(UPGRADE_SPEED_COST):
            self.speed_level += 1
            self.max_speed += 1
            self.acceleration += 0.1
            return True
        return False
    
    def upgrade_health(self):
        if self.spend_coins(UPGRADE_HEALTH_COST):
            self.health_level += 1
            self.max_health += 25
            self.health = self.max_health
            return True
        return False
    
    def upgrade_armor(self):
        if self.spend_coins(UPGRADE_ARMOR_COST):
            self.armor_level += 1
            self.armor += 5
            return True
        return False
    
    def get_position(self):
        return (self.x, self.y)
    
    def get_rect(self):
        return self.rect
