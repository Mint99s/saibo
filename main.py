import pygame
import sys
import random
from config import *
from player import Player
from map_manager import MapManager
from traffic import TrafficManager
from police import PoliceManager
from mission import Mission
from ui_manager import UIManager

class Game:
    def __init__(self):
        # Initialize Pygame
        pygame.init()
        
        # Create screen
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Cyberpunk Delivery Rider")
        
        # Clock for FPS control
        self.clock = pygame.time.Clock()
        self.dt = 0
        
        # Game state
        self.game_state = "menu"
        self.running = True
        
        # Score tracking
        self.score = 0
        self.missions_completed = 0
        
        # Initialize game objects
        self._init_game()
        
        # UI Manager
        self.ui_manager = UIManager(self.screen)
    
    def _init_game(self):
        """Initialize or reset game objects"""
        # Map manager
        self.map_manager = MapManager()
        
        # Player (spawn on a road)
        player_x, player_y = self.map_manager.get_random_road_position()
        self.player = Player(player_x, player_y)
        
        # Traffic manager
        self.traffic_manager = TrafficManager(self.map_manager)
        
        # Police manager
        self.police_manager = PoliceManager(self.map_manager)
        
        # Mission system
        self.mission = Mission(self.map_manager)
        
        # Camera
        self.camera_x = 0
        self.camera_y = 0
        
        # Collision cooldown (to prevent rapid damage)
        self.collision_cooldown = 0
        self.police_collision_cooldown = 0
        
        # Reset score tracking
        self.score = 0
        self.missions_completed = 0
    
    def _update_camera(self):
        """Update camera to follow player"""
        # Center camera on player
        target_x = self.player.x - SCREEN_WIDTH // 2
        target_y = self.player.y - SCREEN_HEIGHT // 2
        
        # Smooth camera movement
        self.camera_x += (target_x - self.camera_x) * 0.1
        self.camera_y += (target_y - self.camera_y) * 0.1
        
        # Keep camera within map bounds
        map_width, map_height = self.map_manager.get_pixel_size()
        self.camera_x = max(0, min(self.camera_x, map_width - SCREEN_WIDTH))
        self.camera_y = max(0, min(self.camera_y, map_height - SCREEN_HEIGHT))
    
    def _check_collisions(self):
        """Check for collisions"""
        player_rect = self.player.get_rect()
        
        # Traffic collisions
        if self.collision_cooldown <= 0:
            for car in self.traffic_manager.get_traffic_cars():
                if player_rect.colliderect(car.get_rect()):
                    # Take damage
                    if self.player.take_damage(COLLISION_DAMAGE):
                        self.game_state = "game_over"
                        self.ui_manager.game_state = "game_over"
                    else:
                        self.ui_manager.add_notification("HIT TRAFFIC! -10 HP", NEON_PINK)
                    self.collision_cooldown = 60
                    break
        
        # Police collisions
        if self.police_collision_cooldown <= 0:
            for car in self.police_manager.get_police_cars():
                if car.is_chasing and player_rect.colliderect(car.get_rect()):
                    # Take more damage from police
                    if self.player.take_damage(POLICE_COLLISION_DAMAGE):
                        self.game_state = "game_over"
                        self.ui_manager.game_state = "game_over"
                    else:
                        self.ui_manager.add_notification("POLICE HIT! -20 HP", NEON_PINK)
                    self.police_collision_cooldown = 90
                    break
        
        # Update cooldowns
        if self.collision_cooldown > 0:
            self.collision_cooldown -= 1
        if self.police_collision_cooldown > 0:
            self.police_collision_cooldown -= 1
    
    def _spawn_coins(self):
        """Spawn coins occasionally"""
        if random.random() < 0.005:  # 0.5% chance each frame
            x, y = self.map_manager.get_random_road_position()
            # Add coins directly to player for simplicity
            # In a more complex game, we'd have coin objects to collect
            pass
    
    def handle_events(self):
        """Handle game events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            # Key press events
            if event.type == pygame.KEYDOWN:
                # ESC to pause
                if event.key == pygame.K_ESCAPE:
                    if self.game_state == "playing":
                        self.game_state = "paused"
                        self.ui_manager.game_state = "paused"
                    elif self.game_state == "paused":
                        self.game_state = "playing"
                        self.ui_manager.game_state = "playing"
                
                # M to accept mission
                if event.key == pygame.K_m and self.game_state == "playing":
                    if not self.mission.has_mission:
                        player_x, player_y = self.player.get_position()
                        self.mission.generate_mission(player_x, player_y)
                        self.ui_manager.add_notification("NEW MISSION ACCEPTED!", NEON_BLUE)
        
        # Get mouse input
        mouse_pos = pygame.mouse.get_pos()
        mouse_pressed = pygame.mouse.get_pressed()
        
        # Handle UI input
        ui_result = self.ui_manager.handle_input(mouse_pos, mouse_pressed, None)
        
        if ui_result:
            if ui_result == "playing":
                self.game_state = "playing"
                self.ui_manager.game_state = "playing"
            
            elif ui_result == "paused":
                self.game_state = "paused"
                self.ui_manager.game_state = "paused"
            
            elif ui_result == "quit":
                self.running = False
            
            elif ui_result == "restart":
                self._init_game()
                self.game_state = "playing"
                self.ui_manager.game_state = "playing"
            
            elif ui_result == "upgrade":
                self.game_state = "upgrade"
                self.ui_manager.game_state = "upgrade"
            
            elif ui_result == "upgrade_speed":
                if self.player.upgrade_speed():
                    self.ui_manager.add_notification("SPEED UPGRADED!", NEON_BLUE)
                    self.score += 10
            
            elif ui_result == "upgrade_health":
                if self.player.upgrade_health():
                    self.ui_manager.add_notification("HEALTH UPGRADED!", NEON_GREEN)
                    self.score += 10
            
            elif ui_result == "upgrade_armor":
                if self.player.upgrade_armor():
                    self.ui_manager.add_notification("ARMOR UPGRADED!", NEON_PURPLE)
                    self.score += 10
    
    def update(self):
        """Update game state"""
        if self.game_state != "playing":
            self.ui_manager.update_notifications()
            return
        
        # Get keyboard input
        keys = pygame.key.get_pressed()
        
        # Update player
        self.player.update(keys, self.map_manager)
        
        # Update traffic
        self.traffic_manager.update()
        
        # Update police
        player_x, player_y = self.player.get_position()
        self.police_manager.update(player_x, player_y)
        
        # Update mission
        mission_result = self.mission.update(self.dt, player_x, player_y)
        
        if mission_result:
            if mission_result == "picked_up":
                self.ui_manager.add_notification("PACKAGE PICKED UP! +10s", NEON_GREEN)
                self.player.add_coins(MISSION_PICKUP_REWARD)
                self.score += 20
            
            elif mission_result == "failed":
                self.ui_manager.add_notification("MISSION FAILED - TIME OUT!", NEON_PINK)
            
            elif isinstance(mission_result, tuple) and mission_result[0] == "delivered":
                reward = mission_result[1]
                self.player.add_coins(reward)
                self.score += 100
                self.missions_completed += 1
                self.ui_manager.add_notification(f"DELIVERED! +{reward} COINS", NEON_BLUE)
                
                # Check for victory condition
                if self.missions_completed >= 5:
                    self.game_state = "victory"
                    self.ui_manager.game_state = "victory"
        
        # Update camera
        self._update_camera()
        
        # Check collisions
        self._check_collisions()
        
        # Spawn coins
        self._spawn_coins()
        
        # Update notifications
        self.ui_manager.update_notifications()
    
    def draw(self):
        """Draw everything"""
        # Clear screen
        self.screen.fill(DARK_GRAY)
        
        if self.game_state == "menu":
            self.ui_manager.draw_menu()
        
        elif self.game_state in ["playing", "paused"]:
            # Draw map
            self.map_manager.draw(self.screen, self.camera_x, self.camera_y)
            
            # Draw mission points
            self.mission.draw(self.screen, self.camera_x, self.camera_y)
            
            # Draw traffic
            self.traffic_manager.draw(self.screen, self.camera_x, self.camera_y)
            
            # Draw police
            self.police_manager.draw(self.screen, self.camera_x, self.camera_y)
            
            # Draw player
            self.player.draw(self.screen, self.camera_x, self.camera_y)
            
            # Draw HUD
            self.ui_manager.draw_health_bar(self.player.health, self.player.max_health)
            self.ui_manager.draw_coins(self.player.coins)
            
            # Draw mission info
            player_x, player_y = self.player.get_position()
            self.ui_manager.draw_mission_info(self.mission, player_x, player_y)
            
            # Draw score
            score_text = f"SCORE: {self.score}"
            score_surface = self.ui_manager.font.render(score_text, True, NEON_YELLOW)
            self.screen.blit(score_surface, (SCREEN_WIDTH - 150, 20))
            
            # Draw missions completed
            mission_text = f"MISSIONS: {self.missions_completed}/5"
            mission_surface = self.ui_manager.font.render(mission_text, True, NEON_GREEN)
            self.screen.blit(mission_surface, (20, 130))
            
            # Draw police warning if chasing
            if self.police_manager.is_any_chasing():
                warning_text = "POLICE CHASING!"
                warning_surface = self.ui_manager.font_large.render(warning_text, True, NEON_PINK)
                # Flash effect
                if pygame.time.get_ticks() % 1000 < 500:
                    self.screen.blit(warning_surface, 
                                   (SCREEN_WIDTH // 2 - warning_surface.get_width() // 2, 70))
        
        elif self.game_state == "upgrade":
            self.ui_manager.draw_upgrade_info(self.player)
        
        elif self.game_state == "game_over":
            self.ui_manager.draw_game_over(self.score, self.missions_completed)
        
        elif self.game_state == "victory":
            self.ui_manager.draw_victory(self.score, self.missions_completed)
        
        # Draw UI buttons
        self.ui_manager.draw_buttons()
        
        # Draw notifications
        self.ui_manager.draw_notifications()
        
        # Update display
        pygame.display.flip()
    
    def run(self):
        """Main game loop"""
        while self.running:
            # Calculate delta time
            self.dt = self.clock.tick(FPS) / 1000.0
            
            # Handle events
            self.handle_events()
            
            # Update game
            self.update()
            
            # Draw
            self.draw()
        
        # Quit Pygame
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()
