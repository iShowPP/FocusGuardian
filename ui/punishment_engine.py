import pygame
import os
import random
import sys

def run_punishment_mode():
    pygame.init()
    
    # Setup full screen
    infoObject = pygame.display.Info()
    screen_width = infoObject.current_w
    screen_height = infoObject.current_h
    
    # Using NOFRAME to be aggressive but also standard FULLSCREEN works well
    screen = pygame.display.set_mode((screen_width, screen_height), pygame.FULLSCREEN)
    pygame.display.set_caption("ANTI-GRAVITY PUNISHMENT")
    
    clock = pygame.time.Clock()
    
    # Load images
    if getattr(sys, 'frozen', False):
        base_path = sys._MEIPASS
    else:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        base_path = os.path.abspath(os.path.join(current_dir, '..'))
        
    image_dir = os.path.join(base_path, 'assets', 'punishment_images')
    if not os.path.exists(image_dir):
        os.makedirs(image_dir)
        
    images = []
    
    # Debug logging
    with open("pygame_debug.log", "w") as f_log:
        f_log.write(f"Image dir resolved to: {image_dir}\n")
        if os.path.exists(image_dir):
            f_log.write(f"Files in dir: {os.listdir(image_dir)}\n")
        else:
            f_log.write("Image dir does not exist!\n")
            
        for f in os.listdir(image_dir):
            if f.endswith(('.png', '.jpg', '.jpeg')):
                try:
                    img_path = os.path.join(image_dir, f)
                    img = pygame.image.load(img_path).convert_alpha()
                    # Scale down if too big (max 300px)
                    w, h = img.get_size()
                    scale = min(1.0, 300/w, 300/h)
                    if scale < 1.0:
                        img = pygame.transform.scale(img, (int(w*scale), int(h*scale)))
                    images.append(img)
                    f_log.write(f"Successfully loaded {img_path}\n")
                except Exception as e:
                    f_log.write(f"Error loading {f}: {e}\n")
                    print(f"Error loading {f}: {e}")
                    
        if not images:
            f_log.write("No images loaded. Using dummy triangle.\n")
            # Create a dummy image (e.g., red warning triangle) if none exist
            surface = pygame.Surface((150, 150), pygame.SRCALPHA)
            pygame.draw.polygon(surface, (255, 0, 0), [(75, 0), (150, 150), (0, 150)])
            images.append(surface)
        
    class Particle:
        def __init__(self, img):
            self.img = img
            self.rect = self.img.get_rect()
            # Prevent spawning off screen right/bottom edges
            self.x = random.randint(0, max(1, screen_width - self.rect.width))
            self.y = random.randint(0, max(1, screen_height - self.rect.height))
            self.vx = random.choice([-15, -12, -8, 8, 12, 15])
            self.vy = random.choice([-15, -12, -8, 8, 12, 15])
            
        def update(self):
            self.x += self.vx
            self.y += self.vy
            
            # Proper collision to prevent getting trapped vibrating off-screen
            if self.x <= 0:
                self.x = 0
                self.vx *= -1
            elif self.x + self.rect.width >= screen_width:
                self.x = screen_width - self.rect.width
                self.vx *= -1
                
            if self.y <= 0:
                self.y = 0
                self.vy *= -1
            elif self.y + self.rect.height >= screen_height:
                self.y = screen_height - self.rect.height
                self.vy *= -1
                
        def draw(self, surf):
            surf.blit(self.img, (self.x, self.y))
            
    particles = []
    
    spawn_timer = 0
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                # To prevent easy escape, we might want to disable ESC but let's leave it for safety during dev
                if event.key == pygame.K_ESCAPE:
                    running = False

        # Spawn new particles rapidly
        spawn_timer += 1
        if spawn_timer >= 3: # Every 3 frames add a new one
            particles.append(Particle(random.choice(images)))
            spawn_timer = 0
            
        # Optional: cap particle count to maintain performance
        if len(particles) > 200:
            particles.pop(0)
            
        screen.fill((0, 0, 0)) # Black background
        
        for p in particles:
            p.update()
            p.draw(screen)
            
        # Draw aggressive text
        try:
            font = pygame.font.SysFont("impact", 120)
        except:
            font = pygame.font.Font(None, 120)
            
        text = font.render("PUT THE PHONE DOWN!", True, (255, 0, 0))
        text_rect = text.get_rect(center=(screen_width/2, screen_height/2))
        
        # Make the text shake
        shake_x = random.randint(-15, 15)
        shake_y = random.randint(-15, 15)
        screen.blit(text, (text_rect.x + shake_x, text_rect.y + shake_y))
        
        pygame.display.flip()
        clock.tick(60)
        
    pygame.quit()

if __name__ == "__main__":
    run_punishment_mode()
