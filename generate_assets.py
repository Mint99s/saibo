from PIL import Image, ImageDraw, ImageFont
import os

# Create assets directory if it doesn't exist
ASSETS_DIR = "assets"
if not os.path.exists(ASSETS_DIR):
    os.makedirs(ASSETS_DIR)

# Colors
NEON_PINK = (255, 20, 147)
NEON_BLUE = (0, 255, 255)
NEON_GREEN = (57, 255, 20)
NEON_YELLOW = (255, 255, 0)
NEON_PURPLE = (148, 0, 211)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
DARK_GRAY = (30, 30, 50)
CYBER_GRAY = (40, 40, 60)
ROAD_GRAY = (50, 50, 70)
SIDEWALK = (70, 70, 90)
TRAFFIC_LIGHT_RED = (255, 0, 0)
TRAFFIC_LIGHT_GREEN = (0, 255, 0)

def draw_glow(draw, x, y, radius, color, num_layers=3):
    """Draw a glowing effect"""
    for i in range(num_layers, 0, -1):
        alpha = int(50 / i)
        glow_color = (*color[:3], alpha)
        draw.ellipse([x - radius * i, y - radius * i, 
                      x + radius * i, y + radius * i], 
                     fill=glow_color)

def create_motorcycle():
    """Create motorcycle image with rider - high contrast version"""
    width, height = 80, 120
    img = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img, 'RGBA')
    
    # Bright glow effect first (for better visibility)
    draw_glow(draw, 40, 60, 55, NEON_BLUE, 3)
    draw_glow(draw, 40, 60, 45, NEON_PINK, 2)
    
    # Motorcycle body (bright high-contrast colors)
    # Main frame - use a brighter, more distinct color
    draw.rectangle([18, 28, 62, 92], fill=(10, 10, 30), outline=NEON_PINK, width=3)
    
    # Inner frame accent
    draw.rectangle([22, 32, 58, 88], fill=(20, 20, 50), outline=NEON_BLUE, width=1)
    
    # Front wheel - bright outline
    draw.ellipse([23, 8, 57, 42], fill=BLACK, outline=NEON_YELLOW, width=3)
    draw.ellipse([28, 13, 52, 37], fill=(10, 10, 20), outline=NEON_GREEN, width=1)
    # Wheel rim glow
    draw.ellipse([33, 18, 47, 32], fill=NEON_BLUE)
    
    # Rear wheel - bright outline
    draw.ellipse([23, 78, 57, 112], fill=BLACK, outline=NEON_YELLOW, width=3)
    draw.ellipse([28, 83, 52, 107], fill=(10, 10, 20), outline=NEON_GREEN, width=1)
    # Wheel rim glow
    draw.ellipse([33, 88, 47, 102], fill=NEON_BLUE)
    
    # Rider (bright, high-visibility colors)
    # Body - bright pink
    draw.ellipse([28, 38, 52, 62], fill=NEON_PINK, outline=WHITE, width=2)
    # Rider accent
    draw.ellipse([32, 42, 48, 58], fill=(200, 0, 100))
    
    # Head - bright blue
    draw.ellipse([31, 23, 49, 41], fill=NEON_BLUE, outline=WHITE, width=2)
    # Helmet visor - bright green
    draw.rectangle([33, 26, 47, 38], fill=NEON_GREEN, outline=WHITE, width=1)
    
    # Bright neon lights on bike (multiple for visibility)
    # Horizontal neon strip
    draw.line([18, 50, 62, 50], fill=NEON_PINK, width=4)
    # Vertical neon strip
    draw.line([40, 30, 40, 90], fill=NEON_BLUE, width=3)
    # Diagonal accent lights
    draw.line([22, 35, 35, 50], fill=NEON_GREEN, width=2)
    draw.line([58, 35, 45, 50], fill=NEON_GREEN, width=2)
    draw.line([22, 85, 35, 70], fill=NEON_YELLOW, width=2)
    draw.line([58, 85, 45, 70], fill=NEON_YELLOW, width=2)
    
    # Headlight (bright white)
    draw.ellipse([35, 5, 45, 15], fill=WHITE)
    draw_glow(draw, 40, 10, 15, WHITE, 1)
    
    # Taillights (bright red)
    draw.ellipse([30, 105, 38, 113], fill=(255, 0, 0))
    draw.ellipse([42, 105, 50, 113], fill=(255, 0, 0))
    draw_glow(draw, 34, 109, 10, (255, 0, 0), 1)
    draw_glow(draw, 46, 109, 10, (255, 0, 0), 1)
    
    img.save(os.path.join(ASSETS_DIR, "player_bike.png"))
    return img

def create_traffic_car():
    """Create traffic car image"""
    width, height = 100, 140
    img = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img, 'RGBA')
    
    # Car body
    draw.rectangle([20, 20, 80, 120], fill=DARK_GRAY, outline=NEON_YELLOW, width=2)
    
    # Windows
    draw.rectangle([30, 30, 70, 50], fill=NEON_BLUE)
    draw.rectangle([30, 70, 70, 90], fill=NEON_BLUE)
    
    # Headlights
    draw.ellipse([25, 15, 35, 25], fill=NEON_YELLOW)
    draw.ellipse([65, 15, 75, 25], fill=NEON_YELLOW)
    
    # Taillights
    draw.ellipse([25, 115, 35, 125], fill=TRAFFIC_LIGHT_RED)
    draw.ellipse([65, 115, 75, 125], fill=TRAFFIC_LIGHT_RED)
    
    # Wheels
    draw.rectangle([10, 30, 20, 50], fill=BLACK)
    draw.rectangle([80, 30, 90, 50], fill=BLACK)
    draw.rectangle([10, 90, 20, 110], fill=BLACK)
    draw.rectangle([80, 90, 90, 110], fill=BLACK)
    
    img.save(os.path.join(ASSETS_DIR, "traffic_car.png"))
    return img

def create_police_car():
    """Create police car image"""
    width, height = 100, 140
    img = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img, 'RGBA')
    
    # Police car body
    draw.rectangle([20, 20, 80, 120], fill=(30, 30, 60), outline=WHITE, width=2)
    
    # Police stripes
    draw.rectangle([20, 60, 80, 80], fill=WHITE)
    
    # Windows
    draw.rectangle([30, 30, 70, 50], fill=NEON_BLUE)
    draw.rectangle([30, 70, 70, 90], fill=NEON_BLUE)
    
    # Police lights (top)
    draw.rectangle([30, 15, 70, 25], fill=TRAFFIC_LIGHT_RED)
    draw.rectangle([50, 15, 70, 25], fill=NEON_BLUE)
    
    # Headlights
    draw.ellipse([25, 15, 35, 25], fill=NEON_YELLOW)
    draw.ellipse([65, 15, 75, 25], fill=NEON_YELLOW)
    
    # Wheels
    draw.rectangle([10, 30, 20, 50], fill=BLACK)
    draw.rectangle([80, 30, 90, 50], fill=BLACK)
    draw.rectangle([10, 90, 20, 110], fill=BLACK)
    draw.rectangle([80, 90, 90, 110], fill=BLACK)
    
    img.save(os.path.join(ASSETS_DIR, "police_car.png"))
    return img

def create_city_tiles():
    """Create city map tiles"""
    
    # Road tile (vertical)
    road_v = Image.new('RGBA', (80, 80), (0, 0, 0, 0))
    draw = ImageDraw.Draw(road_v)
    draw.rectangle([0, 0, 80, 80], fill=ROAD_GRAY)
    draw.line([40, 0, 40, 80], fill=NEON_YELLOW, width=3)
    road_v.save(os.path.join(ASSETS_DIR, "road_vertical.png"))
    
    # Road tile (horizontal)
    road_h = Image.new('RGBA', (80, 80), (0, 0, 0, 0))
    draw = ImageDraw.Draw(road_h)
    draw.rectangle([0, 0, 80, 80], fill=ROAD_GRAY)
    draw.line([0, 40, 80, 40], fill=NEON_YELLOW, width=3)
    road_h.save(os.path.join(ASSETS_DIR, "road_horizontal.png"))
    
    # Road tile (intersection)
    road_int = Image.new('RGBA', (80, 80), (0, 0, 0, 0))
    draw = ImageDraw.Draw(road_int)
    draw.rectangle([0, 0, 80, 80], fill=ROAD_GRAY)
    draw.line([40, 0, 40, 80], fill=NEON_YELLOW, width=3)
    draw.line([0, 40, 80, 40], fill=NEON_YELLOW, width=3)
    road_int.save(os.path.join(ASSETS_DIR, "road_intersection.png"))
    
    # Building tile
    building = Image.new('RGBA', (80, 80), (0, 0, 0, 0))
    draw = ImageDraw.Draw(building)
    draw.rectangle([0, 0, 80, 80], fill=CYBER_GRAY)
    
    # Windows (neon style)
    for i in range(4):
        for j in range(4):
            color = NEON_PINK if (i + j) % 2 == 0 else NEON_BLUE
            draw.rectangle([5 + i * 20, 5 + j * 20, 15 + i * 20, 15 + j * 20], fill=color)
    
    building.save(os.path.join(ASSETS_DIR, "building.png"))
    
    # Sidewalk tile
    sidewalk = Image.new('RGBA', (80, 80), (0, 0, 0, 0))
    draw = ImageDraw.Draw(sidewalk)
    draw.rectangle([0, 0, 80, 80], fill=SIDEWALK)
    
    # Some neon lights on sidewalk
    draw.rectangle([10, 10, 20, 70], fill=NEON_GREEN)
    draw.rectangle([60, 10, 70, 70], fill=NEON_BLUE)
    
    sidewalk.save(os.path.join(ASSETS_DIR, "sidewalk.png"))
    
    return {
        "road_vertical": road_v,
        "road_horizontal": road_h,
        "road_intersection": road_int,
        "building": building,
        "sidewalk": sidewalk
    }

def create_ui_buttons():
    """Create UI buttons"""
    buttons = {
        "start": {"text": "START", "color": NEON_GREEN},
        "pause": {"text": "PAUSE", "color": NEON_YELLOW},
        "resume": {"text": "RESUME", "color": NEON_GREEN},
        "restart": {"text": "RESTART", "color": NEON_BLUE},
        "quit": {"text": "QUIT", "color": NEON_PINK},
        "upgrade": {"text": "UPGRADE", "color": NEON_PURPLE},
        "speed": {"text": "SPEED +", "color": NEON_BLUE},
        "health": {"text": "HEALTH +", "color": NEON_GREEN},
        "armor": {"text": "ARMOR +", "color": NEON_PURPLE}
    }
    
    try:
        font = ImageFont.truetype("arial.ttf", 24)
    except:
        font = ImageFont.load_default()
    
    for name, info in buttons.items():
        width, height = 180, 60
        img = Image.new('RGBA', (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img, 'RGBA')
        
        # Button background
        draw.rectangle([0, 0, width, height], fill=DARK_GRAY, outline=info["color"], width=3)
        
        # Text
        text_bbox = draw.textbbox((0, 0), info["text"], font=font)
        text_width = text_bbox[2] - text_bbox[0]
        text_height = text_bbox[3] - text_bbox[1]
        text_x = (width - text_width) // 2
        text_y = (height - text_height) // 2
        draw.text((text_x, text_y), info["text"], fill=info["color"], font=font)
        
        img.save(os.path.join(ASSETS_DIR, f"btn_{name}.png"))
    
    return buttons

def create_coin():
    """Create coin image"""
    width, height = 40, 40
    img = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img, 'RGBA')
    
    # Outer circle
    draw.ellipse([5, 5, 35, 35], fill=NEON_YELLOW, outline=WHITE, width=2)
    
    # Inner design
    draw.ellipse([10, 10, 30, 30], fill=DARK_GRAY)
    draw.text((15, 12), "$", fill=NEON_YELLOW)
    
    img.save(os.path.join(ASSETS_DIR, "coin.png"))
    return img

def create_delivery_points():
    """Create pickup and delivery points"""
    # Pickup point (green)
    pickup = Image.new('RGBA', (60, 60), (0, 0, 0, 0))
    draw = ImageDraw.Draw(pickup, 'RGBA')
    draw.ellipse([5, 5, 55, 55], fill=NEON_GREEN, outline=WHITE, width=3)
    draw.text((20, 20), "P", fill=WHITE)
    pickup.save(os.path.join(ASSETS_DIR, "pickup_point.png"))
    
    # Delivery point (blue)
    delivery = Image.new('RGBA', (60, 60), (0, 0, 0, 0))
    draw = ImageDraw.Draw(delivery, 'RGBA')
    draw.ellipse([5, 5, 55, 55], fill=NEON_BLUE, outline=WHITE, width=3)
    draw.text((20, 20), "D", fill=WHITE)
    delivery.save(os.path.join(ASSETS_DIR, "delivery_point.png"))
    
    return pickup, delivery

def create_navigation_dot():
    """Create navigation dot"""
    width, height = 20, 20
    img = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img, 'RGBA')
    
    draw.ellipse([2, 2, 18, 18], fill=NEON_PINK, outline=WHITE, width=2)
    
    img.save(os.path.join(ASSETS_DIR, "nav_dot.png"))
    return img

def create_health_bar():
    """Create health bar elements"""
    # Full health bar background
    width, height = 200, 30
    img = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img, 'RGBA')
    draw.rectangle([0, 0, width, height], fill=DARK_GRAY, outline=NEON_PINK, width=2)
    img.save(os.path.join(ASSETS_DIR, "health_bg.png"))
    
    # Health bar fill (green)
    fill = Image.new('RGBA', (width - 4, height - 4), (0, 0, 0, 0))
    draw = ImageDraw.Draw(fill, 'RGBA')
    draw.rectangle([0, 0, width - 4, height - 4], fill=NEON_GREEN)
    fill.save(os.path.join(ASSETS_DIR, "health_fill.png"))
    
    return img, fill

def main():
    """Generate all assets"""
    print("Generating game assets...")
    
    # Create motorcycle
    print("Creating motorcycle...")
    create_motorcycle()
    
    # Create traffic car
    print("Creating traffic car...")
    create_traffic_car()
    
    # Create police car
    print("Creating police car...")
    create_police_car()
    
    # Create city tiles
    print("Creating city tiles...")
    create_city_tiles()
    
    # Create UI buttons
    print("Creating UI buttons...")
    create_ui_buttons()
    
    # Create coin
    print("Creating coin...")
    create_coin()
    
    # Create delivery points
    print("Creating delivery points...")
    create_delivery_points()
    
    # Create navigation dot
    print("Creating navigation dot...")
    create_navigation_dot()
    
    # Create health bar
    print("Creating health bar...")
    create_health_bar()
    
    print(f"All assets generated successfully in {ASSETS_DIR}/ directory!")
    return True

if __name__ == "__main__":
    main()
