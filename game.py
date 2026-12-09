import raycaster
import pygame
import math
import time
import random
pygame.init()
max_fps = 30
different_hearts = {}
def health_bar(surface,x,y,width,height,border_radius,border_width,max_health,health,brightness,heart):
    pygame.draw.rect(surface,(0,0,0),(x - border_width,y - border_width,width + border_width * 2,height + border_width * 2),border_radius=border_radius)
    if health >= max_health / 2:
        g = 255
        r = 0 + (max_health - health) * 255 / (max_health / 2)
    else:
        g = 255 - ((max_health / 2) - health) * 255 / (max_health / 2)
        r = 255
    g = brightness * 255 + (1 - brightness) * g
    r += brightness * 255 + (1 - brightness) * r
    b = brightness * 255
    if g > 255:
        g = 255
    if r > 255:
        r = 255
    if g < 0:
        g = 0
    if r < 0:
        r = 0
    g = round(g)
    r = round(r)
    pygame.draw.rect(surface,(r,g,b),(x,y,width * (health / max_health),height),border_radius=border_radius)
    if not different_hearts.__contains__(height):
        heart2 = pygame.transform.scale(heart,(height * 3.6,height * 3.6))
        different_hearts[height] = heart2
    else:
        heart2 = different_hearts[height]
    surface.blit(heart2,(x - height * 1.8,y - height * 1.8 * 0.8))
    font = pygame.font.Font("DepartureMonoNerdFont-Regular.otf",round(height / 1.5))
    text = font.render(f"{round(health)}/{max_health}",True,(255,255,255))
    rect = text.get_rect(center=(x + width / 2,y + height / 2))
    surface.blit(text,rect)
class Projectile:
    def __init__(self,pos,D,speed,raycaster,id,y,damage,texture,knockback,knockback_y):
        self.pos = pos
        self.D = D
        self.speed = speed * (60 / max_fps)
        self.R = raycaster
        self.spawn_time = time.time()
        self.R.add_entity(self.pos,texture,0.8,y,(0,self.spawn_time))
        self.id = id
        self.tick = 0
        self.y = y
        self.damage = damage
        self.current_layer = math.ceil((self.y + 0.1) / self.R.wall_height)
        self.knockback = knockback
        self.knockback_y = knockback_y
    def move(self):
        self.pos = (self.pos[0] + self.D[0] * self.speed,self.pos[1] + self.D[1] * self.speed)
        self.R.update_entity_pos(self.id,self.pos,0,(0,self.spawn_time))
        self.tick += 1
class Item:
    def __init__(self,pos,texture,vx,vy,vz,raycaster,id,y):
        self.pos = pos
        self.vx = vx
        self.vy = vy
        self.vz = vz
        self.y = y
        self.texture = texture
        self.R = raycaster
        self.id = id
        self.R.add_entity(self.pos,self.texture,0.5,self.y,2)
        self.current_layer = math.ceil((self.y + 0.1) / self.R.wall_height)
        self.spawn = 0
    def move(self,x,z):
        self.old_pos = self.pos
        self.pos = (self.pos[0] + x,self.pos[1] + z)
        if raycaster.check_collision(self.pos,self.current_layer,self.R.rect):
            self.pos = self.old_pos
        self.R.update_entity_pos(self.id,self.pos,0,2)
    def tick(self):
        for i in range(round(60 / max_fps)):
            self.move(self.vx,self.vz)
            self.y += self.vy
            self.vx *= 0.9
            self.vz *= 0.9
        R = self.R
        for i in range(round(180 / max_fps)):
            self.vy -= 30
            self.y += self.vy
            if self.current_layer == 1:
                if self.y <= 0:
                    self.y = 0
                    self.vy = 0

            elif self.current_layer <= R.layers + 1:
                collide = raycaster.check_collision(self.pos,self.current_layer - 1,R.rect)
                if collide and self.y <= R.wall_height * (self.current_layer - 1):
                    self.y = R.wall_height * (self.current_layer - 1)
                    self.vy = 0

            self.current_layer = math.ceil((self.y + 0.1) / R.wall_height)
        R.update_entity_y(self.id,self.y)
        self.spawn += 1
class Enemy:
    def __init__(self,pos,raycaster,id,y,type,multiplier):
        self.pos = pos
        self.y = y
        self.vy = 0
        self.vx = 0
        self.vz = 0
        self.R = raycaster
        self.types = {1:[2,2,20,7],2:[10,2,30,10],3:[11,2.5,45,16],4:[14,2.5,50,20]}  #texture,size,health,damage
        self.texture = self.types[type][0]
        self.size = self.types[type][1]
        self.health = self.types[type][2]
        self.max_health = round(self.health * multiplier)
        self.health = self.max_health
        self.damage = self.types[type][3]
        self.type = type
        self.R.add_entity(pos,self.texture,self.size,y,1)
        self.id = id
        self.last_attack = 61
        self.last_damage = max_fps / 3
        self.brightness = 0
        self.current_layer = math.ceil((self.y + 0.1) / self.R.wall_height)
        self.D = (0,0)
        self.poison = 0
        self.stunned = 0
        self.stun_tick = 999
    def stun(self,seconds):
        if self.stun_tick > max_fps * 2.5:
            self.stunned = max_fps * seconds
    def move(self,D):
        self.old_pos = self.pos
        self.pos = (self.pos[0] + D[0],self.pos[1] + D[1])
        self.R.update_entity_pos(self.id,self.pos,self.brightness,1)
        if raycaster.check_collision(self.pos,self.current_layer,self.R.rect):
            self.pos = self.old_pos
            if raycaster.check_collision(self.pos,self.current_layer,self.R.rect):
                self.pos = self.old_pos
        self.R.update_entity_pos(self.id,self.pos,self.brightness,1)
        self.D = D

    def move_to(self,pos):
        self.pos = pos
        self.R.update_entity_pos(self.id,self.pos,self.brightness,1)
    def move_towards(self,target,steps):
        if self.stunned == 0:
            self.old_pos = self.pos
            distance = math.hypot(target[0] - self.pos[0],target[1] - self.pos[1])
            dx = (target[0] - self.pos[0]) / distance
            dy = (target[1] - self.pos[1]) / distance
            self.D = (dx,dy)
            self.pos = (self.pos[0] + dx * steps,self.pos[1] + dy * steps)
            self.R.update_entity_pos(self.id,self.pos,self.brightness,1)
            if raycaster.check_collision(self.pos,self.current_layer,self.R.rect):
                self.pos = self.old_pos
                self.jump()
            self.last_attack += 1
            if distance < 40 and self.last_attack > 60:
                self.last_attack = 0
                return self.damage

            else:
                return 0
        else:
            self.stunned -= 1
            return 0
    def take_damage(self,damage,object,knockback,y_knockback,distance,D):
        if damage > 0:
            dist = math.hypot(object[0] - self.pos[0],object[1] - self.pos[1])
            if dist < distance:
                self.health -= damage
                self.last_damage = 0
                if D is None:
                    dir = math.radians(random.randint(1,360))
                    self.vx -= math.sin(dir) * knockback
                    self.vz -= math.cos(dir) * knockback
                else:
                    self.vx -= D[0] * knockback
                    self.vz -= D[1] * knockback
                self.vy += (y_knockback / 2500) * round(math.sqrt(self.R.wall_height) * 9)
                return True
            return False
        return False
    def jump(self):
        R = self.R
        if self.current_layer == 1:
            if self.y <= 0:
                self.vy = math.sqrt(self.R.wall_height) * 9
        elif self.current_layer <= R.layers + 1:
            if raycaster.check_collision(self.pos,self.current_layer - 1,R.rect) and self.y <= R.wall_height * (self.current_layer - 1):
                self.vy = math.sqrt(self.R.wall_height) * 9
    def update_pos(self):
        R = self.R
        for i in range(round(180 / max_fps)):
            self.vy -= 30
            self.y += self.vy
            if self.current_layer == 1:
                if self.y <= 0:
                    self.y = 0
                    self.vy = 0

            elif self.current_layer <= R.layers + 1:
                collide = raycaster.check_collision(self.pos,self.current_layer - 1,R.rect)
                if collide and self.y <= R.wall_height * (self.current_layer - 1):
                    self.y = R.wall_height * (self.current_layer - 1)
                    self.vy = 0

            self.current_layer = math.ceil((self.y + 0.1) / R.wall_height)
        R.update_entity_y(self.id,self.y)
        self.move((self.vx * (60 / max_fps),self.vz * (60 / max_fps)))
        if max_fps == 60:
            self.vx *= 0.9
            self.vz *= 0.9
        elif max_fps == 30:
            self.vx *= 0.8
            self.vz *= 0.8
        if self.last_damage < max_fps / 3:
            self.brightness = 0.3
        else:
            self.brightness = 0
        self.last_damage += 1
class Passive:
    def __init__(self,type,game,id):
        self.type = type
        self.game = game
        self.spawn = 0
        self.game_id = id
        self.id = []
        if self.type == 1:
            if len(game.enemies) > 0:
                data = game.passives[1]
                targets = list(self.game.enemies.keys())
                target = targets[random.randint(0,len(targets) - 1)]
                target = self.game.enemies[target].pos
                dist = math.hypot(game.R.real_player[0] - target[0],game.R.real_player[1] - target[1])
                dx = (target[0] - game.R.real_player[0]) / dist
                dz = (target[1] - game.R.real_player[1]) / dist
                game.projectiles[game.R.entity_count - 1] = Projectile(game.R.real_player,(dx,dz),data[3],game.R,game.R.entity_count,game.R.real_playerY,data[1],data[2],data[4],data[5])
        elif self.type == 2:
            data = game.passives[2]
            targets = list(self.game.enemies.keys())
            if len(targets) < 1:
                self.spawn = 9999

            possible_targets = targets.copy()
            removed = []
            for i in range(data[2]):
                if len(possible_targets) > 0:
                    remove = possible_targets[random.randint(0,len(possible_targets) - 1)]
                    target_enemy = self.game.enemies[remove]
                    self.id.append(game.R.entity_count)
                    game.R.add_entity(target_enemy.pos,data[3],3,target_enemy.y,3)
                    remove_enemies = []
                    for enemy in targets:
                        e = self.game.enemies[enemy]
                        damage = e.take_damage(data[1],target_enemy.pos,6,800,60,None)
                        if e.health <= 0:
                            if not e.id in remove_enemies:
                                remove_enemies.append(enemy)
                        if damage > 0:
                            if not e.id in removed:
                                possible_targets.remove(e.id)
                                removed.append(e.id)
                    for enemy in remove_enemies:
                        game.kill(self.game.enemies[enemy].id)
                        targets.remove(enemy)
        elif self.type == 3:
            if  -1 < game.R.playerVy < 1:
                self.id.append(game.R.entity_count)
                self.damaged_enemies = []
                self.pos = game.R.real_player
                self.pos = (self.pos[0] + random.randint(-30,30),self.pos[1] + random.randint(-30,30))
                game.R.add_entity(self.pos,self.game.passives[3][3],(self.game.passives[3][4] * 10 + random.randint(-5,5)) / 10,game.R.real_playerY - 40 * self.game.screen_height,(4,255))
            else:
                self.spawn = 9999
    def tick(self):
        if self.type == 2:
            if self.spawn > max_fps * 0.6:
                for id in self.id:
                    self.game.R.remove_entity(id)
                self.game.passive_entities.pop(self.game_id)
        elif self.type == 3:
            data = self.game.passives[3]
            if self.spawn > max_fps * data[2]:
                if self.spawn < 999:
                    self.game.R.remove_entity(self.id[0])
                self.game.passive_entities.pop(self.game_id)
            else:
                self.game.R.update_entity_pos(self.id[0],self.pos,0,(4,255 - self.spawn))
                for k in list(self.game.enemies.keys()):
                    enemy = self.game.enemies[k]
                    dist = math.hypot(self.pos[0] - enemy.pos[0],self.pos[1] - enemy.pos[1])
                    if dist < 80:
                        enemy.poison = data[1] * (60 / max_fps)
        self.spawn += 1

class Game:
    def __init__(self,fov,ray_count,cpu_count,weapon):
        pygame.mixer.pre_init(44100,16,2,4096)
        self.fov = fov
        self.ray_count = ray_count
        self.cpu_count = cpu_count
        self.screen_width = 854
        self.screen_height = 480
        # self.screen_width = 1500
        #self.screen_height = 1000
        self.cx = self.screen_width / 2
        self.cy = self.screen_height / 2
        self.screen = pygame.display.set_mode((self.screen_width,self.screen_height),pygame.SCALED)
        self.wall_height = 80 * self.screen_height
        self.move_dir = None
        self.clock = pygame.Clock()
        self.start_time = 0
        self.enemy_spawn = 0
        self.running = True
        self.w = 200
        self.h = 200
        self.health = 250
        self.regen_tick = 0
        self.current_weapon = weapon
        self.vw = 0
        self.stretch = False
        self.attack = False
        self.zoom = 500
        self.sword_angle = 0
        self.speed = 4 * (60 / max_fps)
        self.enemies = {}
        self.entity_pos = {}
        self.projectiles = {}
        self.enemies_to_spawn = []
        #self.waves = [3,5,5,]
        # self.projectile_pos = {}
        self.items = {}
        #self.item_pos = {}
        self.load_textures()
        #self.load_sounds()
        self.R = raycaster.Raycaster(self.screen,self.wall_height,fov,ray_count,cpu_count,self.weapons[self.current_weapon][0])
        self.load_map()
        self.last_attack = 0
        self.gems_needed = 3
        self.progress = 0
        self.pause = False
        self.enemy_spawn_speed = 2.5
        self.enemy_health_multiplier = 1
        self.played_lost = False
        self.damage_multiplier = 1
        self.attack_speed = 1
        self.max_health = 250
        self.enemies_spawned = 0
        self.regen_tick2 = 0
        self.regen = 4
        self.passive_entities = {}
        level_font = pygame.font.Font("DepartureMonoNerdFont-Regular.otf",round(35 / 1500 * self.screen_width))
        self.level = level_font.render(f"level: {int(self.gems_needed * 2 - 5)}",True,(0,0,0))
        self.text_rect = self.level.get_rect(center=(self.cx - 50/1500 * self.screen_width,0.02 * self.screen_height))
        self.stats = self.font3.render(f"damage multiplier: {round(self.damage_multiplier,1)} attack speed multiplier: {round(self.attack_speed,1)}",True,(0,0,0),wraplength=round(325 / 1500 * self.screen_width))
        self.stats_rect = self.level.get_rect(center=(1175 / 1500 * self.screen_width,0.02 * self.screen_height))
        pygame.event.set_grab(True)
        pygame.mouse.set_visible(False)
    # def load_sounds(self):
    #     self.sword_swing = pygame.mixer.Sound("sword_swing.ogg")
    #     self.coin_collect = pygame.mixer.Sound("coin_collect.ogg")
    #     self.loose = pygame.mixer.Sound("lost.ogg")
    #     self.swish = pygame.mixer.Sound("swish.ogg")
    def load_textures(self):
        self.brick = pygame.image.load("brick.png")
        self.grass = pygame.image.load("grass.png")
        self.grass_top = pygame.image.load("grass_top.png")
        self.dirt = pygame.image.load("dirt.png")
        self.metal = pygame.image.load("metal.png")
        self.tree = pygame.image.load("tree.png")
        self.tree_top = pygame.image.load("tree_top.png")
        self.plank = pygame.image.load("plank.png")
        self.leaves = pygame.image.load("leaves.png")
        self.TNT = pygame.image.load("TNT.png")
        self.TNT_top = pygame.image.load("TNT_top.png")
        self.sword = pygame.image.load("Sword.png").convert_alpha()
        self.bat = pygame.image.load("bat.png").convert_alpha()
        self.slime_ball = pygame.image.load("Slime ball.png").convert_alpha()
        self.hammer = pygame.image.load("Hammer.png").convert_alpha()
        self.bow = pygame.image.load("Bow.png").convert_alpha()
        self.arrow = pygame.image.load("arrow.png").convert_alpha()
        self.knife = pygame.image.load("throwing knife.png").convert_alpha()
        self.sword2 = pygame.image.load("Sword2.png").convert_alpha()
        self.mace = pygame.image.load("Mace.png").convert_alpha()
        self.hammer2 = pygame.image.load("Hammer2.png").convert_alpha()
        self.slime_cannon = pygame.image.load("Slime cannon.png").convert_alpha()
        self.shuriken = pygame.image.load("Shuriken.png").convert_alpha()
        self.lightning = pygame.image.load("Lightning.png").convert_alpha()
        self.lightning2 = pygame.image.load("Lightning2.png").convert_alpha()
        self.slime_puddle = pygame.image.load("slime puddle.png").convert_alpha()
        self.fire = pygame.image.load("fire.png").convert_alpha()
        self.shield = pygame.image.load("Shield.png").convert_alpha()
        self.shield2 = pygame.image.load("Shield2.png").convert_alpha()
        self.total_weapons = {1:[],2:[],3:[],4:[],5:[]}
        #knockback,knockback y,type,size,damage,attack speed,texture,speed
        self.total_weapons[1].append([self.sword,15,1200,1,1,7,3])
        self.total_weapons[2].append([self.bat,20,1700,1,1,5,4,0.7])
        self.total_weapons[3].append([self.hammer,30,2000,1,1.5,11,2])
        self.total_weapons[4].append([self.slime_ball,10,0,2,1,13,0.9,3,7])
        #self.total_weapons[5].append([self.knife,0,0,2,1,7,0.6,9,10])

        self.total_weapons[1].append([self.sword,18,1400,1,1,10,3.4])
        self.total_weapons[2].append([self.bat,30,2000,1,1,7,4.3,0.9])
        self.total_weapons[3].append([self.hammer,35,2500,1,1.5,15,2.3])
        self.total_weapons[4].append([self.slime_ball,12,500,2,1,16,0.8,3,8])
        #self.total_weapons[5].append([self.knife,0,0,2,1,10,0.5,9,12])

        self.total_weapons[1].append([self.sword,20,1500,1,1,12,3.5])
        self.total_weapons[2].append([self.bat,32,2200,1,1,9,4.8,1.1])
        self.total_weapons[3].append([self.hammer,45,2700,1,1.5,16,2.5])
        self.total_weapons[4].append([self.slime_ball,15,500,2,1,19,0.7,3,8])
        #self.total_weapons[5].append([self.knife,0,0,2,1,12,0.5,9,13])

        self.total_weapons[1].append([self.sword2,22,1600,1,1,18,3.8])
        self.total_weapons[2].append([self.mace,35,2500,1,1,15,4.5,1.4])
        self.total_weapons[3].append([self.hammer2,48,2700,1,1.5,24,3])
        self.total_weapons[4].append([self.slime_cannon,15,500,2,2,25,0.6,3,10])
        #self.total_weapons[5].append([self.shuriken,0,0,2,1,14,0.4,13,14])
        self.weapons = {}
        self.total_passives = {1:[],2:[],3:[]}

        self.total_passives[1].append([1.2,9,9,10,0,0])
        self.total_passives[1].append([1,11,9,12,0,0])
        self.total_passives[1].append([1,15,9,13,0,0])
        self.total_passives[1].append([0.8,18,13,14,0,0])

        self.total_passives[2].append([2,14,1,15])
        self.total_passives[2].append([1.7,18,1,15])
        self.total_passives[2].append([2.4,16,2,15])
        self.total_passives[2].append([2.6,16,3,16])

        self.total_passives[3].append([0.2,0.06,2,17,1.5])
        self.total_passives[3].append([0.16,0.09,2.3,17,1.5])
        self.total_passives[3].append([0.14,0.11,2.5,17,1.5])
        self.total_passives[3].append([0.12,0.14,2.8,18,1.8])

        self.passives = {}
        self.passive_id = 1
        for i in range(1,5):
            self.weapons[i] = self.total_weapons[i][0]
        for i in range(1,4):
            self.passives[i] = self.total_passives[i][0]
        self.current_weapons = [1]
        self.current_passives = []
        self.Slime = pygame.image.load("Slime.png").convert_alpha()
        self.zombie = pygame.image.load("Zombie.png").convert_alpha()
        self.heart = pygame.image.load("heart.png").convert_alpha()
        self.damage_upgrade = pygame.image.load("Damage upgrade.png").convert_alpha()
        self.attack_speed_upgrade = pygame.image.load("attack speed upgrade.png").convert_alpha()
        self.regen_upgrade = pygame.image.load("Healing upgrade.png").convert_alpha()
        self.upgrades = {}
        self.upgrades[1] = (self.damage_upgrade,"Damage Multiplier + 0.2")
        self.upgrades[2] = (self.bat,"New Weapon: Bat, stuns enemies")
        self.upgrades[3] = (self.hammer,"New Weapon: Hammer, high knockback")
        self.upgrades[4] = (self.slime_ball,"New Weapon: Slime Ball")
        self.upgrades[5] = (self.knife,"New Passive: throwing knife")
        self.upgrades[6] = (self.attack_speed_upgrade,"Attack Speed Multiplier + 0.2")
        self.upgrades[7] = (self.heart,"Max Health + 25")
        self.upgrades[8] = (self.sword,"Sword Upgrade: Level 1 --> Level 2")
        self.upgrades[9] = (self.bat,"Bat Upgrade: Level 1 --> Level 2")
        self.upgrades[10] = (self.hammer,"Hammer Upgrade: Level 1 --> Level 2")
        self.upgrades[11] = (self.slime_ball,"Slime Ball Upgrade: Level 1 --> Level 2")
        self.upgrades[12] = (self.knife,"Throwing Knife Upgrade: Level 1 --> Level 2")
        self.upgrades[13] = (self.sword,"Sword Upgrade: Level 2 --> Level 3")
        self.upgrades[14] = (self.bat,"Bat Upgrade: Level 2 --> Level 3")
        self.upgrades[15] = (self.hammer,"Hammer Upgrade: Level 2 --> Level 3")
        self.upgrades[16] = (self.slime_ball,"Slime Ball Upgrade: Level 2 --> Level 3")
        self.upgrades[17] = (self.knife,"Throwing Knife Upgrade: Level 2 --> Level 3")
        self.upgrades[18] = (self.sword2,"Sword Evolution")
        self.upgrades[19] = (self.mace,"Bat Evolution")
        self.upgrades[20] = (self.hammer2,"Hammer Evolution")
        self.upgrades[21] = (self.slime_cannon,"Slime Ball Evolution")
        self.upgrades[22] = (self.shuriken,"Throwing Knife Evolution")
        self.upgrades[23] = (self.regen_upgrade,"Regeneration Speed + 1")
        self.upgrades[24] = (self.lightning,"New Passive: Lightning")
        self.upgrades[25] = (self.lightning,"Lightning Upgrade: Level 1 --> Level 2")
        self.upgrades[26] = (self.lightning,"Lightning Upgrade: Level 2 --> Level 3")
        self.upgrades[27] = (self.lightning2,"Lightning Evolution")
        self.upgrades[28] = (self.slime_puddle,"New Passive: slime puddle")
        self.upgrades[29] = (self.slime_puddle,"Slime Puddle Upgrade: Level 1 --> Level 2")
        self.upgrades[30] = (self.slime_puddle,"Slime Puddle Upgrade: Level 2 --> Level 3")
        self.upgrades[31] = (self.fire,"Slime Puddle Evolution")
        self.upgrades[32] = (self.shield,"Unlock Shield: Reduces damage taken")
        self.upgrades[33] = (self.shield,"Shield Upgrade: Level 1 --> Level 2")
        self.upgrades[34] = (self.shield,"Shield Upgrade: Level 2 --> Level 3")
        self.upgrades[35] = (self.shield2,"Shield Evolution")
        self.upgrades_left = [1,2,3,4,5,6,7,8,23,24,28,32]
        self.one_time_upgrades = [2,3,4,5,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,24,25,26,27,28,29,30,31,32,33,34,35]
        self.upgrade2 = [8,9,10,11,12,25,29,33]
        self.upgrade3 = [13,14,15,16,17,26,30,34]
        self.evolution = [18,19,20,21,22,27,31,35]
        self.current_upgrades = []
        self.coins = 0
        self.damage_reduction = 1
        self.font = pygame.font.Font("DepartureMonoNerdFont-Regular.otf",100)
        self.font2 = pygame.font.Font("DepartureMonoNerdFont-Regular.otf",65)
        self.font3 = pygame.font.Font("DepartureMonoNerdFont-Regular.otf",round(35 / 1500 * self.screen_width))
    def load_map(self):
        R = self.R
        R.add_rect(300,200,64 * 6,64,1,self.brick,self.brick)
        R.add_rect(800,400,64 * 1,64 * 5,1,self.plank,self.plank)
        R.add_rect(800,400,64 * 1,64 * 3,2,self.plank,self.plank)
        R.add_rect(300,400,128,128,1,self.grass,self.grass_top)
        R.add_rect(300,400,64,64,2,self.TNT,self.TNT_top)
        R.add_rect(400,800 - 64,64 * 3,64 * 3,1,self.metal,self.metal)
        R.add_rect(400,800,64 * 3,64 * 2,2,self.metal,self.metal)
        # R.add_rect(200,700,64 * 3,64 * 2,1,self.metal,self.metal)
        # R.add_rect(200,700,64 * 2,64 * 3,2,self.metal,self.metal)
        # R.add_rect(200 - 64,700,64 * 3,64 * 2,3,self.metal,self.metal)
        # R.add_entity((500,400),5,0.7,0,2)
        # R.add_entity((700,600),6,0.7,0,2)



        # self.add_enemy((300,600))
        # self.add_enemy((700,400))
        # self.remove_enemy(1)
    def render_progress(self,progress,max_progress):
        x = 450 / 1500 * self.screen_width
        y = 0.04 * self.screen_height
        width = 0.4 * self.screen_width
        height = 0.05 * self.screen_height
        width2 = 1 / 3 * self.screen_width
        b = round(0.02 * self.screen_height)
        self.screen.set_clip(pygame.Rect(x,y,width * (progress/max_progress),height))
        pygame.draw.rect(self.screen,(56, 180, 252),(x,y,width,height),border_radius=b)
        self.screen.set_clip(None)
        pygame.draw.rect(self.screen,(0,0,0),(x,y,width,height),border_radius=b,width=round(5 / 1500 * self.screen_width))
        for x in range(round(self.cx - width2 / 2),round(self.cx + width / 2 + 1),round(10 / 150 * self.screen_width)):
            pygame.draw.rect(self.screen,(0,0,0),(x,y,1 / 150 * self.screen_width,height))
    def render_loadout(self):
        x = 400 / 1500 * self.screen_width
        y = 0.85 * self.screen_height
        y2 = 0.86 * self.screen_height
        width = 100 / 1500 * self.screen_width
        width2 = 110 / 1500 * self.screen_width
        width3 = width * 1.4
        width4 = width * 1.3
        offset = width / 10
        offset2 = offset * 1.5
        pygame.draw.rect(self.screen,(200,200,200),(x,y,width3 * len(self.weapons),width4))
        font = pygame.font.SysFont("Arial",round(25 / 1500 * self.screen_width),bold=True)
        i = 0
        for weapon in self.current_weapons:
            if weapon == self.current_weapon:
                color = (180,180,180)
            else:
                color = (150,150,150)
            pygame.draw.rect(self.screen,color,(offset + x + i * offset,y2,width2,width2))
            new_image = pygame.transform.scale(self.weapons[weapon][0],(width,width))
            self.screen.blit(new_image,(offset + x + i * offset,y2))
            text = font.render(str(i + 1),True,(0,0,0))
            text_rect = text.get_rect(center=(offset + x + i * offset + offset2,y2 + offset2))
            self.screen.blit(text,text_rect)
            x += width4
            i += 1
    def render_upgrade(self,upgrade,x,y,click):
        n = self.screen_width / 1500
        n2 = self.screen_height / 1000
        b = round(25 * n)
        pygame.draw.rect(self.screen,(150,150,150),(x,y,450 * n,800 * n2),border_radius=round(20 * n))
        pygame.draw.rect(self.screen,(100,100,100),(x + 30 * n,y + 30 * n2,390 * n2,390 * n2),border_radius=b)
        pygame.draw.rect(self.screen,(0,0,0),(x + 30 * n,y + 30 * n2,390 * n2,390 * n2),border_radius=b,width=round(20 * n))
        image = pygame.transform.scale(self.upgrades[upgrade][0],(350 * n2,350 * n2))
        self.screen.blit(image,(x + 50 * n,y + 25 * n2))
        font = pygame.font.SysFont("Arial",round(35 * n))
        #print(n)
        text = font.render(self.upgrades[upgrade][1],True,(0,0,0),wraplength=round(425 * n))
        rect = text.get_rect(center=(x + 225 * n,580 * n2))
        self.screen.blit(text,rect)
        rect = pygame.draw.rect(self.screen,(0,255,0),(x + 50 * n,y + 600 * n2,350 * n,100 * n2),border_radius=b)
        if rect.collidepoint(pygame.mouse.get_pos()):
            pygame.draw.rect(self.screen,(120,255,120),(x + 50 * n,y + 600 * n2,350 * n,100 * n2),border_radius=b)
            if click:
                return True
        font2 = pygame.font.SysFont("Arial",round(65 * n))
        claim = font2.render("claim",True,(0,0,0))
        self.screen.blit(claim,claim.get_rect(center=(x + 220 * n,y + 650 * n2)))
        return False
    def upgrade(self,upgrade):
        if upgrade == 1:
            self.damage_multiplier += 0.2
            self.stats = self.font3.render(f"damage multiplier: {round(self.damage_multiplier,1)} attack speed multiplier: {round(self.attack_speed,1)}",True,(0,0,0),wraplength=round(325 / 1500 * self.screen_width))
            self.stats_rect = self.level.get_rect(center=(1175 / 1500 * self.screen_width,0.02 * self.screen_height))
        elif upgrade == 2:
            self.current_weapons.append(2)
            self.upgrades_left.append(9)
        elif upgrade == 3:
            self.current_weapons.append(3)
            self.upgrades_left.append(10)
        elif upgrade == 4:
            self.current_weapons.append(4)
            self.upgrades_left.append(11)
        elif upgrade == 5:
            #self.current_weapons.append(5)
            self.current_passives.append((1,0))
            self.upgrades_left.append(12)
        elif upgrade == 6:
            self.attack_speed += 0.2
            self.stats = self.font3.render(f"damage multiplier: {round(self.damage_multiplier,1)} attack speed multiplier: {round(self.attack_speed,1)}",True,(0,0,0),wraplength=round(325 / 1500 * self.screen_width))
            self.stats_rect = self.level.get_rect(center=(1175 / 1500 * self.screen_width,0.02 * self.screen_height))
        elif upgrade == 7:
            self.max_health += 25
        elif upgrade == 8:
            self.weapons[1] = self.total_weapons[1][1]
            self.upgrades_left.append(13)
        elif upgrade == 9:
            self.weapons[2] = self.total_weapons[2][1]
            self.upgrades_left.append(14)
        elif upgrade == 10:
            self.weapons[3] = self.total_weapons[3][1]
            self.upgrades_left.append(15)
        elif upgrade == 11:
            self.weapons[4] = self.total_weapons[4][1]
            self.upgrades_left.append(16)
        elif upgrade == 12:
            self.passives[1] = self.total_passives[1][1]
            self.upgrades_left.append(17)
        elif upgrade == 13:
            self.weapons[1] = self.total_weapons[1][2]
            self.upgrades_left.append(18)
        elif upgrade == 14:
            self.weapons[2] = self.total_weapons[2][2]
            self.upgrades_left.append(19)
        elif upgrade == 15:
            self.weapons[3] = self.total_weapons[3][2]
            self.upgrades_left.append(20)
        elif upgrade == 16:
            self.weapons[4] = self.total_weapons[4][2]
            self.upgrades_left.append(21)
        elif upgrade == 17:
            self.passives[1] = self.total_passives[1][2]
            self.upgrades_left.append(22)
        elif upgrade == 18:
            self.weapons[1] = self.total_weapons[1][3]
            self.R.weapon = self.weapons[self.current_weapon][0]
            self.R.weapon_size = self.weapons[self.current_weapon][4]
        elif upgrade == 19:
            self.weapons[2] = self.total_weapons[2][3]
            self.R.weapon = self.weapons[self.current_weapon][0]
            self.R.weapon_size = self.weapons[self.current_weapon][4]
        elif upgrade == 20:
            self.weapons[3] = self.total_weapons[3][3]
            self.R.weapon = self.weapons[self.current_weapon][0]
            self.R.weapon_size = self.weapons[self.current_weapon][4]
        elif upgrade == 21:
            self.weapons[4] = self.total_weapons[4][3]
            self.R.weapon = self.weapons[self.current_weapon][0]
            self.R.weapon_size = self.weapons[self.current_weapon][4]
        elif upgrade == 22:
            self.passives[1] = self.total_passives[1][3]
            #self.R.weapon = self.weapons[self.current_weapon][0]
            #self.R.weapon_size = self.weapons[self.current_weapon][4]
        elif upgrade == 23:
            self.regen += 1
        elif upgrade == 24:
            self.current_passives.append((2,0))
            self.upgrades_left.append(25)
        elif upgrade == 25:
            self.passives[2] = self.total_passives[2][1]
            self.upgrades_left.append(26)
        elif upgrade == 26:
            self.passives[2] = self.total_passives[2][2]
            self.upgrades_left.append(27)
        elif upgrade == 27:
            self.passives[2] = self.total_passives[2][3]
        elif upgrade == 28:
            self.current_passives.append((3,0))
            self.upgrades_left.append(29)
        elif upgrade == 29:
            self.passives[3] = self.total_passives[3][1]
            self.upgrades_left.append(30)
        elif upgrade == 30:
            self.passives[3] = self.total_passives[3][2]
            self.upgrades_left.append(31)
        elif upgrade == 31:
            self.passives[3] = self.total_passives[3][3]
        elif upgrade == 32:
            self.damage_reduction = 0.9
            self.R.shield = self.R.Shield
            self.upgrades_left.append(33)
        elif upgrade == 33:
            self.damage_reduction = 0.8
            self.upgrades_left.append(34)
        elif upgrade == 34:
            self.damage_reduction = 0.7
            self.upgrades_left.append(35)
        elif upgrade == 35:
            self.damage_reduction = 0.55
            self.R.shield = self.R.Shield2
    def add_enemy(self,pos,y,type):
        self.enemies[self.R.entity_count - 1] = Enemy(pos,self.R,self.R.entity_count,y,type,self.enemy_health_multiplier)

    def remove_enemy(self,id):
        self.R.remove_entity(id)
        self.enemies.pop(id)
    def kill(self,enemy):
        n = random.randint(1,100)
        if self.enemies[enemy].type == 1:
            if n > 70:
                gem_count = 2
            else:
                gem_count = 1
        elif self.enemies[enemy].type == 2:
            if n > 40:
                gem_count = 2
            else:
                gem_count = 1
        elif self.enemies[enemy].type == 3:
            if n > 60:
                gem_count = 3
            else:
                gem_count = 2
        elif self.enemies[enemy].type == 4:
            if n > 60:
                gem_count = 4
            else:
                gem_count = 3
        for i in range(gem_count):
            self.items[self.R.entity_count - 1] = Item(self.enemies[enemy].pos,6,random.randint(-15,15),random.randint(round(math.sqrt(self.wall_height) * 4),round(math.sqrt(self.wall_height) * 7)),random.randint(-15,15),self.R,self.R.entity_count,self.enemies[enemy].y)
        self.remove_enemy(enemy)
    def tick(self):
        if not self.pause:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1 and self.sword_angle == 0:
                        weapon = self.weapons[self.current_weapon]
                        # channel = self.sword_swing.play()
                        # channel.set_volume(0.5)
                        if weapon[3] == 1:
                            #channel = self.sword_swing.play()
                            #channel.set_volume(0.8)
                            self.attack = True
                            remove_enemies = []
                            self.damaged_enemies = 0
                            for enemy in self.enemies:
                                e = self.enemies[enemy]
                                if e.current_layer == self.R.current_layer:
                                    distance = math.hypot(self.R.real_player[0] - e.pos[0],self.R.real_player[1] - e.pos[1])
                                    if distance < 50:
                                        if self.current_weapon == 2:
                                            e.stun(0.4)
                                        e.take_damage(round(weapon[5] * self.damage_multiplier),self.R.real_player,weapon[1],weapon[2],50,(-math.sin(math.radians(self.R.direction)),math.cos(math.radians(self.R.direction))))
                                        self.damaged_enemies += 1
                                        if e.health <= 0:
                                            remove_enemies.append(enemy)
                                        if self.damaged_enemies > 3:
                                            break

                            for enemy in remove_enemies:
                                self.kill(enemy)

                        elif self.last_attack > weapon[6] * max_fps / self.attack_speed:
                            rad = math.radians(self.R.direction)
                            if not self.move_dir is None:
                                rad2 = math.radians(self.R.direction + self.move_dir)
                                self.projectiles[self.R.entity_count - 1] = Projectile(self.R.real_player,(math.sin(rad) + math.sin(rad2) / 2,-math.cos(rad) - math.cos(rad2) / 2),weapon[8],self.R,self.R.entity_count,self.R.real_playerY,weapon[5],weapon[7],weapon[1],weapon[2])
                            else:
                                self.projectiles[self.R.entity_count - 1] = Projectile(self.R.real_player,(math.sin(rad),-math.cos(rad)),weapon[8],self.R,self.R.entity_count,self.R.real_playerY,weapon[5],weapon[7],weapon[1],weapon[2])
                            self.last_attack = 0
                if event.type == pygame.MOUSEWHEEL:
                    if event.y > 200:
                        if self.zoom > 1:
                            self.zoom -= 25
                    else:
                        if self.zoom < 700:
                            self.zoom += 25

            if self.health <= 0:
                if not self.played_lost:
                    #channel = self.loose.play()
                    #channel.set_volume(0.8)
                    self.played_lost = True
                pygame.event.set_grab(False)
                pygame.mouse.set_visible(True)
                self.screen.fill((0,0,0))
                text = self.font.render("You Died",True,(255,0,0))
                text_rect = text.get_rect(center=(750,450))
                self.screen.blit(text,text_rect)
                pygame.display.flip()
                return 0
            self.screen.fill((84, 252, 255))
            self.last_attack += 1
            fps = self.clock.get_fps()
            pygame.display.set_caption(f"fps:{round(fps)}")
            cos_change = 35 * math.cos(math.radians(self.start_time * (180 / max_fps)))
            self.start_time += 1
            self.h = 200 * 200 / (self.w + cos_change)
            self.user_input()
            projectiles = self.projectiles.copy()
            for projectile in projectiles:
                self.projectiles[projectile].move()
                if self.projectiles[projectile].tick > 5 * max_fps:
                    self.R.entities.pop(self.projectiles[projectile].id)
                    self.projectiles.pop(self.projectiles[projectile].id)
            remove_enemies = []
            for entity in self.enemies:
                damage = self.enemies[entity].move_towards(self.R.real_player,60 / max_fps)
                if self.enemies[entity].current_layer == self.R.current_layer:
                    self.health -= damage * self.damage_reduction
                    if damage > 0:
                        self.regen_tick = 0
                self.enemies[entity].update_pos()
                projectiles = self.projectiles.copy()
                for projectile in projectiles:
                    p = projectiles[projectile]
                    if p.current_layer == self.enemies[entity].current_layer:
                        damaged = self.enemies[entity].take_damage(round(p.damage * self.damage_multiplier),p.pos,p.knockback,p.knockback_y,30,(-projectiles[projectile].D[0],-projectiles[projectile].D[1]))
                        if damaged:
                            self.R.entities.pop(p.id)
                            self.projectiles.pop(p.id)
                self.enemies[entity].take_damage(self.enemies[entity].poison,self.enemies[entity].pos,0,0,1,None)
                if self.enemies[entity].health <= 0 and not entity in remove_enemies:
                    remove_enemies.append(entity)
            for enemy in remove_enemies:
                self.kill(enemy)
            #Update Items:
            remove_items = []
            for item in self.items:
                if self.items[item].current_layer == self.R.current_layer and self.items[item].spawn > max_fps:
                    dist = math.hypot(self.items[item].pos[0] - self.R.real_player[0],self.items[item].pos[1] - self.R.real_player[1])

                    if dist < 30:
                        self.coins += 1
                        remove_items.append(item)
                       # channel = self.coin_collect.play()
                       #  try:
                       #      channel.set_volume(1)
                       #  except AttributeError:
                       #      print("Error")
                        self.progress += 1
                        if self.progress >= self.gems_needed:
                            self.progress = self.progress - self.gems_needed
                            self.pause = True
                            pygame.event.set_grab(False)
                            pygame.mouse.set_visible(True)
                            self.current_upgrades = []
                            current_upgrades_left = self.upgrades_left.copy()
                            level = self.gems_needed * 2 - 5
                            level_font = pygame.font.Font("DepartureMonoNerdFont-Regular.otf",round(35 / 1500 * self.screen_width))
                            self.level = level_font.render(f"level: {level}",True,(0,0,0))
                            self.text_rect = self.level.get_rect(center=(self.cx - 50/1500 * self.screen_width,0.02 * self.screen_height))
                            if level < 3:
                                for upgrade in self.upgrade2:
                                    if upgrade in current_upgrades_left:
                                        current_upgrades_left.remove(upgrade)
                            if level < 6:
                                for upgrade in self.upgrade3:
                                    if upgrade in current_upgrades_left:
                                        current_upgrades_left.remove(upgrade)
                            if level < 8:
                                for upgrade in self.evolution:
                                    if upgrade in current_upgrades_left:
                                        current_upgrades_left.remove(upgrade)
                            for i in range(3):
                                upgrade = current_upgrades_left[random.randint(0,len(current_upgrades_left) - 1)]
                                self.current_upgrades.append(upgrade)
                                if upgrade in self.one_time_upgrades:
                                    current_upgrades_left.remove(upgrade)
                            self.gems_needed += 0.5
                    elif 300 > dist:
                        dx = (self.R.real_player[0] - self.items[item].pos[0]) / dist * (120 / max_fps)
                        dz = (self.R.real_player[1] - self.items[item].pos[1]) / dist * (120 / max_fps)
                        self.items[item].move(dx,dz)
            for item in remove_items:
                self.R.remove_entity(item)
                self.items.pop(item)
            for item in self.items:
                self.items[item].tick()

            #Draw Health Bars:
            self.entity_pos = self.R.ray(self.R.direction,(self.w + cos_change) / 1000 * self.screen_width,self.h / 1000 * self.screen_width,self.zoom)
            for entity in self.entity_pos:
                entity_pos = self.entity_pos[entity]
                if entity_pos[3] == 1:
                    self.enemies[entity].poison = 0
                    health_bar(self.screen,entity_pos[0] + 0.1 / 3 * self.screen_width,entity_pos[1],round(120 * 2/3 * self.screen_width / entity_pos[2]),round(20 / entity_pos[2] * self.screen_height),round(10000 / entity_pos[2]),round(2 * self.screen_width / entity_pos[2]),self.enemies[entity].max_health,self.enemies[entity].health,0,self.heart)

            # Passives:
            for key in self.current_passives:
                index = self.current_passives.index(key)
                passive = self.passives[key[0]]
                if key[1] >= passive[0] * max_fps:
                    self.passive_entities[self.passive_id] = (Passive(key[0],self,self.passive_id))
                    self.current_passives[index] = (key[0],0)
                    self.passive_id += 1
                else:
                    self.current_passives[index] = (key[0],key[1] + 1)
            passive_entities = list(self.passive_entities.values())
            for p in passive_entities:
                p.tick()

            #Spawn Enemy:
            if self.enemy_spawn > self.enemy_spawn_speed * max_fps:
                n = random.randint(1,100)
                if self.enemies_spawned < 10:
                    if n > 25:
                        type = 1
                    else:
                        type = 2
                elif self.enemies_spawned < 25:
                    if n > 60:
                        type = 2
                    elif n > 25:
                        type = 1
                    else:
                        type = 3
                elif self.enemies_spawned < 40:
                    if n > 80:
                        type = 1
                    elif n > 50:
                        type = 2
                    else:
                        type = 3
                else:
                    if n > 80:
                        type = 2
                    elif n > 40:
                        type = 3
                    else:
                        type = 4
                self.add_enemy((random.randint(200,800),random.randint(200,800)),self.R.wall_height * 5,type)
                self.enemy_spawn = 0
                self.enemies_spawned += 1
                if self.enemies_spawned % 6 == 1:
                    self.enemy_health_multiplier += 0.1
                if self.enemies_spawned % 8 == 1 and self.enemy_spawn_speed > 1.4:
                    self.enemy_spawn_speed -= 0.1
            self.enemy_spawn += 1

            brightness = 0
            #Regeneration:
            if self.health < self.max_health:
                if self.regen_tick > 3 * max_fps:
                    self.health += 0.05 * self.regen
                    brightness = abs(math.cos(math.sin(time.time() - self.regen_tick) * 6)) * 0.5
                if self.regen_tick2 > 2 * max_fps:
                    self.health += self.regen * 2
                    self.regen_tick2 = 0
            if self.health > self.max_health:
                self.health = self.max_health
            self.regen_tick2 += 1
            health_bar(self.screen,100 / 1500 * self.screen_width,0.05 * self.screen_height,0.2 * self.screen_width,0.05 * self.screen_height,10,6 / 1500 * self.screen_width,self.max_health,self.health,brightness,self.heart)
            self.regen_tick += 1

            self.render_loadout()
            n = self.screen_width / 1500
            # pygame.draw.rect(self.screen,(255,0,0),(self.cx - 25 * n,self.cy - 5 * n,50 * n,10 * n))
            # pygame.draw.rect(self.screen,(255,0,0),(self.cx - 5 * n,self.cy - 25 * n,10 * n,50 * n))
            self.screen.blit(self.level,self.text_rect)
            self.screen.blit(self.stats,self.stats_rect)
            self.render_progress(self.progress,self.gems_needed)
        else:
            click = False
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        click = True
            keys = pygame.key.get_pressed()
            if keys[pygame.K_ESCAPE]:
                self.running = False
            self.screen.fill((0,0,0))
            x_change = self.screen_width / 1500
            y = 0.1 * self.screen_height
            if self.render_upgrade(self.current_upgrades[0],25 * x_change,y,click):
                self.pause = False
                self.upgrade(self.current_upgrades[0])
                if self.current_upgrades[0] in self.one_time_upgrades:
                    self.upgrades_left.remove(self.current_upgrades[0])
            elif self.render_upgrade(self.current_upgrades[1],500 * x_change,y,click):
                self.pause = False
                self.upgrade(self.current_upgrades[1])
                if self.current_upgrades[1] in self.one_time_upgrades:
                    self.upgrades_left.remove(self.current_upgrades[1])
            elif self.render_upgrade(self.current_upgrades[2],975 * x_change,y,click):
                self.pause = False
                self.upgrade(self.current_upgrades[2])
                if self.current_upgrades[2] in self.one_time_upgrades:
                    self.upgrades_left.remove(self.current_upgrades[2])
        pygame.display.flip()
        self.clock.tick(max_fps)


    def user_input(self):
        R = self.R
        dx,dy = pygame.mouse.get_rel()
        #dx,dy = dx * 4,dy * 4
        R.change_direction(dx / 2)
        if R.direction_y + 0 - dy * 2 < 700 and R.direction_y + 0 - dy * 2 > -700:
            R.direction_y += 0 - dy * 2.5
        keys = pygame.key.get_pressed()
        pygame.mouse.set_pos((self.screen_width // 2,self.screen_height // 2))
        if keys[pygame.K_ESCAPE]:
            pygame.event.set_grab(False)
            pygame.mouse.set_visible(True)
            self.running = False
        self.move_dir = None
        if keys[pygame.K_w]:
            R.move(R.direction,self.speed)
            self.move_dir = 0
        if keys[pygame.K_s]:
            R.move(R.direction,- self.speed)
            self.move_dir = 180
        if keys[pygame.K_a]:
            R.move(R.direction + 90,- self.speed)
            R.player_direction = 0
            self.move_dir = -90
        if keys[pygame.K_d]:
            R.move(R.direction + 90,self.speed)
            R.player_direction = 1
            self.move_dir = 90

        self.old_current_weapons = self.current_weapon
        if keys[pygame.K_1]:
            self.current_weapon = self.current_weapons[0]
        if keys[pygame.K_2]:
            if len(self.current_weapons) > 1:
                self.current_weapon = self.current_weapons[1]
        if keys[pygame.K_3]:
            if len(self.current_weapons) > 2:
                self.current_weapon = self.current_weapons[2]
        if keys[pygame.K_4]:
            if len(self.current_weapons) > 3:
                self.current_weapon = self.current_weapons[3]
        if keys[pygame.K_5]:
            if len(self.current_weapons) > 4:
                self.current_weapon = self.current_weapons[4]
        if not self.old_current_weapons == self.current_weapon:
            R.weapon = self.weapons[self.current_weapon][0]
            R.weapon_size = self.weapons[self.current_weapon][4]
        rad = math.radians(R.direction)
        rad2 = math.atan(R.direction_y / 500)
        R.p_offset = (-self.zoom * math.sin(rad),self.zoom * math.cos(rad),self.zoom * 500 * -math.sin(rad2))
        R.player = (R.real_player[0] + R.p_offset[0],R.real_player[1] + R.p_offset[1])
        R.playerY = (R.real_playerY + R.p_offset[2])
        for i in range(round(3 * (60 / max_fps))):
            R.playerVy -= 30
            R.real_playerY += R.playerVy
            if R.current_layer == 1:
                if R.real_playerY <= 0:
                    self.stretch = False
                    R.real_playerY = 0
                    R.playerVy = 0

                    if keys[pygame.K_SPACE]:
                        R.playerVy = math.sqrt(self.wall_height) * 9
                        self.stretch = True

                else:
                    self.stretch =  True
            elif R.current_layer <= R.layers + 1:
                collide = raycaster.check_collision(R.real_player,R.current_layer - 1,R.rect)
                if collide and R.real_playerY <= R.wall_height * (R.current_layer - 1):
                    R.real_playerY = R.wall_height * (R.current_layer - 1)
                    self.vw -= R.playerVy / 300
                    R.playerVy = 0

                    self.stretch = False
                    if keys[pygame.K_SPACE]:
                        R.playerVy = math.sqrt(self.wall_height) * 9
                        self.stretch = True

                else:
                    self.stretch = True
            R.current_layer = math.ceil((R.real_playerY + 0.1) / R.wall_height)
        if self.stretch:
            self.vw = -R.playerVy / 125
            self.stretch = False
        self.vw += (200 - self.w) / 10

        old_w = self.w

        self.w += self.vw
        if (old_w < 200 and self.w > 200) or (old_w > 200 and self.w < 200):
            self.vw *= -0.9

        if self.vw < 0:
            self.vw = 1
        if self.weapons[self.current_weapon][3] == 1:
            if self.attack:
                self.sword_angle -= self.attack_speed * self.weapons[self.current_weapon][6] * (60 / max_fps)
                # self.sword_angle += (-45 - self.sword_angle) / self.weapons[self.current_weapon][6]
                # if abs(-45 - self.sword_angle) < 5:
                #     self.sword_angle = -45
                #     self.attack = False
                if self.sword_angle < -44:
                    self.sword_angle = -45
                    self.attack = False
            else:
                #self.sword_angle += (0 - self.sword_angle) / self.weapons[self.current_weapon][6]
                self.sword_angle += self.attack_speed * self.weapons[self.current_weapon][6] * (60 / max_fps)
                if self.sword_angle > -1:
                    self.sword_angle = 0
            # if abs(self.sword_angle) < 45 / self.weapons[self.current_weapon][6]:
            #     self.sword_angle = 0

        else:
            self.sword_angle = 0

        R.sword_angle = self.sword_angle
