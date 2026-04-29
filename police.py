import pygame
import math
import random
from config import *

class PoliceCar:
    def __init__(self, x, y, map_manager):
        self.x = x
        self.y = y
        self.map_manager = map_manager
        
        # Direction constants
        self.UP = 0
        self.RIGHT = 90
        self.DOWN = 180
        self.LEFT = 270
        
        # Current direction (0=up, 90=right, 180=down, 270=left)
        self.angle = random.choice([self.UP, self.RIGHT, self.DOWN, self.LEFT])
        
        self.speed = POLICE_SPEED
        self.is_chasing = False
        self.chase_target = None
        
        # Load image
        self.original_image = pygame.image.load("assets/police_car.png").convert_alpha()
        self.original_image = pygame.transform.scale(self.original_image, (POLICE_WIDTH, POLICE_HEIGHT))
        self.image = pygame.transform.rotate(self.original_image, -self.angle)
        self.rect = self.image.get_rect(center=(self.x, self.y))
        
        # Siren animation
        self.siren_timer = 0
        self.siren_active = False
        
        # Tile size reference
        self.tile_size = map_manager.tile_size
        
        # Track current tile to detect when we enter a new tile
        self.current_tile_x, self.current_tile_y = self._get_tile_coords(self.x, self.y)
        
        # Debug: track last decision
        self.last_decision_frame = 0
    
    def _get_tile_coords(self, x, y):
        """Get tile coordinates from pixel coordinates"""
        return (int(x // self.tile_size), int(y // self.tile_size))
    
    def _get_road_neighbors(self, tile_x, tile_y):
        """Get all road tiles adjacent to the given tile"""
        neighbors = []
        
        # Check all four directions
        directions = [
            (0, -1, self.UP),    # up
            (1, 0, self.RIGHT),  # right
            (0, 1, self.DOWN),   # down
            (-1, 0, self.LEFT)   # left
        ]
        
        for dx, dy, direction in directions:
            nx = tile_x + dx
            ny = tile_y + dy
            
            # Check bounds
            if 0 <= ny < self.map_manager.map_height and 0 <= nx < self.map_manager.map_width:
                tile_type = self.map_manager.map_data[ny][nx]
                # Check if it's a road tile
                if tile_type in [
                    self.map_manager.TILE_ROAD_V, 
                    self.map_manager.TILE_ROAD_H, 
                    self.map_manager.TILE_ROAD_INT
                ]:
                    # Also check if the current tile allows movement in that direction
                    current_tile_type = self.map_manager.map_data[tile_y][tile_x]
                    
                    # Check if current tile allows this direction
                    can_move = False
                    if current_tile_type == self.map_manager.TILE_ROAD_INT:
                        can_move = True
                    elif current_tile_type == self.map_manager.TILE_ROAD_V:
                        can_move = direction in [self.UP, self.DOWN]
                    elif current_tile_type == self.map_manager.TILE_ROAD_H:
                        can_move = direction in [self.LEFT, self.RIGHT]
                    elif current_tile_type == self.map_manager.TILE_SIDEWALK:
                        # From sidewalk, can only go to adjacent road
                        can_move = True
                    
                    if can_move:
                        neighbors.append((nx, ny, direction))
        
        return neighbors
    
    def _get_pixel_center(self, tile_x, tile_y):
        """Get pixel coordinates of tile center"""
        return (
            tile_x * self.tile_size + self.tile_size // 2,
            tile_y * self.tile_size + self.tile_size // 2
        )
    
    def _choose_best_direction(self, player_x, player_y):
        """Choose the direction that gets us closer to the player"""
        tile_x, tile_y = self.current_tile_x, self.current_tile_y
        
        # Get all possible directions we can move
        neighbors = self._get_road_neighbors(tile_x, tile_y)
        
        if not neighbors:
            return self.angle
        
        # Calculate opposite direction (to avoid unless necessary)
        opposite = {
            self.UP: self.DOWN,
            self.DOWN: self.UP,
            self.LEFT: self.RIGHT,
            self.RIGHT: self.LEFT
        }
        
        opposite_dir = opposite.get(self.angle, self.angle)
        
        # Score each possible direction
        best_score = float('inf')
        best_direction = self.angle
        
        for nx, ny, direction in neighbors:
            # Get pixel position of this neighbor's center
            neighbor_center_x, neighbor_center_y = self._get_pixel_center(nx, ny)
            
            # Calculate distance from neighbor to player
            dist_to_player = math.sqrt(
                (player_x - neighbor_center_x) ** 2 + 
                (player_y - neighbor_center_y) ** 2
            )
            
            # Penalize going backwards
            if direction == opposite_dir and len(neighbors) > 1:
                dist_to_player *= 1000  # Heavily penalize U-turn
            
            # Also prefer moving in current direction if scores are close
            if direction == self.angle:
                dist_to_player *= 0.8  # Slight preference for continuing
            
            if dist_to_player < best_score:
                best_score = dist_to_player
                best_direction = direction
        
        # If best direction is backwards and we have other options, re-evaluate
        if best_direction == opposite_dir and len(neighbors) > 1:
            # Find next best that's not backwards
            for nx, ny, direction in neighbors:
                if direction != opposite_dir:
                    neighbor_center_x, neighbor_center_y = self._get_pixel_center(nx, ny)
                    dist_to_player = math.sqrt(
                        (player_x - neighbor_center_x) ** 2 + 
                        (player_y - neighbor_center_y) ** 2
                    )
                    if direction == self.angle:
                        dist_to_player *= 0.5
                    if dist_to_player < best_score * 0.9:
                        best_direction = direction
                        break
        
        return best_direction
    
    def _choose_random_direction(self):
        """Choose a random direction (avoid U-turn if possible)"""
        tile_x, tile_y = self.current_tile_x, self.current_tile_y
        
        neighbors = self._get_road_neighbors(tile_x, tile_y)
        
        if not neighbors:
            return self.angle
        
        # Calculate opposite direction
        opposite = {
            self.UP: self.DOWN,
            self.DOWN: self.UP,
            self.LEFT: self.RIGHT,
            self.RIGHT: self.LEFT
        }
        
        opposite_dir = opposite.get(self.angle, self.angle)
        
        # Try to pick non-backwards direction first
        valid_directions = [d for (nx, ny, d) in neighbors if d != opposite_dir]
        
        if valid_directions:
            return random.choice(valid_directions)
        else:
            # Only backwards is available (dead end)
            return neighbors[0][2]
    
    def _move_towards_direction(self):
        """Move in the current direction, staying aligned to road"""
        tile_x, tile_y = self.current_tile_x, self.current_tile_y
        tile_center_x, tile_center_y = self._get_pixel_center(tile_x, tile_y)
        
        # Get movement delta for current direction
        dx, dy = 0, 0
        if self.angle == self.UP:
            dy = -self.speed
        elif self.angle == self.DOWN:
            dy = self.speed
        elif self.angle == self.LEFT:
            dx = -self.speed
        elif self.angle == self.RIGHT:
            dx = self.speed
        
        # Calculate new position
        new_x = self.x + dx
        new_y = self.y + dy
        
        # Check if we're still on road
        if self.map_manager.is_on_road(new_x, new_y):
            # If we're near the tile center, align us perfectly
            # This helps with direction changes
            new_tile_x, new_tile_y = self._get_tile_coords(new_x, new_y)
            
            # Check if we're crossing into a new tile
            if new_tile_x != self.current_tile_x or new_tile_y != self.current_tile_y:
                # Snap to center of current tile before crossing
                # This ensures we make decisions at tile boundaries
                self.x = tile_center_x
                self.y = tile_center_y
                self.current_tile_x, self.current_tile_y = new_tile_x, new_tile_y
            else:
                self.x = new_x
                self.y = new_y
        else:
            # Can't move, try to center on current tile
            self.x = tile_center_x
            self.y = tile_center_y
    
    def update(self, player_x, player_y):
        # Calculate distance to player
        distance = math.sqrt((player_x - self.x) ** 2 + (player_y - self.y) ** 2)
        
        # Check if should chase
        was_chasing = self.is_chasing
        if distance < POLICE_CHASE_RADIUS:
            self.is_chasing = True
            self.chase_target = (player_x, player_y)
        else:
            self.is_chasing = False
        
        # Get current tile
        new_tile_x, new_tile_y = self._get_tile_coords(self.x, self.y)
        
        # Check if we've entered a new tile or are at tile center
        tile_changed = (new_tile_x != self.current_tile_x) or (new_tile_y != self.current_tile_y)
        
        # Also check if we're at tile center (within tolerance)
        tile_center_x, tile_center_y = self._get_pixel_center(new_tile_x, new_tile_y)
        at_tile_center = (
            abs(self.x - tile_center_x) < self.speed * 2 and
            abs(self.y - tile_center_y) < self.speed * 2
        )
        
        # Update current tile
        self.current_tile_x = new_tile_x
        self.current_tile_y = new_tile_y
        
        # Make direction decision at tile center or when tile changes
        if tile_changed or at_tile_center:
            if self.is_chasing:
                # Chase mode: choose best direction
                new_direction = self._choose_best_direction(player_x, player_y)
                if new_direction != self.angle:
                    self.angle = new_direction
                    # Snap to tile center when changing direction
                    self.x = tile_center_x
                    self.y = tile_center_y
            else:
                # Patrol mode: random direction
                if random.random() < 0.02:  # Occasionally change direction in patrol
                    new_direction = self._choose_random_direction()
                    if new_direction != self.angle:
                        self.angle = new_direction
                        self.x = tile_center_x
                        self.y = tile_center_y
        
        # Move forward
        self._move_towards_direction()
        
        # Update siren animation when chasing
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
                pygame.draw.circle(screen, (255, 0, 0), (siren_x - 10, siren_y), 8)
                pygame.draw.circle(screen, (0, 100, 255), (siren_x + 10, siren_y), 8)
            else:
                pygame.draw.circle(screen, (0, 100, 255), (siren_x - 10, siren_y), 8)
                pygame.draw.circle(screen, (255, 0, 0), (siren_x + 10, siren_y), 8)
            
            # Also draw mini chase indicator on screen
            mini_x = SCREEN_WIDTH - 30
            mini_y = 50
            pygame.draw.circle(screen, (255, 0, 0), (mini_x, mini_y), 10)
            if self.siren_active:
                pygame.draw.circle(screen, (255, 255, 255), (mini_x, mini_y), 5)
    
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
