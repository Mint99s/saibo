import pygame
import random
import math
from config import *

class Mission:
    def __init__(self, map_manager):
        self.map_manager = map_manager
        self.reset()
        
        # Load mission point images
        self.pickup_image = pygame.image.load("assets/pickup_point.png").convert_alpha()
        self.delivery_image = pygame.image.load("assets/delivery_point.png").convert_alpha()
        self.nav_dot_image = pygame.image.load("assets/nav_dot.png").convert_alpha()
        
        # Scale images
        self.pickup_image = pygame.transform.scale(self.pickup_image, (60, 60))
        self.delivery_image = pygame.transform.scale(self.delivery_image, (60, 60))
        self.nav_dot_image = pygame.transform.scale(self.nav_dot_image, (20, 20))
    
    def reset(self):
        """Reset mission to initial state"""
        self.has_mission = False
        self.pickup_pos = None
        self.delivery_pos = None
        self.picked_up = False
        self.time_remaining = MISSION_TIME_LIMIT
        self.nav_timer = 0
        self.nav_path = []
    
    def generate_mission(self, player_x, player_y):
        """Generate a new delivery mission"""
        # Find pickup position (not too close to player)
        while True:
            pickup_x, pickup_y = self.map_manager.get_random_road_position()
            dist = math.sqrt((pickup_x - player_x) ** 2 + (pickup_y - player_y) ** 2)
            if dist > 200:
                self.pickup_pos = (pickup_x, pickup_y)
                break
        
        # Find delivery position (not too close to pickup)
        while True:
            delivery_x, delivery_y = self.map_manager.get_random_road_position()
            dist = math.sqrt((delivery_x - pickup_x) ** 2 + (delivery_y - pickup_y) ** 2)
            if dist > 300:
                self.delivery_pos = (delivery_x, delivery_y)
                break
        
        self.has_mission = True
        self.picked_up = False
        self.time_remaining = MISSION_TIME_LIMIT
        self.nav_path = []
    
    def update(self, dt, player_x, player_y):
        """Update mission state"""
        if not self.has_mission:
            return
        
        # Update timer
        self.time_remaining -= dt
        
        # Check time limit
        if self.time_remaining <= 0:
            self.reset()
            return "failed"
        
        # Check for pickup
        if not self.picked_up and self.pickup_pos:
            dist = math.sqrt(
                (player_x - self.pickup_pos[0]) ** 2 + 
                (player_y - self.pickup_pos[1]) ** 2
            )
            if dist < 50:
                self.picked_up = True
                self.time_remaining += MISSION_BONUS_TIME
                return "picked_up"
        
        # Check for delivery
        if self.picked_up and self.delivery_pos:
            dist = math.sqrt(
                (player_x - self.delivery_pos[0]) ** 2 + 
                (player_y - self.delivery_pos[1]) ** 2
            )
            if dist < 50:
                reward = MISSION_DELIVERY_REWARD
                if self.time_remaining > 30:
                    reward += 50  # Bonus for fast delivery
                self.reset()
                return "delivered", reward
        
        # Update navigation path
        self.nav_timer += 1
        if self.nav_timer >= NAVIGATION_UPDATE_INTERVAL:
            self.nav_timer = 0
            self._update_navigation(player_x, player_y)
        
        return None
    
    def _update_navigation(self, player_x, player_y):
        """Generate navigation points to target"""
        if not self.has_mission:
            return
        
        target_pos = self.delivery_pos if self.picked_up else self.pickup_pos
        if not target_pos:
            return
        
        # Generate a path with intermediate points
        self.nav_path = []
        num_points = 10
        
        for i in range(1, num_points + 1):
            progress = i / num_points
            x = player_x + (target_pos[0] - player_x) * progress
            y = player_y + (target_pos[1] - player_y) * progress
            
            # Add some variance to make it look more natural
            self.nav_path.append((x, y))
    
    def draw(self, screen, camera_x, camera_y):
        """Draw mission elements"""
        if not self.has_mission:
            return
        
        # Draw navigation dots
        for i, (x, y) in enumerate(self.nav_path):
            dot_rect = self.nav_dot_image.get_rect(center=(x - camera_x, y - camera_y))
            screen.blit(self.nav_dot_image, dot_rect)
        
        # Draw pickup point if not picked up
        if not self.picked_up and self.pickup_pos:
            pickup_rect = self.pickup_image.get_rect(
                center=(self.pickup_pos[0] - camera_x, self.pickup_pos[1] - camera_y)
            )
            screen.blit(self.pickup_image, pickup_rect)
        
        # Draw delivery point if picked up
        if self.picked_up and self.delivery_pos:
            delivery_rect = self.delivery_image.get_rect(
                center=(self.delivery_pos[0] - camera_x, self.delivery_pos[1] - camera_y)
            )
            screen.blit(self.delivery_image, delivery_rect)
    
    def get_target_direction(self, player_x, player_y):
        """Get direction to current target"""
        if not self.has_mission:
            return None
        
        target_pos = self.delivery_pos if self.picked_up else self.pickup_pos
        if not target_pos:
            return None
        
        return math.atan2(
            target_pos[1] - player_y,
            target_pos[0] - player_x
        )
    
    def get_distance_to_target(self, player_x, player_y):
        """Get distance to current target"""
        if not self.has_mission:
            return 0
        
        target_pos = self.delivery_pos if self.picked_up else self.pickup_pos
        if not target_pos:
            return 0
        
        return math.sqrt(
            (target_pos[0] - player_x) ** 2 + 
            (target_pos[1] - player_y) ** 2
        )
