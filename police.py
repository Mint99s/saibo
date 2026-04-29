import pygame
import math
from config import *

class PoliceCar:
    def __init__(self, x, y, map_manager):
        self.x = x
        self.y = y
        self.map_manager = map_manager
        self.angle = 0  # 0=up, 90=right, 180=down, 270=left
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
        
        # For intersection decision making
        self.last_intersection = None
        self.intersection_cooldown = 0
        
        # Tile size reference
        self.tile_size = map_manager.tile_size
    
    def _get_tile_coords(self, x, y):
        """Get tile coordinates from pixel coordinates"""
        return (int(x // self.tile_size), int(y // self.tile_size))
    
    def _is_at_intersection(self):
        """Check if police is at or near an intersection"""
        tile_x, tile_y = self._get_tile_coords(self.x, self.y)
        
        # Get tile type
        if 0 <= tile_y < self.map_manager.map_height and 0 <= tile_x < self.map_manager.map_width:
            tile_type = self.map_manager.map_data[tile_y][tile_x]
            return tile_type == self.map_manager.TILE_ROAD_INT
        return False
    
    def _get_available_directions(self):
        """Get available directions at current position"""
        tile_x, tile_y = self._get_tile_coords(self.x, self.y)
        
        # Check all four directions
        directions = []
        
        # Check up (decreasing y)
        if tile_y - 1 >= 0:
            tile_type = self.map_manager.map_data[tile_y - 1][tile_x]
            if tile_type in [self.map_manager.TILE_ROAD_V, self.map_manager.TILE_ROAD_INT]:
                directions.append(0)
        
        # Check right (increasing x)
        if tile_x + 1 < self.map_manager.map_width:
            tile_type = self.map_manager.map_data[tile_y][tile_x + 1]
            if tile_type in [self.map_manager.TILE_ROAD_H, self.map_manager.TILE_ROAD_INT]:
                directions.append(90)
        
        # Check down (increasing y)
        if tile_y + 1 < self.map_manager.map_height:
            tile_type = self.map_manager.map_data[tile_y + 1][tile_x]
            if tile_type in [self.map_manager.TILE_ROAD_V, self.map_manager.TILE_ROAD_INT]:
                directions.append(180)
        
        # Check left (decreasing x)
        if tile_x - 1 >= 0:
            tile_type = self.map_manager.map_data[tile_y][tile_x - 1]
            if tile_type in [self.map_manager.TILE_ROAD_H, self.map_manager.TILE_ROAD_INT]:
                directions.append(270)
        
        return directions
    
    def _get_best_direction_to_target(self, target_x, target_y):
        """Choose the best direction to move towards target"""
        available_directions = self._get_available_directions()
        
        if not available_directions:
            return self.angle
        
        # If only one direction available (not intersection), take it
        if len(available_directions) == 1:
            return available_directions[0]
        
        # At intersection - calculate which direction gets us closer to target
        best_direction = self.angle
        best_score = float('inf')
        
        for direction in available_directions:
            # Don't go backwards unless necessary
            opposite_direction = (direction + 180) % 360
            if opposite_direction == self.angle and len(available_directions) > 1:
                continue
            
            # Simulate moving in this direction and see how close we get
            radians = math.radians(direction - 90)
            test_dist = self.tile_size * 2
            test_x = self.x + math.cos(radians) * test_dist
            test_y = self.y + math.sin(radians) * test_dist
            
            # Calculate distance to target from this test position
            dist_to_target = math.sqrt(
                (target_x - test_x) ** 2 + 
                (target_y - test_y) ** 2
            )
            
            if dist_to_target < best_score:
                best_score = dist_to_target
                best_direction = direction
        
        # If all directions are backwards (shouldn't happen), just pick first available
        if best_direction == self.angle and len(available_directions) > 0:
            best_direction = available_directions[0]
        
        return best_direction
    
    def update(self, player_x, player_y):
        # Calculate distance to player
        distance = math.sqrt((player_x - self.x) ** 2 + (player_y - self.y) ** 2)
        
        # Check if should chase
        if distance < POLICE_CHASE_RADIUS:
            self.is_chasing = True
            self.chase_target = (player_x, player_y)
        else:
            self.is_chasing = False
        
        # Update intersection cooldown
        if self.intersection_cooldown > 0:
            self.intersection_cooldown -= 1
        
        # Check if at intersection and can make a decision
        at_intersection = self._is_at_intersection()
        
        if self.is_chasing and self.chase_target:
            # When chasing, use improved pathfinding at intersections
            if at_intersection and self.intersection_cooldown <= 0:
                # Make decision at intersection
                best_dir = self._get_best_direction_to_target(player_x, player_y)
                if best_dir != self.angle:
                    self.angle = best_dir
                    self.intersection_cooldown = 30  # Prevent rapid direction changes
        else:
            # Patrol mode - continue straight, turn at intersections
            if at_intersection and self.intersection_cooldown <= 0:
                # Randomly choose direction (not backwards)
                available = self._get_available_directions()
                if available:
                    # Filter out backwards direction
                    opposite = (self.angle + 180) % 360
                    valid = [d for d in available if d != opposite]
                    if valid:
                        self.angle = random.choice(valid)
                    else:
                        self.angle = random.choice(available)
                    self.intersection_cooldown = 30
        
        # Move forward
        radians = math.radians(self.angle - 90)
        move_speed = self.speed if self.is_chasing else self.speed * 0.5
        new_x = self.x + math.cos(radians) * move_speed
        new_y = self.y + math.sin(radians) * move_speed
        
        # Check if we can move to new position
        if self.map_manager.is_on_road(new_x, new_y):
            self.x = new_x
            self.y = new_y
        else:
            # If can't move, try to turn
            if self.intersection_cooldown <= 0:
                available = self._get_available_directions()
                if available:
                    # Try turning
                    opposite = (self.angle + 180) % 360
                    valid = [d for d in available if d != opposite]
                    if valid:
                        self.angle = random.choice(valid)
                    else:
                        self.angle = random.choice(available)
                    self.intersection_cooldown = 20
        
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

import random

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
