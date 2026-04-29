import pygame
from config import *

class Button:
    def __init__(self, x, y, image_path, action=None):
        self.x = x
        self.y = y
        self.image = pygame.image.load(image_path).convert_alpha()
        self.rect = self.image.get_rect(topleft=(x, y))
        self.action = action
        self.hovered = False
    
    def draw(self, screen):
        # Draw hover effect
        if self.hovered:
            # Create a glow effect
            glow_surface = pygame.Surface((self.rect.width + 10, self.rect.height + 10), pygame.SRCALPHA)
            pygame.draw.rect(glow_surface, (255, 20, 147, 100), 
                           (0, 0, self.rect.width + 10, self.rect.height + 10), 
                           border_radius=5)
            screen.blit(glow_surface, (self.x - 5, self.y - 5))
        
        screen.blit(self.image, self.rect)
    
    def check_hover(self, mouse_pos):
        self.hovered = self.rect.collidepoint(mouse_pos)
        return self.hovered
    
    def check_click(self, mouse_pos, mouse_pressed):
        if self.rect.collidepoint(mouse_pos) and mouse_pressed[0]:
            if self.action:
                return self.action()
            return True
        return False

class UIManager:
    def __init__(self, screen):
        self.screen = screen
        self.font = pygame.font.Font(None, FONT_SIZE)
        self.font_large = pygame.font.Font(None, FONT_SIZE_LARGE)
        
        # Game state
        self.game_state = "menu"  # menu, playing, paused, upgrade, game_over, victory
        
        # Load button images
        self.buttons = {
            "start": Button(SCREEN_WIDTH // 2 - 90, 300, "assets/btn_start.png", 
                          lambda: "playing"),
            "pause": Button(SCREEN_WIDTH - 200, 10, "assets/btn_pause.png", 
                          lambda: "paused"),
            "resume": Button(SCREEN_WIDTH // 2 - 90, 550, "assets/btn_resume.png", 
                           lambda: "playing"),
            "restart": Button(SCREEN_WIDTH // 2 - 90, 450, "assets/btn_restart.png", 
                            lambda: "restart"),
            "quit": Button(SCREEN_WIDTH // 2 - 90, 650, "assets/btn_quit.png", 
                         lambda: "quit"),
            "upgrade": Button(SCREEN_WIDTH - 200, SCREEN_HEIGHT - 80, "assets/btn_upgrade.png", 
                            lambda: "upgrade"),
            "speed": Button(SCREEN_WIDTH // 2 - 90, 250, "assets/btn_speed.png", 
                          lambda: "upgrade_speed"),
            "health": Button(SCREEN_WIDTH // 2 - 90, 350, "assets/btn_health.png", 
                           lambda: "upgrade_health"),
            "armor": Button(SCREEN_WIDTH // 2 - 90, 450, "assets/btn_armor.png", 
                          lambda: "upgrade_armor"),
        }
        
        # Load UI elements
        self.health_bg = pygame.image.load("assets/health_bg.png").convert_alpha()
        self.health_fill = pygame.image.load("assets/health_fill.png").convert_alpha()
        self.coin_image = pygame.image.load("assets/coin.png").convert_alpha()
        self.coin_image = pygame.transform.scale(self.coin_image, (30, 30))
        
        # Notification system
        self.notifications = []
        self.notification_duration = 120  # frames
    
    def add_notification(self, text, color=NEON_GREEN):
        """Add a notification to display"""
        self.notifications.append({
            "text": text,
            "color": color,
            "timer": self.notification_duration
        })
    
    def update_notifications(self):
        """Update notification timers"""
        self.notifications = [
            n for n in self.notifications 
            if n["timer"] > 0
        ]
        for notification in self.notifications:
            notification["timer"] -= 1
    
    def draw_notifications(self):
        """Draw active notifications"""
        y_offset = 150
        for notification in self.notifications:
            alpha = min(255, notification["timer"] * 2)
            text_surface = self.font.render(notification["text"], True, notification["color"])
            text_surface.set_alpha(alpha)
            
            # Center on screen
            x = SCREEN_WIDTH // 2 - text_surface.get_width() // 2
            self.screen.blit(text_surface, (x, y_offset))
            y_offset += 40
    
    def draw_health_bar(self, health, max_health):
        """Draw health bar"""
        x = 20
        y = 60
        bar_width = 200
        bar_height = 30
        
        # Background
        self.screen.blit(self.health_bg, (x, y))
        
        # Fill
        health_percent = max(0, health / max_health)
        fill_width = int((bar_width - 4) * health_percent)
        
        if fill_width > 0:
            # Choose color based on health
            if health_percent > 0.5:
                color = NEON_GREEN
            elif health_percent > 0.25:
                color = NEON_YELLOW
            else:
                color = NEON_PINK
            
            fill_surface = pygame.Surface((fill_width, bar_height - 4))
            fill_surface.fill(color)
            self.screen.blit(fill_surface, (x + 2, y + 2))
        
        # Text
        health_text = f"HP: {int(health)}/{max_health}"
        text_surface = self.font.render(health_text, True, WHITE)
        self.screen.blit(text_surface, (x, y + bar_height + 5))
    
    def draw_coins(self, coins):
        """Draw coin counter"""
        x = 20
        y = 20
        
        # Coin icon
        self.screen.blit(self.coin_image, (x, y))
        
        # Coin text
        coin_text = str(coins)
        text_surface = self.font.render(coin_text, True, NEON_YELLOW)
        self.screen.blit(text_surface, (x + 40, y + 5))
    
    def draw_mission_info(self, mission, player_x, player_y):
        """Draw mission information"""
        if not mission.has_mission:
            text = "Press [M] to accept mission"
            text_surface = self.font.render(text, True, NEON_BLUE)
            self.screen.blit(text_surface, (SCREEN_WIDTH // 2 - text_surface.get_width() // 2, 20))
            return
        
        # Time remaining
        time_text = f"TIME: {int(mission.time_remaining)}s"
        time_color = NEON_GREEN if mission.time_remaining > 15 else NEON_PINK
        time_surface = self.font.render(time_text, True, time_color)
        self.screen.blit(time_surface, (SCREEN_WIDTH - 150, 60))
        
        # Mission status
        if mission.picked_up:
            status_text = "DELIVER PACKAGE!"
            status_color = NEON_BLUE
        else:
            status_text = "PICK UP PACKAGE!"
            status_color = NEON_GREEN
        
        status_surface = self.font_large.render(status_text, True, status_color)
        self.screen.blit(status_surface, 
                        (SCREEN_WIDTH // 2 - status_surface.get_width() // 2, 20))
        
        # Distance to target
        distance = mission.get_distance_to_target(player_x, player_y)
        dist_text = f"DISTANCE: {int(distance)}m"
        dist_surface = self.font.render(dist_text, True, WHITE)
        self.screen.blit(dist_surface, (SCREEN_WIDTH - 150, 90))
    
    def draw_upgrade_info(self, player):
        """Draw upgrade information in upgrade menu"""
        # Title
        title = self.font_large.render("UPGRADE SHOP", True, NEON_PURPLE)
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 100))
        
        # Coins
        coin_text = f"COINS: {player.coins}"
        coin_surface = self.font.render(coin_text, True, NEON_YELLOW)
        self.screen.blit(coin_surface, (SCREEN_WIDTH // 2 - coin_surface.get_width() // 2, 160))
        
        # Current levels
        stats = [
            f"SPEED LEVEL: {player.speed_level}",
            f"HEALTH LEVEL: {player.health_level}",
            f"ARMOR LEVEL: {player.armor_level}",
        ]
        
        y_offset = 520
        for stat in stats:
            stat_surface = self.font.render(stat, True, WHITE)
            self.screen.blit(stat_surface, 
                           (SCREEN_WIDTH // 2 - stat_surface.get_width() // 2, y_offset))
            y_offset += 40
        
        # Cost info
        costs = [
            f"SPEED COST: {UPGRADE_SPEED_COST}",
            f"HEALTH COST: {UPGRADE_HEALTH_COST}",
            f"ARMOR COST: {UPGRADE_ARMOR_COST}",
        ]
        
        y_offset = 200
        for i, cost in enumerate(costs):
            cost_surface = self.font.render(cost, True, NEON_BLUE)
            # Position next to each button
            if i == 0:
                x = SCREEN_WIDTH // 2 + 110
                y = 250
            elif i == 1:
                x = SCREEN_WIDTH // 2 + 110
                y = 350
            else:
                x = SCREEN_WIDTH // 2 + 110
                y = 450
            
            self.screen.blit(cost_surface, (x, y))
    
    def draw_game_over(self, score, missions_completed):
        """Draw game over screen"""
        # Overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        # Title
        title = self.font_large.render("GAME OVER", True, NEON_PINK)
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 150))
        
        # Stats
        stats = [
            f"FINAL SCORE: {score}",
            f"MISSIONS COMPLETED: {missions_completed}",
        ]
        
        y_offset = 250
        for stat in stats:
            stat_surface = self.font.render(stat, True, WHITE)
            self.screen.blit(stat_surface, 
                           (SCREEN_WIDTH // 2 - stat_surface.get_width() // 2, y_offset))
            y_offset += 50
    
    def draw_victory(self, score, missions_completed):
        """Draw victory screen"""
        # Overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        # Title
        title = self.font_large.render("MISSION COMPLETE!", True, NEON_GREEN)
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 150))
        
        # Stats
        stats = [
            f"FINAL SCORE: {score}",
            f"MISSIONS COMPLETED: {missions_completed}",
        ]
        
        y_offset = 250
        for stat in stats:
            stat_surface = self.font.render(stat, True, WHITE)
            self.screen.blit(stat_surface, 
                           (SCREEN_WIDTH // 2 - stat_surface.get_width() // 2, y_offset))
            y_offset += 50
    
    def draw_menu(self):
        """Draw main menu"""
        # Background
        self.screen.fill(DARK_GRAY)
        
        # Title
        title = self.font_large.render("CYBERPUNK DELIVERY RIDER", True, NEON_PINK)
        subtitle = self.font.render("Navigate the neon city, deliver packages!", True, NEON_BLUE)
        
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 100))
        self.screen.blit(subtitle, (SCREEN_WIDTH // 2 - subtitle.get_width() // 2, 160))
        
        # Controls info
        controls = [
            "W / UP ARROW - Accelerate",
            "S / DOWN ARROW - Brake/Reverse",
            "A / LEFT ARROW - Turn Left",
            "D / RIGHT ARROW - Turn Right",
            "M - Accept Mission",
            "ESC - Pause",
        ]
        
        y_offset = 600
        for control in controls:
            ctrl_surface = self.font.render(control, True, WHITE)
            self.screen.blit(ctrl_surface, 
                           (SCREEN_WIDTH // 2 - ctrl_surface.get_width() // 2, y_offset))
            y_offset += 30
    
    def draw_pause_menu(self):
        """Draw pause menu overlay"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(150)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        title = self.font_large.render("PAUSED", True, NEON_YELLOW)
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 200))
    
    def handle_input(self, mouse_pos, mouse_pressed, keys):
        """Handle UI input"""
        result = None
        
        # Update hover states
        for button in self.buttons.values():
            button.check_hover(mouse_pos)
        
        # Check button clicks based on game state
        if self.game_state == "menu":
            if self.buttons["start"].check_click(mouse_pos, mouse_pressed):
                result = "playing"
        
        elif self.game_state == "playing":
            if self.buttons["pause"].check_click(mouse_pos, mouse_pressed):
                result = "paused"
            if self.buttons["upgrade"].check_click(mouse_pos, mouse_pressed):
                result = "upgrade"
        
        elif self.game_state == "paused":
            if self.buttons["resume"].check_click(mouse_pos, mouse_pressed):
                result = "playing"
            if self.buttons["quit"].check_click(mouse_pos, mouse_pressed):
                result = "quit"
        
        elif self.game_state == "upgrade":
            if self.buttons["speed"].check_click(mouse_pos, mouse_pressed):
                result = "upgrade_speed"
            if self.buttons["health"].check_click(mouse_pos, mouse_pressed):
                result = "upgrade_health"
            if self.buttons["armor"].check_click(mouse_pos, mouse_pressed):
                result = "upgrade_armor"
            if self.buttons["resume"].check_click(mouse_pos, mouse_pressed):
                result = "playing"
        
        elif self.game_state in ["game_over", "victory"]:
            if self.buttons["restart"].check_click(mouse_pos, mouse_pressed):
                result = "restart"
            if self.buttons["quit"].check_click(mouse_pos, mouse_pressed):
                result = "quit"
        
        return result
    
    def draw_buttons(self):
        """Draw appropriate buttons based on game state"""
        if self.game_state == "menu":
            self.buttons["start"].draw(self.screen)
        
        elif self.game_state == "playing":
            self.buttons["pause"].draw(self.screen)
            self.buttons["upgrade"].draw(self.screen)
        
        elif self.game_state == "paused":
            self.draw_pause_menu()
            # Temporarily move resume button for pause menu
            original_resume_x = self.buttons["resume"].x
            original_resume_y = self.buttons["resume"].y
            self.buttons["resume"].x = SCREEN_WIDTH // 2 - 90
            self.buttons["resume"].y = 350
            self.buttons["resume"].rect.topleft = (self.buttons["resume"].x, self.buttons["resume"].y)
            
            self.buttons["resume"].draw(self.screen)
            self.buttons["quit"].draw(self.screen)
            
            # Restore original position
            self.buttons["resume"].x = original_resume_x
            self.buttons["resume"].y = original_resume_y
            self.buttons["resume"].rect.topleft = (self.buttons["resume"].x, self.buttons["resume"].y)
        
        elif self.game_state == "upgrade":
            # Draw overlay
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(200)
            overlay.fill(BLACK)
            self.screen.blit(overlay, (0, 0))
            
            # Draw upgrade info
            # (This will be called separately from main.py)
            
            # Draw upgrade buttons
            self.buttons["speed"].draw(self.screen)
            self.buttons["health"].draw(self.screen)
            self.buttons["armor"].draw(self.screen)
            self.buttons["resume"].draw(self.screen)
        
        elif self.game_state in ["game_over", "victory"]:
            self.buttons["restart"].draw(self.screen)
            self.buttons["quit"].draw(self.screen)
