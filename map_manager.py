import pygame
import random
from config import *

class MapManager:
    def __init__(self):
        # Map dimensions (in tiles)
        self.map_width = 50
        self.map_height = 50
        self.tile_size = TILE_SIZE
        
        # Tile types
        self.TILE_BUILDING = 0
        self.TILE_ROAD_V = 1
        self.TILE_ROAD_H = 2
        self.TILE_ROAD_INT = 3
        self.TILE_SIDEWALK = 4
        
        # Load tile images
        self.tile_images = {
            self.TILE_BUILDING: pygame.image.load("assets/building.png").convert_alpha(),
            self.TILE_ROAD_V: pygame.image.load("assets/road_vertical.png").convert_alpha(),
            self.TILE_ROAD_H: pygame.image.load("assets/road_horizontal.png").convert_alpha(),
            self.TILE_ROAD_INT: pygame.image.load("assets/road_intersection.png").convert_alpha(),
            self.TILE_SIDEWALK: pygame.image.load("assets/sidewalk.png").convert_alpha()
        }
        
        # Scale tiles
        for key in self.tile_images:
            self.tile_images[key] = pygame.transform.scale(
                self.tile_images[key], 
                (self.tile_size, self.tile_size)
            )
        
        # Generate the map
        self.map_data = self._generate_map()
        
        # Road tiles list (for spawning)
        self.road_tiles = self._get_road_tiles()
    
    def _generate_map(self):
        """Generate a city map with roads and buildings"""
        # Initialize all tiles as buildings
        map_data = [[self.TILE_BUILDING for _ in range(self.map_width)] 
                   for _ in range(self.map_height)]
        
        # Create grid of roads
        road_spacing = 4  # Number of tiles between roads
        
        # Vertical roads
        for x in range(2, self.map_width - 2, road_spacing):
            for y in range(self.map_height):
                map_data[y][x] = self.TILE_ROAD_V
        
        # Horizontal roads
        for y in range(2, self.map_height - 2, road_spacing):
            for x in range(self.map_width):
                if map_data[y][x] == self.TILE_ROAD_V:
                    map_data[y][x] = self.TILE_ROAD_INT
                else:
                    map_data[y][x] = self.TILE_ROAD_H
        
        # Add sidewalks around roads
        for y in range(self.map_height):
            for x in range(self.map_width):
                if map_data[y][x] in [self.TILE_ROAD_V, self.TILE_ROAD_H, self.TILE_ROAD_INT]:
                    # Check adjacent tiles for sidewalks
                    adjacent = [
                        (y-1, x), (y+1, x), (y, x-1), (y, x+1)
                    ]
                    for ay, ax in adjacent:
                        if 0 <= ay < self.map_height and 0 <= ax < self.map_width:
                            if map_data[ay][ax] == self.TILE_BUILDING:
                                map_data[ay][ax] = self.TILE_SIDEWALK
        
        return map_data
    
    def _get_road_tiles(self):
        """Get a list of all road tile coordinates"""
        road_tiles = []
        for y in range(self.map_height):
            for x in range(self.map_width):
                if self.map_data[y][x] in [self.TILE_ROAD_V, self.TILE_ROAD_H, self.TILE_ROAD_INT]:
                    road_tiles.append((x, y))
        return road_tiles
    
    def get_random_road_position(self):
        """Get a random position on a road"""
        if not self.road_tiles:
            return (self.map_width // 2 * self.tile_size, 
                   self.map_height // 2 * self.tile_size)
        
        tile_x, tile_y = random.choice(self.road_tiles)
        # Add some randomness within the tile
        offset_x = random.randint(self.tile_size // 4, self.tile_size * 3 // 4)
        offset_y = random.randint(self.tile_size // 4, self.tile_size * 3 // 4)
        
        return (tile_x * self.tile_size + offset_x, 
               tile_y * self.tile_size + offset_y)
    
    def is_colliding(self, x, y, width, height):
        """Check if a position collides with a building"""
        # Get tile coordinates for all four corners
        half_w = width // 2
        half_h = height // 2
        
        corners = [
            (x - half_w, y - half_h),
            (x + half_w, y - half_h),
            (x - half_w, y + half_h),
            (x + half_w, y + half_h)
        ]
        
        for cx, cy in corners:
            tile_x = int(cx // self.tile_size)
            tile_y = int(cy // self.tile_size)
            
            # Check bounds
            if tile_x < 0 or tile_x >= self.map_width:
                return True
            if tile_y < 0 or tile_y >= self.map_height:
                return True
            
            # Check if it's a building
            if self.map_data[tile_y][tile_x] == self.TILE_BUILDING:
                return True
        
        return False
    
    def is_on_road(self, x, y):
        """Check if a position is on a road"""
        tile_x = int(x // self.tile_size)
        tile_y = int(y // self.tile_size)
        
        # Check bounds
        if tile_x < 0 or tile_x >= self.map_width:
            return False
        if tile_y < 0 or tile_y >= self.map_height:
            return False
        
        return self.map_data[tile_y][tile_x] in [self.TILE_ROAD_V, self.TILE_ROAD_H, self.TILE_ROAD_INT]
    
    def draw(self, screen, camera_x, camera_y):
        """Draw the visible portion of the map"""
        # Calculate which tiles are visible
        start_tile_x = max(0, int(camera_x // self.tile_size) - 1)
        start_tile_y = max(0, int(camera_y // self.tile_size) - 1)
        
        end_tile_x = min(self.map_width, 
                        int((camera_x + SCREEN_WIDTH) // self.tile_size) + 2)
        end_tile_y = min(self.map_height, 
                        int((camera_y + SCREEN_HEIGHT) // self.tile_size) + 2)
        
        # Draw visible tiles
        for y in range(start_tile_y, end_tile_y):
            for x in range(start_tile_x, end_tile_x):
                tile_type = self.map_data[y][x]
                screen_x = x * self.tile_size - camera_x
                screen_y = y * self.tile_size - camera_y
                
                screen.blit(self.tile_images[tile_type], (screen_x, screen_y))
    
    def get_pixel_size(self):
        """Get the total pixel size of the map"""
        return (self.map_width * self.tile_size, self.map_height * self.tile_size)
