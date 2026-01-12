from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import math


camera_pos = (0, -800, 600)
camera_angle = 270  
camera_distance = 1000  
camera_height = 600 
camera_mode = "third_person"  
default_camera_pos = (0, -800, 600)  
default_camera_angle = 270
default_camera_distance = 1000
default_camera_height = 600

fovY = 60
GRID_LENGTH = 600


archer_angle = 0
castle_health = 3000
max_castle_health = 3000
score = 0
wave = 1
game_over = False
game_won = False
cheat_mode = False


enemies = []
enemy_spawn_timer = 0
enemy_spawn_interval = 180
game_time = 0
speed_multiplier = 1.0


arrows = []
selected_enemy = None
mouse_x = 500
mouse_y = 400
target_enemy = None


tower_archers = []
tower_arrows = []


main_archer_shoot_timer = 0
main_archer_shoot_interval = 30  


SPAWN_POINTS = [
    (0, 800, 0, 'north'),
    (0, -800, 0, 'south'),
    (800, 0, 0, 'east'),
    (-800, 0, 0, 'west'),
    (700, 700, 0, 'northeast'),
    (-700, 700, 0, 'northwest'),
    (700, -700, 0, 'southeast'),
    (-700, -700, 0, 'southwest')
]


class Enemy:
    def __init__(self, x, y, z, enemy_type, path_direction):
        self.x = x
        self.y = y
        self.z = z
        self.enemy_type = enemy_type
        self.path_direction = path_direction
        self.alive = True
        self.selected = False
        
        if enemy_type == 'soldier':
            self.speed = 0.8
            self.max_health = 100
            self.health = 100
            self.size = 20
            self.score_value = 10
        elif enemy_type == 'horse':
            self.speed = 1.5
            self.max_health = 80
            self.health = 80
            self.size = 25
            self.score_value = 15
        elif enemy_type == 'dragon':
            self.speed = 0.6
            self.max_health = 150
            self.health = 150
            self.size = 35
            self.z = 100
            self.score_value = 25
        elif enemy_type == 'giant':
            self.speed = 0.4
            self.max_health = 300
            self.health = 300
            self.size = 50
            self.score_value = 50
    
    def move(self):
        global castle_health, game_over, cheat_mode
        if not self.alive:
            return
        
        dx = 0 - self.x
        dy = 0 - self.y
        distance = math.sqrt(dx**2 + dy**2)
        
        if distance < 150:
            self.alive = False
            
            if not cheat_mode:
                castle_health -= 50
                if castle_health <= 0:
                    castle_health = 0
                    game_over = True
            return
        
        if distance > 0:
            self.x += (dx / distance) * self.speed
            self.y += (dy / distance) * self.speed
            
            if self.enemy_type == 'dragon':
                self.z = 100 + math.sin(game_time * 0.05) * 20
    
    def take_damage(self, damage):
        global score
        self.health -= damage
        if self.health <= 0:
            self.alive = False
            score += self.score_value
    
    def draw(self):
        if not self.alive:
            return
        
        glPushMatrix()
        glTranslatef(self.x, self.y, self.z)
        
        if self.selected:
            glPushMatrix()
            glTranslatef(0, 0, self.size * 1.8)
            glColor3f(1, 1, 0)
            glPointSize(20)
            glBegin(GL_POINTS)
            glVertex3f(0, 0, 0)
            glEnd()
            
            glTranslatef(0, 0, 5)
            glColor3f(1, 0.8, 0)
            glPointSize(15)
            glBegin(GL_POINTS)
            glVertex3f(0, 0, 0)
            glEnd()
            glPopMatrix()
        
        if self.enemy_type == 'soldier':
            self.draw_soldier()
        elif self.enemy_type == 'horse':
            self.draw_horse()
        elif self.enemy_type == 'dragon':
            self.draw_dragon()
        elif self.enemy_type == 'giant':
            self.draw_giant()
        
        self.draw_health_bar()
        
        glPopMatrix()
    
    def draw_soldier(self):
        glColor3f(0.8, 0.2, 0.2)
        glScalef(0.7, 0.7, 1.2)
        glutSolidCube(self.size)
        glScalef(1/0.7, 1/0.7, 1/1.2)
        
        glTranslatef(0, 0, self.size * 0.7)
        glColor3f(1, 0.8, 0.6)
        gluSphere(gluNewQuadric(), self.size * 0.35, 8, 8)
        glTranslatef(0, 0, -self.size * 0.7)
        
        glTranslatef(0, 0, self.size * 0.9)
        glColor3f(0.5, 0.5, 0.5)
        gluSphere(gluNewQuadric(), self.size * 0.38, 8, 8)
        glTranslatef(0, 0, -self.size * 0.9)
        
        glTranslatef(self.size * 0.5, 0, 0)
        glColor3f(0.3, 0.3, 0.7)
        glScalef(0.1, 0.6, 0.8)
        glutSolidCube(self.size)
    
    def draw_horse(self):
        glColor3f(0.4, 0.25, 0.1)
        glScalef(1.2, 0.6, 0.8)
        glutSolidCube(self.size)
        glScalef(1/1.2, 1/0.6, 1/0.8)
        
        glTranslatef(self.size * 0.8, 0, self.size * 0.3)
        glColor3f(0.35, 0.2, 0.08)
        glScalef(0.6, 0.4, 0.5)
        glutSolidCube(self.size * 0.8)
        glScalef(1/0.6, 1/0.4, 1/0.5)
        glTranslatef(-self.size * 0.8, 0, -self.size * 0.3)
        
        glTranslatef(0, 0, self.size * 0.7)
        glColor3f(0.2, 0.5, 0.2)
        glScalef(0.5, 0.5, 0.8)
        glutSolidCube(self.size * 0.9)
        glScalef(1/0.5, 1/0.5, 1/0.8)
        
        glTranslatef(0, 0, self.size * 0.6)
        glColor3f(1, 0.8, 0.6)
        gluSphere(gluNewQuadric(), self.size * 0.25, 8, 8)
    
    def draw_dragon(self):
        glColor3f(0.6, 0.1, 0.8)
        glScalef(1.5, 0.8, 0.8)
        glutSolidCube(self.size)
        glScalef(1/1.5, 1/0.8, 1/0.8)
        
        glTranslatef(self.size * 0.9, 0, self.size * 0.2)
        glColor3f(0.7, 0.15, 0.9)
        glScalef(0.8, 0.6, 0.6)
        glutSolidCube(self.size * 0.9)
        glScalef(1/0.8, 1/0.6, 1/0.6)
        glTranslatef(-self.size * 0.9, 0, -self.size * 0.2)
        
        glPushMatrix()
        glTranslatef(-self.size * 0.3, self.size * 0.8, self.size * 0.2)
        glRotatef(30, 1, 0, 0)
        glColor3f(0.5, 0.1, 0.6)
        glScalef(0.1, 1.5, 0.8)
        glutSolidCube(self.size * 0.8)
        glPopMatrix()
        
        glPushMatrix()
        glTranslatef(-self.size * 0.3, -self.size * 0.8, self.size * 0.2)
        glRotatef(-30, 1, 0, 0)
        glColor3f(0.5, 0.1, 0.6)
        glScalef(0.1, 1.5, 0.8)
        glutSolidCube(self.size * 0.8)
        glPopMatrix()
        
        glTranslatef(-self.size * 1.2, 0, 0)
        glColor3f(0.55, 0.12, 0.7)
        glRotatef(90, 0, 1, 0)
        gluCylinder(gluNewQuadric(), self.size * 0.3, self.size * 0.1, self.size * 1.2, 8, 8)
    
    def draw_giant(self):
        glColor3f(0.5, 0.3, 0.15)
        glScalef(1.2, 1.2, 1.5)
        glutSolidCube(self.size)
        glScalef(1/1.2, 1/1.2, 1/1.5)
        
        glTranslatef(0, 0, self.size * 0.9)
        glColor3f(0.9, 0.7, 0.5)
        gluSphere(gluNewQuadric(), self.size * 0.45, 10, 10)
        glTranslatef(0, 0, -self.size * 0.9)
        
        glTranslatef(self.size * 0.7, 0, self.size * 0.3)
        glColor3f(0.4, 0.25, 0.1)
        glScalef(0.3, 0.3, 1.2)
        glutSolidCube(self.size * 0.8)
        glScalef(1/0.3, 1/0.3, 1/1.2)
        glTranslatef(-self.size * 0.7, 0, -self.size * 0.3)
        
        glTranslatef(-self.size * 0.7, 0, self.size * 0.3)
        glColor3f(0.4, 0.25, 0.1)
        glScalef(0.3, 0.3, 1.2)
        glutSolidCube(self.size * 0.8)
        glScalef(1/0.3, 1/0.3, 1/1.2)
        glTranslatef(self.size * 0.7, 0, -self.size * 0.3)
        
        glTranslatef(0, 0, -self.size * 0.6)
        glColor3f(0.45, 0.28, 0.12)
        glScalef(0.4, 0.4, 1.0)
        glutSolidCube(self.size * 0.7)
    
    def draw_health_bar(self):
        if self.health >= self.max_health:
            return
        
        bar_width = self.size * 1.5
        bar_height = 5
        health_percent = self.health / self.max_health
        
        glPushMatrix()
        glTranslatef(0, 0, self.size * 2)
        
        glBegin(GL_QUADS)
        glColor3f(0.8, 0, 0)
        glVertex3f(-bar_width/2, 0, 0)
        glVertex3f(bar_width/2, 0, 0)
        glVertex3f(bar_width/2, 0, bar_height)
        glVertex3f(-bar_width/2, 0, bar_height)
        
        glColor3f(0, 0.8, 0)
        glVertex3f(-bar_width/2, 0, 0)
        glVertex3f(-bar_width/2 + bar_width * health_percent, 0, 0)
        glVertex3f(-bar_width/2 + bar_width * health_percent, 0, bar_height)
        glVertex3f(-bar_width/2, 0, bar_height)
        glEnd()
        
        glPopMatrix()


class Arrow:
    def __init__(self, start_x, start_y, start_z, target_x, target_y, target_z, damage=50):
        self.x = start_x
        self.y = start_y
        self.z = start_z
        self.target_x = target_x
        self.target_y = target_y
        self.target_z = target_z
        self.speed = 15
        self.active = True
        self.damage = damage
        self.distance_traveled = 0
        self.max_distance = 1500
        
        dx = target_x - start_x
        dy = target_y - start_y
        dz = target_z - start_z
        dist = math.sqrt(dx**2 + dy**2 + dz**2)
        
        if dist > 0:
            self.dx = (dx / dist) * self.speed
            self.dy = (dy / dist) * self.speed
            self.dz = (dz / dist) * self.speed
        else:
            self.active = False
    
    def move(self):
        if not self.active:
            return
        
        self.x += self.dx
        self.y += self.dy
        self.z += self.dz
        self.distance_traveled += self.speed
        
        if self.distance_traveled > self.max_distance:
            self.active = False
    
    def check_collision(self, enemies):
        if not self.active:
            return
        
        for enemy in enemies:
            if not enemy.alive:
                continue
            
            dx = self.x - enemy.x
            dy = self.y - enemy.y
            dz = self.z - enemy.z
            distance = math.sqrt(dx**2 + dy**2 + dz**2)
            
            if distance < enemy.size:
                enemy.take_damage(self.damage)
                self.active = False
                return
    
    def draw(self):
        if not self.active:
            return
        
        glPushMatrix()
        glTranslatef(self.x, self.y, self.z)
        
       
        angle_xy = math.degrees(math.atan2(self.dy, self.dx))
        
        
        horizontal_speed = math.sqrt(self.dx**2 + self.dy**2)
        angle_pitch = math.degrees(math.atan2(self.dz, horizontal_speed))
        
        
        glRotatef(angle_xy, 0, 0, 1)
        
        glRotatef(-angle_pitch, 0, 1, 0)
        
        
        glColor3f(0.6, 0.4, 0.2)
        glRotatef(90, 0, 1, 0)  
        gluCylinder(gluNewQuadric(), 2, 2, 15, 8, 8)
        glTranslatef(0, 0, 15)
        
        
        glColor3f(0.7, 0.7, 0.7)
        gluCylinder(gluNewQuadric(), 3, 0, 8, 8, 8)
        
        glPopMatrix()


class TowerArcher:
    def __init__(self, x, y, z):
        self.x = x
        self.y = y
        self.z = z
        self.shoot_timer = 0
        self.shoot_interval = 180
        self.accuracy = 0.5
        self.original_interval = 180
        self.original_accuracy = 0.5
    
    def find_target(self, enemies):
        closest_enemy = None
        min_distance = float('inf')
        
        for enemy in enemies:
            if not enemy.alive:
                continue
            
            dx = enemy.x - self.x
            dy = enemy.y - self.y
            distance = math.sqrt(dx**2 + dy**2)
            
            
            max_range = 600 if cheat_mode else 300
            if distance < max_range and distance < min_distance:
                min_distance = distance
                closest_enemy = enemy
        
        return closest_enemy
    
    def shoot(self, target):
        if random.random() > self.accuracy:
            offset_x = random.uniform(-50, 50)
            offset_y = random.uniform(-50, 50)
            target_x = target.x + offset_x
            target_y = target.y + offset_y
        else:
            target_x = target.x
            target_y = target.y
        
        
        damage = 40 if cheat_mode else 15
        arrow = Arrow(self.x, self.y, self.z, target_x, target_y, target.z, damage=damage)
        tower_arrows.append(arrow)
    
    def update(self, enemies):
        self.shoot_timer += 1
        
        
        if cheat_mode:
            self.shoot_interval = 60  
            self.accuracy = 0.9  
        else:
            self.shoot_interval = self.original_interval
            self.accuracy = self.original_accuracy
        
        if self.shoot_timer >= self.shoot_interval:
            target = self.find_target(enemies)
            if target:
                self.shoot(target)
            self.shoot_timer = 0
    
    def draw(self):
        glPushMatrix()
        glTranslatef(self.x, self.y, self.z)
        
        glColor3f(0.5, 0.5, 0.7)
        glutSolidCube(15)
        
        glTranslatef(0, 0, 10)
        glColor3f(1, 0.8, 0.6)
        gluSphere(gluNewQuadric(), 6, 8, 8)
        
        glPopMatrix()


def spawn_enemy():
    global enemies, wave
    
    spawn = random.choice(SPAWN_POINTS)
    x, y, z, direction = spawn
    
    weights = [4, 3, 2, 1]
    enemy_type = random.choices(['soldier', 'horse', 'dragon', 'giant'], weights=weights)[0]
    
    new_enemy = Enemy(x, y, z, enemy_type, direction)
    enemies.append(new_enemy)



def find_closest_enemy_to_castle(enemies):
    closest_enemy = None
    min_distance = float('inf')
    
    for enemy in enemies:
        if not enemy.alive:
            continue
        
        dx = enemy.x - 0
        dy = enemy.y - 0
        distance = math.sqrt(dx**2 + dy**2)
        
        if distance < min_distance:
            min_distance = distance
            closest_enemy = enemy
    
    return closest_enemy


def draw_crosshair():
    """Draw a crosshair in the center of the screen for first-person aiming"""
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    
    center_x = 500
    center_y = 400
    size = 15
    gap = 5
    thickness = 3
    
    
    glLineWidth(thickness)
    glBegin(GL_LINES)
    
    
    glColor3f(0, 1, 0)
    glVertex2f(center_x - size - gap, center_y)
    glVertex2f(center_x - gap, center_y)
    
    
    glVertex2f(center_x + gap, center_y)
    glVertex2f(center_x + size + gap, center_y)
    
    
    glVertex2f(center_x, center_y + gap)
    glVertex2f(center_x, center_y + size + gap)
    
    
    glVertex2f(center_x, center_y - gap)
    glVertex2f(center_x, center_y - size - gap)
    
    glEnd()
    
    
    glPointSize(5)
    glBegin(GL_POINTS)
    glColor3f(1, 0, 0)
    glVertex2f(center_x, center_y)
    glEnd()
    
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1, 1, 1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))
    
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


def draw_castle():
    glPushMatrix()
    
    glColor3f(0.4, 0.4, 0.4)
    glTranslatef(0, 0, 0)
    glScalef(6, 6, 0.5)
    glutSolidCube(50)
    glScalef(1/6, 1/6, 1/0.5)
    
    tower_positions = [(-120, -120), (120, -120), (-120, 120), (120, 120)]
    
    for tx, ty in tower_positions:
        glPushMatrix()
        glTranslatef(tx, ty, 0)
        
        glColor3f(0.6, 0.6, 0.65)
        glScalef(1, 1, 4)
        glutSolidCube(60)
        glScalef(1, 1, 1/4)
        
        glTranslatef(0, 0, 140)
        glColor3f(0.5, 0.5, 0.55)
        glScalef(1.2, 1.2, 0.5)
        glutSolidCube(60)
        
        glPopMatrix()
    
    glPushMatrix()
    glTranslatef(0, -120, 60)
    glColor3f(0.55, 0.55, 0.6)
    glScalef(3.5, 0.8, 2)
    glutSolidCube(60)
    glPopMatrix()
    
    glPushMatrix()
    glTranslatef(0, 120, 60)
    glColor3f(0.55, 0.55, 0.6)
    glScalef(3.5, 0.8, 2)
    glutSolidCube(60)
    glPopMatrix()
    
    glPushMatrix()
    glTranslatef(-120, 0, 60)
    glColor3f(0.55, 0.55, 0.6)
    glScalef(0.8, 3.5, 2)
    glutSolidCube(60)
    glPopMatrix()
    
    glPushMatrix()
    glTranslatef(120, 0, 60)
    glColor3f(0.55, 0.55, 0.6)
    glScalef(0.8, 3.5, 2)
    glutSolidCube(60)
    glPopMatrix()
    
    glPushMatrix()
    glTranslatef(0, 0, 0)
    
    glColor3f(0.7, 0.7, 0.75)
    glScalef(1.5, 1.5, 5)
    glutSolidCube(60)
    glScalef(1/1.5, 1/1.5, 1/5)
    
    glTranslatef(0, 0, 170)
    glColor3f(0.6, 0.5, 0.5)
    glScalef(1.8, 1.8, 0.3)
    glutSolidCube(60)
    
    glPopMatrix()
    
    glPopMatrix()


def draw_archer():
    glPushMatrix()
    
    glTranslatef(0, 0, 180)
    
    glColor3f(0.8, 0.6, 0.4)
    glutSolidCube(20)
    
    glTranslatef(0, 0, 15)
    glColor3f(1, 0.8, 0.6)
    gluSphere(gluNewQuadric(), 8, 10, 10)
    
    glTranslatef(0, 0, -10)
    glRotatef(archer_angle, 0, 0, 1)
    glTranslatef(15, 0, 0)
    glColor3f(0.6, 0.3, 0.1)
    glScalef(0.3, 0.05, 1.5)
    glutSolidCube(20)
    
    glPopMatrix()


def keyboardListener(key, x, y):
    global archer_angle, game_over, game_won, castle_health, score, wave, enemies, arrows, tower_arrows, cheat_mode, speed_multiplier, enemy_spawn_interval
    
    if key == b'a':
        archer_angle += 5
    
    if key == b'd':
        archer_angle -= 5
    
    if key == b'c' or key == b'C':
        cheat_mode = not cheat_mode
    
    if key == b'r':
        game_over = False
        game_won = False
        castle_health = max_castle_health
        score = 0
        wave = 1
        speed_multiplier = 1.0
        enemy_spawn_interval = 180
        enemies.clear()
        arrows.clear()
        tower_arrows.clear()
        cheat_mode = False
    
    glutPostRedisplay()


def specialKeyListener(key, x, y):
    global camera_angle, camera_height, camera_distance, camera_pos, camera_mode
    
    
    if key == GLUT_KEY_UP:
        camera_height += 20
        if camera_height > 1200:
            camera_height = 1200
    
   
    if key == GLUT_KEY_DOWN:
        camera_height -= 20
        if camera_height < 100:
            camera_height = 100
    
    
    if key == GLUT_KEY_LEFT:
        camera_angle += 5
        if camera_angle >= 360:
            camera_angle -= 360
    
    
    if key == GLUT_KEY_RIGHT:
        camera_angle -= 5
        if camera_angle < 0:
            camera_angle += 360
    
    
    if camera_mode == "third_person":
        
        angle_rad = math.radians(camera_angle)
        
        
        cam_x = camera_distance * math.cos(angle_rad)
        cam_y = camera_distance * math.sin(angle_rad)
        
        camera_pos = (cam_x, cam_y, camera_height)
    
    glutPostRedisplay()


def mouseListener(button, state, x, y):
    global arrows, archer_angle, mouse_x, mouse_y, target_enemy, camera_mode, camera_pos, camera_angle, camera_height, camera_distance
    global default_camera_pos, default_camera_angle, default_camera_height, default_camera_distance
    
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        if game_over or game_won:
            return
        
        screen_center_x = 500
        screen_center_y = 400
        
        offset_x = x - screen_center_x
        offset_y = screen_center_y - y
        
        scale = 2.0
        target_x = offset_x * scale
        target_y = offset_y * scale
        target_z = 0
        
        if target_enemy and target_enemy.alive:
            target_x = target_enemy.x
            target_y = target_enemy.y
            target_z = target_enemy.z
        
        if target_x != 0 or target_y != 0:
            angle_to_target = math.degrees(math.atan2(target_y, target_x))
            archer_angle = -angle_to_target
        
        
        if target_z == 0 or not (target_enemy and target_enemy.alive):
            target_z = 0
        
        arrow = Arrow(0, 0, 190, target_x, target_y, target_z, damage=50)
        arrows.append(arrow)
    
    
    if button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
        if camera_mode == "third_person":
            
            camera_mode = "first_person"
        else:
           
            camera_mode = "third_person"
            camera_angle = default_camera_angle
            camera_height = default_camera_height
            camera_distance = default_camera_distance
            camera_pos = default_camera_pos
    
    glutPostRedisplay()


def passiveMotionListener(x, y):
    global archer_angle, mouse_x, mouse_y, target_enemy, camera_mode
    
    if game_over or game_won:
        return
    
    mouse_x = x
    mouse_y = y
    
    screen_center_x = 500
    screen_center_y = 400
    
    offset_x = x - screen_center_x
    offset_y = screen_center_y - y
    
    
    if camera_mode == "first_person":
        scale = 3.0  
    else:
        scale = 2.0
    
    aim_x = offset_x * scale
    aim_y = offset_y * scale
    
    target_enemy = None
    min_distance = float('inf')
    
    
    detection_radius = 120 if camera_mode == "first_person" else 80
    
    for enemy in enemies:
        if not enemy.alive:
            continue
        
        dx = enemy.x - aim_x
        dy = enemy.y - aim_y
        distance_2d = math.sqrt(dx**2 + dy**2)
        
        if distance_2d < detection_radius and distance_2d < min_distance:
            min_distance = distance_2d
            target_enemy = enemy
    
    if target_enemy and target_enemy.alive:
        angle_to_target = math.degrees(math.atan2(target_enemy.y, target_enemy.x))
        archer_angle = -angle_to_target
        
        for enemy in enemies:
            enemy.selected = False
        target_enemy.selected = True
    else:
        if aim_x != 0 or aim_y != 0:
            angle_to_mouse = math.degrees(math.atan2(aim_y, aim_x))
            archer_angle = -angle_to_mouse
        
        for enemy in enemies:
            enemy.selected = False
    
    glutPostRedisplay()


def setupCamera():
    global camera_pos, archer_angle, camera_mode
    
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    
    if camera_mode == "first_person":
        
        gluPerspective(80, 1.25, 0.1, 2000)
    else:
        
        gluPerspective(fovY, 1.25, 0.1, 2000)
    
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    
    if camera_mode == "first_person":
        archer_x = 0
        archer_y = 0
        archer_z = 250  
        angle_rad = math.radians(-archer_angle)
        look_distance = 1000
        look_x = archer_x + look_distance * math.cos(angle_rad)
        look_y = archer_y + look_distance * math.sin(angle_rad)
        look_z = archer_z - 50  
        gluLookAt(archer_x, archer_y, archer_z,  
                  look_x, look_y, look_z,  
                  0, 0, 1)  
    else:
        
        x, y, z = camera_pos
        gluLookAt(x, y, z, 0, 0, 100, 0, 0, 1)


def idle():
    global enemy_spawn_timer, game_time, wave, game_won, enemy_spawn_interval, cheat_mode, speed_multiplier
    global main_archer_shoot_timer, archer_angle
    
    if game_over or game_won:
        glutPostRedisplay()
        return
    
    game_time += 1
    enemy_spawn_timer += 1
    
    if score > wave * 200:
        wave += 1
        speed_multiplier = 1.0 + (wave - 1) * 0.15
        enemy_spawn_interval = max(100, enemy_spawn_interval - 10)
    
    if enemy_spawn_timer >= enemy_spawn_interval:
        spawn_enemy()
        enemy_spawn_timer = 0
    
    
    if cheat_mode:
        main_archer_shoot_timer += 1
        if main_archer_shoot_timer >= main_archer_shoot_interval:
            
            closest_enemy = find_closest_enemy_to_castle(enemies)
            if closest_enemy:
                
                angle_to_target = math.degrees(math.atan2(closest_enemy.y, closest_enemy.x))
                archer_angle = -angle_to_target
                
                
                arrow = Arrow(0, 0, 190, closest_enemy.x, closest_enemy.y, closest_enemy.z, damage=50)
                arrows.append(arrow)
            
            main_archer_shoot_timer = 0
    
    for enemy in enemies:
        enemy.move()
    
    for arrow in arrows:
        arrow.move()
        arrow.check_collision(enemies)
    
    for arrow in tower_arrows:
        arrow.move()
        arrow.check_collision(enemies)
    
    for tower_archer in tower_archers:
        tower_archer.update(enemies)
    
    enemies[:] = [e for e in enemies if e.alive]
    arrows[:] = [a for a in arrows if a.active]
    tower_arrows[:] = [a for a in tower_arrows if a.active]
    
    if score >= 1000:
        game_won = True
    
    glutPostRedisplay()


def draw_sky():
    glPushMatrix()
    
    glBegin(GL_QUADS)
    
    glColor3f(0.4, 0.6, 1.0)
    glVertex3f(-1000, -1000, 800)
    glVertex3f(1000, -1000, 800)
    glVertex3f(1000, 1000, 800)
    glVertex3f(-1000, 1000, 800)
    
    glColor3f(0.5, 0.7, 1.0)
    glVertex3f(-1000, 1000, 0)
    glVertex3f(1000, 1000, 0)
    glVertex3f(1000, 1000, 800)
    glVertex3f(-1000, 1000, 800)
    
    glColor3f(0.5, 0.7, 1.0)
    glVertex3f(-1000, -1000, 0)
    glVertex3f(-1000, -1000, 800)
    glVertex3f(1000, -1000, 800)
    glVertex3f(1000, -1000, 0)
    
    glColor3f(0.5, 0.7, 1.0)
    glVertex3f(-1000, -1000, 0)
    glVertex3f(-1000, 1000, 0)
    glVertex3f(-1000, 1000, 800)
    glVertex3f(-1000, -1000, 800)
    
    glColor3f(0.5, 0.7, 1.0)
    glVertex3f(1000, -1000, 0)
    glVertex3f(1000, -1000, 800)
    glVertex3f(1000, 1000, 800)
    glVertex3f(1000, 1000, 0)
    
    glEnd()
    glPopMatrix()


def draw_ground():
    glPushMatrix()
    
    glBegin(GL_QUADS)
    glColor3f(0.2, 0.4, 0.2)
    glVertex3f(-1000, -1000, 0)
    glVertex3f(1000, -1000, 0)
    glVertex3f(1000, 1000, 0)
    glVertex3f(-1000, 1000, 0)
    glEnd()
    
    glBegin(GL_QUADS)
    
    glColor3f(0.15, 0.35, 0.15)
    glVertex3f(-400, -400, 0.5)
    glVertex3f(-200, -400, 0.5)
    glVertex3f(-200, -200, 0.5)
    glVertex3f(-400, -200, 0.5)
    
    glColor3f(0.15, 0.35, 0.15)
    glVertex3f(200, 200, 0.5)
    glVertex3f(400, 200, 0.5)
    glVertex3f(400, 400, 0.5)
    glVertex3f(200, 400, 0.5)
    
    glColor3f(0.18, 0.38, 0.18)
    glVertex3f(-300, 300, 0.5)
    glVertex3f(-100, 300, 0.5)
    glVertex3f(-100, 500, 0.5)
    glVertex3f(-300, 500, 0.5)
    
    glColor3f(0.18, 0.38, 0.18)
    glVertex3f(300, -300, 0.5)
    glVertex3f(500, -300, 0.5)
    glVertex3f(500, -100, 0.5)
    glVertex3f(300, -100, 0.5)
    
    glEnd()
    glPopMatrix()


def draw_paths():
    glPushMatrix()
    
    path_width = 40
    path_color = (0.5, 0.35, 0.2)
    z_offset = 1
    
    glBegin(GL_QUADS)
    glColor3f(*path_color)
    
    glVertex3f(-path_width, 800, z_offset)
    glVertex3f(path_width, 800, z_offset)
    glVertex3f(path_width, 150, z_offset)
    glVertex3f(-path_width, 150, z_offset)
    
    glVertex3f(-path_width, -800, z_offset)
    glVertex3f(path_width, -800, z_offset)
    glVertex3f(path_width, -150, z_offset)
    glVertex3f(-path_width, -150, z_offset)
    
    glVertex3f(150, -path_width, z_offset)
    glVertex3f(800, -path_width, z_offset)
    glVertex3f(800, path_width, z_offset)
    glVertex3f(150, path_width, z_offset)
    
    glVertex3f(-800, -path_width, z_offset)
    glVertex3f(-150, -path_width, z_offset)
    glVertex3f(-150, path_width, z_offset)
    glVertex3f(-800, path_width, z_offset)
    
    glVertex3f(140, 140, z_offset)
    glVertex3f(700, 700, z_offset)
    glVertex3f(730, 670, z_offset)
    glVertex3f(170, 110, z_offset)
    
    glVertex3f(-140, 140, z_offset)
    glVertex3f(-700, 700, z_offset)
    glVertex3f(-730, 670, z_offset)
    glVertex3f(-170, 110, z_offset)
    
    glVertex3f(140, -140, z_offset)
    glVertex3f(700, -700, z_offset)
    glVertex3f(730, -670, z_offset)
    glVertex3f(170, -110, z_offset)
    
    glVertex3f(-140, -140, z_offset)
    glVertex3f(-700, -700, z_offset)
    glVertex3f(-730, -670, z_offset)
    glVertex3f(-170, -110, z_offset)
    
    glEnd()
    glPopMatrix()


def draw_tree(x, y, trunk_height, foliage_size):
    glPushMatrix()
    glTranslatef(x, y, 2)
    
    glColor3f(0.4, 0.25, 0.1)
    gluCylinder(gluNewQuadric(), 12, 12, trunk_height, 8, 8)
    
    glTranslatef(0, 0, trunk_height)
    glColor3f(0.1, 0.6, 0.1)
    gluSphere(gluNewQuadric(), foliage_size, 10, 10)
    
    glPopMatrix()


def draw_bush(x, y, size):
    glPushMatrix()
    glTranslatef(x, y, 2)
    
    glColor3f(0.2, 0.5, 0.2)
    glScalef(1, 1, 0.5)
    gluSphere(gluNewQuadric(), size, 8, 8)
    
    glPopMatrix()


def draw_vegetation():
    glPushMatrix()

    draw_tree(-500, 500, 80, 50)
    draw_tree(-600, 400, 75, 45)
    draw_tree(-450, 600, 85, 55)
    draw_tree(-550, 650, 78, 48)
    draw_tree(-400, 450, 82, 52)

    draw_tree(500, 500, 82, 51)
    draw_tree(600, 400, 77, 48)
    draw_tree(450, 600, 80, 50)
    draw_tree(550, 650, 83, 53)
    draw_tree(400, 450, 79, 49)

    draw_tree(-500, -500, 78, 49)
    draw_tree(-600, -400, 81, 51)
    draw_tree(-450, -600, 76, 46)
    draw_tree(-550, -650, 79, 48)
    draw_tree(-400, -450, 84, 54)

    draw_tree(500, -500, 84, 52)
    draw_tree(600, -400, 78, 47)
    draw_tree(450, -600, 82, 51)
    draw_tree(550, -650, 77, 46)
    draw_tree(400, -450, 80, 50)

    draw_tree(-300, 280, 75, 45)
    draw_tree(300, 280, 80, 50)
    draw_tree(-300, -280, 78, 48)
    draw_tree(300, -280, 76, 46)

    draw_tree(-750, 220, 82, 52)
    draw_tree(750, 220, 79, 49)
    draw_tree(-750, -220, 81, 51)
    draw_tree(750, -220, 77, 47)

    draw_tree(-280, 750, 80, 50)
    draw_tree(280, 750, 83, 53)
    draw_tree(-280, -750, 78, 48)
    draw_tree(280, -750, 81, 51)

    draw_bush(-480, 450, 30)
    draw_bush(-520, 550, 28)
    draw_bush(-580, 480, 32)
    draw_bush(-420, 520, 29)
    draw_bush(-650, 600, 31)
    draw_bush(-470, 580, 27)
    draw_bush(-530, 420, 33)

    draw_bush(480, 450, 31)
    draw_bush(520, 550, 29)
    draw_bush(580, 480, 30)
    draw_bush(420, 520, 32)
    draw_bush(650, 600, 28)
    draw_bush(470, 580, 33)
    draw_bush(530, 420, 27)

    draw_bush(-480, -450, 30)
    draw_bush(-520, -550, 31)
    draw_bush(-580, -480, 29)
    draw_bush(-420, -520, 32)
    draw_bush(-650, -600, 30)
    draw_bush(-470, -580, 28)
    draw_bush(-530, -420, 33)

    draw_bush(480, -450, 29)
    draw_bush(520, -550, 31)
    draw_bush(580, -480, 30)
    draw_bush(420, -520, 28)
    draw_bush(650, -600, 32)
    draw_bush(470, -580, 30)
    draw_bush(530, -420, 29)

    draw_bush(-100, 350, 25)
    draw_bush(100, 350, 26)
    draw_bush(-100, -350, 27)
    draw_bush(100, -350, 25)

    draw_bush(-350, 100, 26)
    draw_bush(-350, -100, 27)
    draw_bush(350, 100, 25)
    draw_bush(350, -100, 28)

    draw_bush(-250, 250, 24)
    draw_bush(250, 250, 26)
    draw_bush(-250, -250, 25)
    draw_bush(250, -250, 27)

    glPopMatrix()


def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, 1000, 800)
    
    setupCamera()
    
    draw_sky()
    draw_ground()
    draw_paths()
    draw_vegetation()
    draw_castle()
    draw_archer()
    
    if not game_over and not game_won:
        if target_enemy and target_enemy.alive:
            
            glPushMatrix()
            glTranslatef(target_enemy.x, target_enemy.y, target_enemy.z + target_enemy.size * 2.5)
            glColor3f(0, 1, 0)
            glPointSize(25)
            glBegin(GL_POINTS)
            glVertex3f(0, 0, 0)
            glEnd()
            glPopMatrix()
        else:
            
            if camera_mode == "third_person":
                screen_center_x = 500
                screen_center_y = 400
                offset_x = mouse_x - screen_center_x
                offset_y = screen_center_y - mouse_y
                scale = 2.0
                target_x = offset_x * scale
                target_y = offset_y * scale
                
                glPushMatrix()
                glTranslatef(target_x, target_y, 2)
                glColor3f(1, 0, 0)
                glPointSize(15)
                glBegin(GL_POINTS)
                glVertex3f(0, 0, 0)
                glEnd()
                glPopMatrix()
    
    for enemy in enemies:
        enemy.draw()
    
    for arrow in arrows:
        arrow.draw()
    
    for arrow in tower_arrows:
        arrow.draw()
    
    for tower_archer in tower_archers:
        tower_archer.draw()
    
    
    if camera_mode == "first_person":
        draw_crosshair()
    
    health_percent = (castle_health / max_castle_health) * 100
    draw_text(10, 770, "Game of Thrones ")
    
    
    if camera_mode == "first_person":
        camera_mode_text = "[1ST PERSON - View from Tower Top]"
        if cheat_mode:
            draw_text(10, 650, ">>> AUTO-AIM ACTIVE - View Rotating with Archer! <<<")
    else:
        camera_mode_text = "[3RD PERSON]"
    
    cheat_status = " [CHEAT ON]" if cheat_mode else ""
    speed_display = f" | Speed: {speed_multiplier:.1f}x" if speed_multiplier > 1.0 else ""
    draw_text(10, 740, f"Health: {int(health_percent)}% | Score: {score} | Wave: {wave} | Camera: {camera_mode_text}{speed_display}{cheat_status}")
    draw_text(10, 710, f"Enemies: {len(enemies)} | Move Mouse & Click | RIGHT CLICK-Toggle Camera | Arrow Keys-Move/Rotate")
    draw_text(10, 680, f"C-Cheat | R-Restart | A/D-Rotate Gun")
    
    if target_enemy and target_enemy.alive:
        enemy_type = target_enemy.enemy_type.upper()
        if camera_mode == "first_person":
            draw_text(300, 620, f">>> LOCKED ON: {enemy_type} - FIRE! <<<")
        else:
            draw_text(300, 620, f">>> TARGETING {enemy_type} - CLICK TO SHOOT! <<<")
    
    if game_over:
        draw_text(350, 400, "GAME OVER! Press R to Restart", GLUT_BITMAP_TIMES_ROMAN_24)
    
    if game_won:
        draw_text(350, 400, "YOU WIN! Press R to Play Again", GLUT_BITMAP_TIMES_ROMAN_24)
    
    glutSwapBuffers()


def main():
    global tower_archers
    
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(1000, 800)
    glutInitWindowPosition(0, 0)
    wind = glutCreateWindow(b"Game of Thrones")
    
    glEnable(GL_DEPTH_TEST)
    glClearColor(0.5, 0.7, 1.0, 1.0)
    
    tower_archers = [
        TowerArcher(-120, -120, 170),
        TowerArcher(120, -120, 170),
        TowerArcher(-120, 120, 170),
        TowerArcher(120, 120, 170)
    ]
    
    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutPassiveMotionFunc(passiveMotionListener)
    glutIdleFunc(idle)
    
    glutMainLoop()


if __name__ == "__main__":
    main()