from if3_game.engine import Sprite
from pyglet.window import key as keyboard
from math import sin, cos, radians, sqrt
from random import randint, choice

RESOLUTION = 800, 600

class SpaceObject(Sprite):

    def __init__(self, image, position, anchor, speed=(0, 0), rotation_speed=0):
        super().__init__(image, position, anchor=anchor, collision_shape="circle")
        self.speed = speed
        self.rotation_speed = rotation_speed

    def update(self, dt):
        super().update(dt)
        mvt = self.speed[0] * dt, self.speed[1] * dt
        self.position = self.position[0] + mvt[0], self.position[1] + mvt[1]

        self.rotation += self.rotation_speed * dt

        x, y = self.position

        if x < -self.width / 2 :
            x = RESOLUTION[0] + self.width / 2
        elif x > RESOLUTION[0] + self.width / 2:
            x = -self.width / 2

        if y < -self.height / 2 :
            y = RESOLUTION[1] + self.height / 2
        elif y > RESOLUTION[1] + self.height / 2:
            y = -self.height / 2
        
        self.position = x, y
        
        
class Asteroid(SpaceObject):

    def __init__(self, position, speed, rotation_speed, level = 3):
        self.level = level
        image = "assets/asteroid128.png"
        anchor = (64, 64)
        if self.level == 2:
            image = "assets/asteroid64.png"
            anchor = (32, 32)
        elif self.level == 1:
            image = "assets/asteroid32.png"
            anchor = (16, 16)
        super().__init__(image, position, anchor, speed, rotation_speed)
    
    def on_collision(self, other):
        if isinstance(other, Bullet):
            other.destroy()
            self.destroy()
        elif isinstance(other, Spaceship):
            self.destroy()

    def destroy(self):
        super().destroy()
        if self.level > 1:
            for _ in range(3):
                sx = randint(30, 70) * choice([1, -1])
                sy = randint(30, 70) * choice([1, -1])
                speed = sx, sy
                rotation_speed = randint(-50, 50)
                asteroid = Asteroid(self.position, speed, rotation_speed, self.level-1)
                self.layer.add(asteroid)



        
class Spaceship(SpaceObject):

    def __init__(self, position):
        super().__init__("assets/ship.png", position, (32, 64))
        self.engine_on = False
        self.acceleration = 250  # pixels/secondes / secondes
        self.chrono = 0.

        # Système de vies et invincibilité
        self.lives = 3
        self.alive = True
        self.invincible = False
        self.chrono = 0.0  # durée restante d'invincibilité en secondes

    def on_key_press(self, key, _):
        if key == keyboard.RIGHT:
            self.rotation_speed = 360
        elif key == keyboard.LEFT:
            self.rotation_speed = -360

        if key == keyboard.UP:
            self.engine_on = True

        if key == keyboard.SPACE:
            self.create_bullet()

    def on_key_release(self, key, _):
        if key == keyboard.RIGHT or key == keyboard.LEFT:
            self.rotation_speed = 0

        if key == keyboard.UP:
            self.engine_on = False

    def take_damage(self):
        if self.invincible:
            return  # si déjà invincible, on ignore les dégâts

        self.lives -= 1
        print("Vie perdue ! Vies restantes :", self.lives)

        # Activer l'invincibilité temporaire
        self.invincible = True
        self.chrono = 1.0  # 1 seconde d’invincibilité
        self.opacity = 128  # effet visuel : vaisseau semi-transparent

        if self.lives <= 0:
            print("GAME OVER")
            self.destroy()  # supprime le vaisseau

    def update(self, dt):
        # Gestion du moteur
        if self.engine_on:
            angle = radians(-self.rotation + 90)
            speed_change_x = cos(angle) * self.acceleration * dt
            speed_change_y = sin(angle) * self.acceleration * dt

            self.speed = self.speed[0] + speed_change_x, self.speed[1] + speed_change_y

        # Gestion de l'invincibilité
        if self.invincible:
            self.invincible_timer -= dt
            if self.invincible_timer <= 0:
                self.invincible = False
                self.opacity = 255  # retour à l'opacité normale

        super().update(dt)

    def create_bullet(self):
        angle = radians(-self.rotation + 90)

        decal = self.height / 2
        decal_x = cos(angle) * decal 
        decal_y = sin(angle) * decal 

        bullet_position = self.position[0] + decal_x, self.position[1] + decal_y
        
        bullet_velocity = 300 + sqrt(self.speed[0]**2 + self.speed[1]**2) 

        speed_x = cos(angle) * bullet_velocity
        speed_y = sin(angle) * bullet_velocity
        speed = speed_x, speed_y

        bullet = Bullet(bullet_position, speed , 2.)
        self.layer.add(bullet)

    def on_collision(self, other):
        if not self.alive:
            return  # si le vaisseau est déjà détruit, on ignore les collisions
        
        if isinstance(other, Bullet):
            return  # le vaisseau ne doit PAS être touché par ses propres balles
        
        if isinstance(other, Asteroid):
            self.take_damage()

    def on_key_press(self, key, _):
        if key == keyboard.RIGHT:
            self.rotation_speed = 360
        elif key == keyboard.LEFT:
            self.rotation_speed = -360

        if key == keyboard.UP:
            self.engine_on = True

        if key == keyboard.SPACE:
            self.create_bullet()

    def on_key_release(self, key, _):
        if key == keyboard.RIGHT or key == keyboard.LEFT:
            self.rotation_speed = 0

        if key == keyboard.UP:
            self.engine_on = False
    
    def take_damage(self):
        if not self.alive:
            return  # si le vaisseau est déjà détruit, on ignore les dégâts
        
        if self.invincible:
            return  # si déjà invincible, on ignore les dégâts
       
        self.lives -= 1
        print("Vie perdue ! Vies restantes :", self.lives)

        if self.lives <= 0:
            self.alive = False
            self.destroy()
            return

    # Activer l'invincibilité
        self.invincible = True
        self.invincible_timer = 1.0
        self.opacity = 255


        

    def update(self, dt):
        #gestion du moteur

        if self.engine_on:
            angle = radians(-self.rotation + 90)
            speed_change_x = cos(angle) * self.acceleration * dt
            speed_change_y = sin(angle) * self.acceleration * dt

            self.speed = self.speed[0] + speed_change_x, self.speed[1] + speed_change_y

        #gestion de l'invincibilité

        if self.invincible == True:
            self.chrono += dt
            if self.chrono >= 4.:
                self.opacity = 255 #retour à l'opacité normale
                self.invincible = False
                self.chrono = 0.

        super().update(dt)

    def create_bullet(self):
        angle = radians(-self.rotation + 90)

        decal = self.height /2
        decal_x = cos(angle) * decal 
        decal_y = sin(angle) * decal 

        bullet_position = self.position[0] + decal_x, self.position[1] + decal_y
        
        bullet_velocity = 300 + sqrt(self.speed[0]**2 + self.speed[1]**2) 

        speed_x = cos(angle) * bullet_velocity
        speed_y = sin(angle) * bullet_velocity
        speed = speed_x, speed_y

        bullet = Bullet(bullet_position, speed , 2.)
        self.layer.add(bullet)

    def on_collision(self, other):#vaisseau gère sa propre perte de vie.
        
        if isinstance(other, Bullet):
         return  # le vaisseau ne doit PAS être touché par ses propres balles

        if isinstance(other, Asteroid):
         self.take_damage()
            
        

class Bullet(SpaceObject):

    def __init__(self, position, speed, life_time):
        super().__init__("assets/bullet.png", position, (8,8), speed)
        self.life_time = life_time
        self.chrono = 0.


    def update(self, dt):
        super().update(dt)
        self.chrono += dt

        if self.chrono >= self.life_time:
            self.destroy()
