import pygame
import math
import time
#from multiprocessing import Pool
from cmath import inf
import os
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
def check_collision(pos,layer,rects):
    if layer <= len(rects) - 1:
        for rect in rects[layer]:
            if pos[0] >= rect[0] and pos[1] >= rect[1]:
                if pos[0] <= rect[0] + rect[2] and pos[1] <= rect[1] + rect[3]:
                    return True
        return False
    else:
        return False
def trace_ray(args):
    p,direction,layer,x_pos,walls,used_walls,rects,player_dir,wall_height,direction_y,playerY,entities = args
    rad = math.radians(direction)
    D = (math.sin(rad),-math.cos(rad))
    point = p
    if layer == 1:
        point2 = p
    else:
        point2 = None
    collisions = []
    collisions2 = []
    top = []
    collide_type = 0
    current_wall = None
    if check_collision(p,layer,rects):
        item = {"pos":p,
                "dist":0.01,
                "direction":direction,
                "x":x_pos,
                "layer":layer,
                "top":False,
                "entity":False}
        top.append(item)
        collide_type = 1
    while (not point is None) or (not point2 is None):
        collide = (None,inf,None)
        if not point is None:
            for wall in walls[layer]:
                if wall == current_wall:
                    continue
                x = wall[5] - (wall[4][0] * point[0] + wall[4][1] * point[1])
                y = wall[4][0] * D[0] + wall[4][1] * D[1]
                if y == 0:
                    continue
                t = x/y
                if t < 0:
                    continue
                if t > collide[1]:
                    continue
                pos = (point[0] + D[0] * t,point[1] + D[1] * t)
                a = abs(pos[0] - wall[0][0]) + abs(pos[0] - wall[1][0])
                b = abs(pos[1] - wall[0][1]) + abs(pos[1] - wall[1][1])
                if round(a,3) == wall[2] and round(b,3) == wall[3]:
                    collide = (pos,t,wall)
                else:
                    pass
            current_wall = collide[2]
            point = collide[0]
            if not point is None:
                item = {"pos":point,
                        "dist":math.hypot(p[0] - point[0],p[1] - point[1]),
                        "direction":direction,
                        "x":x_pos,
                        "layer":layer,
                        "top":False,
                        "entity":False}
                if current_wall in used_walls:
                    collisions.append(item)

                point = (point[0] + D[0] * 4,point[1] + D[1] * 4)
                if collide_type == 0:
                    collide_type = 1
                    top.append(item)
                else:
                    collide_type = 0
                    top.append(item)
                    collisions2.append(top)
                    top = []
        collide = (None,inf,None)
        if not point2 is None:
            if layer == 1:
                for entity in entities.values():
                    for wall in entity:
                        x = wall[5] - (wall[4][0] * point2[0] + wall[4][1] * point2[1])
                        y = wall[4][0] * D[0] + wall[4][1] * D[1]
                        if y == 0:
                            continue
                        t = x/y
                        if t <= 0:
                            continue
                        if t > collide[1]:
                            continue
                        pos = (point2[0] + D[0] * t,point2[1] + D[1] * t)
                        a = abs(pos[0] - wall[0][0]) + abs(pos[0] - wall[1][0])
                        b = abs(pos[1] - wall[0][1]) + abs(pos[1] - wall[1][1])
                        if round(a,3) == wall[2] and round(b,3) == wall[3]:
                            collide = (pos,t,wall)
                        else:
                            pass
                current_wall2 = collide[2]
                point2 = collide[0]
                if not point2 is None:
                    item = {"pos":point2,
                            "dist":math.hypot(p[0] - point2[0],p[1] - point2[1]),
                            "direction":direction,
                            "x":x_pos,
                            "layer":layer,
                            "top":False,
                            "entity":True,
                            "player":False,
                            "texture": current_wall2[8],
                            "id":current_wall2[7][0],
                            "size":current_wall2[7][1],
                            "lightness":current_wall2[7][2],
                            "type":current_wall2[7][3]}
                    point2 = (point2[0] + D[0] * 4,point2[1] + D[1] * 4)
                    collisions.append(item)

    for value in collisions2:
        x_change = value[1]["pos"][0] - value[0]["pos"][0]
        y_change = value[1]["pos"][1] - value[0]["pos"][1]
        start_y = (wall_height // value[0]["dist"]) * ((4.5 - layer))
        start_y += playerY / value[0]["dist"]
        end_y = (wall_height // value[1]["dist"]) * ((4.5 - layer))
        end_y += playerY / value[1]["dist"]
        real_y_change = start_y - end_y
        if real_y_change == 0:
            continue
        dist2 = value[1]["dist"]
        dist = dist2 - value[0]["dist"]
        if real_y_change > dist:
            real_y_change = dist
        dx = x_change / real_y_change
        dy = y_change / real_y_change
        dd = dist / real_y_change
        curr_x = value[0]["pos"][0]
        curr_y = value[0]["pos"][1]
        curr_dist = value[0]["dist"]
        for i in range(round(real_y_change / 4)):
            item = {"pos":(curr_x,curr_y),
                    "dist":curr_dist,
                    "direction":direction,
                    "x":x_pos,
                    "layer":layer,
                    "top":True,
                    "entity":False}
            collisions.append(item)
            curr_dist += dd * 8
            if curr_dist >= dist2:
                break
            curr_x += dx * 8
            curr_y += dy * 8

    return collisions
class Raycaster:
    def __init__(self,screen,wall_height,fov,ray_count,cpu_count,weapon):
        self.walls = {}
        self.rect = {0:[]}
        self.entities = {}
        self.entity_y = {}
        self.entity_count = 0
        self.layers = 8

        for i in range(self.layers):
            self.walls[i + 1] = []
            self.rect[i + 1] = []


        self.width,self.height = screen.get_size()
        self.cx,self.cy = self.width / 2,self.height / 2
        self.player = (750,0)
        self.p_offset = (0,500,0)
        self.real_player = (750,500)
        self.real_playerY = 0
        self.playerY = 0
        self.playerVy = 0
        self.current_layer = 1
        self.screen = screen
        self.wall_height = wall_height
        self.slime = pygame.image.load("Slime.png").convert_alpha()
        self.zombie = pygame.image.load("Zombie.png").convert_alpha()
        self.slime_ball = pygame.image.load("Slime ball.png").convert_alpha()
        self.hammer = pygame.image.load("Hammer.png").convert_alpha()
        self.coin = pygame.image.load("coin.png").convert_alpha()
        self.gem = pygame.image.load("blue gem.png").convert_alpha()
        self.bow = pygame.image.load("Bow.png").convert_alpha()
        self.arrow = pygame.image.load("arrow.png").convert_alpha()
        self.knife = pygame.image.load("throwing knife.png").convert_alpha()
        self.zombie2 = pygame.image.load("Zombie2.png").convert_alpha()
        self.zombie3 = pygame.image.load("Zombie3.png").convert_alpha()
        self.zombie4 = pygame.image.load("Zombie4.png").convert_alpha()
        self.shuriken = pygame.image.load("Shuriken.png").convert_alpha()
        self.slime_cannon = pygame.image.load("Slime cannon.png").convert_alpha()
        self.lightning = pygame.image.load("Lightning.png").convert_alpha()
        self.lightning2 = pygame.image.load("Lightning2.png").convert_alpha()
        self.slime_puddle = pygame.image.load("slime puddle.png").convert_alpha()
        self.fire = pygame.image.load("fire.png").convert_alpha()
        self.Shield = pygame.image.load("Shield.png").convert_alpha()
        self.Shield2 = pygame.image.load("Shield2.png").convert_alpha()
        self.shield = None
        self.weapon = weapon
        self.weapon_size = 1
        self.different_textures = {}
        self.image_id = {1:self.slime,
                         2:self.zombie,
                         3:self.slime_ball,
                         4:self.hammer,
                         5:self.coin,
                         6:self.gem,
                         7:self.bow,
                         8:self.arrow,
                         9:self.knife,
                         10:self.zombie2,
                         11:self.zombie3,
                         12:self.slime_cannon,
                         13:self.shuriken,
                         14:self.zombie4,
                         15:self.lightning,
                         16:self.lightning2,
                         17:self.slime_puddle,
                         18:self.fire}
        self.direction = 0
        self.direction_y = 0
        self.textures = True
        self.ray_count = ray_count
        self.fov = fov
        self.world_width = 2000
        self.world_height = 2000
        self.map = []
        self.top_map = []
        for i in range(self.layers * self.world_width * self.world_height):
            self.top_map.append(None)
            self.map.append(None)
        #self.pool = Pool(processes=cpu_count)
        self.sword_angle = 0
        self.player_direction = 1


    #add/remove objects:
    def get_key(self,texture,size,rotation):
        return (texture,round(size / 5) * 5,round((rotation % 360) / 10) * 10)
    def remove_entity(self,id):
        del self.entities[id]
        del self.entity_y[id]
    def update_entity_y(self,id,y):
        self.entity_y[id] = y
    def update_entity_pos(self,id,pos,lightness,type):
        self.entities[id][0] = self.replace(pos,(pos[0] + 15,pos[1])) + ((id,self.entities[id][0][7][1],lightness,type),self.entities[id][0][8])
        self.entities[id][1] = self.replace(pos,(pos[0],pos[1] + 15)) + ((id,self.entities[id][1][7][1],lightness,type),self.entities[id][1][8])
        # self.entities[id][2] = self.replace((pos[0] + 15,pos[1]),(pos[0] + 10,pos[1] + 30)) + ((id,self.entities[id][2][7][1],lightness,type),self.entities[id][2][8])
        # self.entities[id][3] = self.replace((pos[0],pos[1] + 15),(pos[0] + 10,pos[1] + 30)) + ((id,self.entities[id][3][7][1],lightness,type),self.entities[id][3][8])
    def add_entity(self,pos,texture,size,y,type):
        self.entities[self.entity_count] = []
        self.entity_y[self.entity_count] = y
        self.add_wall(pos,(pos[0] + 15,pos[1]),None,texture,True,(self.entity_count,size,0,type))
        self.add_wall(pos,(pos[0],pos[1] + 15),None,texture,True,(self.entity_count,size,0,type))
        # self.add_wall((pos[0] + 15,pos[1] + 15),(pos[0] + 15,pos[1]),None,texture,True,(self.entity_count,size,0,type))
        # self.add_wall((pos[0] + 15,pos[1] + 15),(pos[0],pos[1] + 15),None,texture,True,(self.entity_count,size,0,type))
        self.entity_count += 1
        #self.entities[layer].append((len(self.walls[layer])) - 1)
    def replace(self,pos1,pos2):
        width = abs(pos1[0] - pos2[0])
        height = abs(pos1[1] - pos2[1])
        normal = self.normal(pos1,pos2)
        d = pos1[0] * normal[0] + pos1[1] * normal[1]
        return pos1,pos2,width,height,normal,d,True
    def add_wall(self,pos1,pos2,layer,texture,entity,id):
        width = abs(pos1[0] - pos2[0])
        height = abs(pos1[1] - pos2[1])
        normal = self.normal(pos1,pos2)
        d = pos1[0] * normal[0] + pos1[1] * normal[1]
        if entity:
            self.entities[id[0]].append((pos1,pos2,width,height,normal,d,entity,id,texture))
        else:
            self.walls[layer].append((pos1,pos2,width,height,normal,d,entity))
            dist = self.dist(pos1,pos2)
            dx = (pos1[0] - pos2[0]) / dist
            dy = (pos1[1] - pos2[1]) / dist
            x = pos2[0]
            y = pos2[1]
            for i in range(math.ceil(dist)):
                self.map[self.world_width * self.world_height * (layer - 1) + math.floor(y) * self.world_width + math.floor(x)] = (round(i / 2) % texture.get_size()[0],texture)
                x += dx
                y += dy
    def add_rect(self,x,y,width,height,layer,texture,top_texture):
        self.add_wall((x,y),(x + width,y),layer,texture,False,None)
        self.add_wall((x + width,y),(x + width,y + height),layer,texture,False,None)
        self.add_wall((x + width,y + height),(x,y + height),layer,texture,False,None)
        self.add_wall((x,y + height),(x,y),layer,texture,False,None)
        self.rect[layer].append((x,y,width,height))
        i1 = 0
        size = top_texture.get_size()[0]
        for y2 in range(y,y + height):
            i2 = 0
            for x2 in range(x,x + width):
                self.top_map[x2 + y2 * self.world_width + (layer - 1) * self.world_width * self.world_height] = top_texture.get_at((math.floor(i2) % size,math.floor(i1) % size))
                i2 += 1 / (size / 16)
            i1 += 1 / (size / 16)



    def line(self,id,pos1,pos2,brightness,texture,dist2):
        x_change = pos2[0] - pos1[0]
        y_change = pos2[1] - pos1[1]
        dist = self.dist(pos1,pos2)
        dx = x_change / dist
        dy = y_change / dist
        x = pos1[0]
        y = pos1[1]
        size = texture.get_size()[0]
        offset = dist / size
        for i in range(size):
            color = texture.get_at((id,i % size))
            #color = (255,0,0)
            pygame.draw.rect(self.screen,(color[0] * brightness,color[1] * brightness,color[2] * brightness),(x,y,(offset + 1) * dist2 * math.tan(math.radians(self.fov / self.ray_count)),(offset + 1)))
            x += dx * offset
            y += dy * offset

    def change_direction(self,n):
        self.direction += n
    def move(self,d,steps):
        old_pos = self.real_player
        self.real_player = (self.real_player[0] + math.sin(math.radians(d)) * steps,self.real_player[1] - math.cos(math.radians(d)) * steps)
        #self.real_player = (self.player[0] + self.p_offset[0],self.player[1] + self.p_offset[1])
        if not self.current_layer > self.layers:
            check = check_collision(self.real_player,self.current_layer,self.rect)
            if check:
                self.real_player = old_pos


    def dist(self,pos1,pos2):
        vector = (pos2[0] - pos1[0],0 - (pos2[1] - pos1[1]))
        return math.hypot(vector[0],vector[1])
    def normal(self,pos1,pos2):
        vector1 = (pos2[0] - pos1[0],0 - (pos2[1] - pos1[1]))
        normal = (vector1[1],vector1[0])
        return normal

    def ray(self,dir,w,h,zoom):
        self.values = []
        self.segment = 1500 // self.ray_count
        arguments = []
        for j in range(1,self.layers + 1):
            self.used_walls = []
            closest_pos = []
            for rect in self.rect[j]:
                rect_pos = []
                rect_pos.append((rect[0],rect[1]))
                rect_pos.append((rect[0] + rect[2],rect[1]))
                rect_pos.append((rect[0] + rect[2],rect[1] + rect[3]))
                rect_pos.append((rect[0],rect[1] + rect[3]))
                smallest_dist = inf
                index = None
                for i in range(4):
                    if self.dist(rect_pos[i],self.player) < smallest_dist:
                        smallest_dist = self.dist(rect_pos[i],self.player)

                        index = i
                closest_pos.append(rect_pos[index])
            for wall in self.walls[j]:
                if wall[0] in closest_pos or wall[1] in closest_pos:
                    self.used_walls.append(wall)
            #print(len(used_walls),len(self.rect[j]))

            current_dir = dir - self.fov / 2
            for i in range(self.ray_count):
                arguments.append((self.player,current_dir + i * (self.fov / self.ray_count),j,i,self.walls,self.used_walls,self.rect,dir,self.wall_height,self.direction_y,self.playerY,self.entities))

        #values = self.pool.map(trace_ray,arguments)
        values = []
        for p in arguments:
            values.append(trace_ray(p))
        for value in values:
            self.values.extend(value)
        #     print(direction)
        item = {"dist":zoom,
                "x":self.ray_count / 2,
                "entity":True,
                "y":self.cy,
                "player":True,
                "size":self.weapon_size
                }
        self.values.append(item)

        self.values = sorted(self.values,key=lambda x:x["dist"],reverse=True)
        #values2 = sorted(values2,key=lambda x: x[0]["layer"])
        drawn_entities = {}
        entity_pos = {}
        for i in range(self.entity_count):
            drawn_entities[i + 1] = []
        for collide in self.values:
            if collide["entity"]:
                if collide["player"]:
                    y = collide["y"] + self.direction_y + self.p_offset[2] / zoom
                    new_texture1 = pygame.transform.scale(self.slime,(w * self.cy / collide["dist"],h * self.cy / collide["dist"]))
                    size = (75 * self.cx / collide["dist"] * collide["size"])
                    new_texture2 = pygame.transform.scale(self.weapon,(size,80 * self.cx / collide["dist"] * collide["size"]))
                    new_texture2 = pygame.transform.rotate(new_texture2,self.sword_angle)
                    w2 = w / 3000 * self.width
                    slime_x = collide["x"] * (self.width // self.ray_count) - w2
                    sword_x = slime_x + w2 + 0.02 * self.width
                    shield_x = sword_x - 0.02 * self.width
                    y_change = 0.12 * self.height
                    if self.player_direction == 0:
                        new_texture1 = pygame.transform.flip(new_texture1,flip_x=True,flip_y=False)
                        new_texture2 = pygame.transform.flip(new_texture2,flip_x=True,flip_y=False)
                        sword_x = slime_x + w2 - (170 / 1500 * (1 + (collide["size"] - 1) / 2)) * self.width
                        shield_x = sword_x + 0.02 * self.width
                    y2 = (230 - h) / 1000 * self.height
                    self.screen.blit(new_texture1,(slime_x,y + y2))
                    if not self.shield is None:
                        shield = pygame.transform.scale(self.shield,(75 * self.cx / collide["dist"],80 * self.cx / collide["dist"]))
                        self.screen.blit(shield,(shield_x,y + (y2 - size) / 3 + y_change))
                    self.screen.blit(new_texture2,(sword_x,y + (y2 - size) / 1.5 + y_change))

                elif not collide["id"] in drawn_entities[collide["layer"]]:
                    texture = self.image_id[collide["texture"]]
                    x_pos = collide["x"] * (self.width // self.ray_count)
                    dist = collide["dist"] * math.cos(math.radians(abs(dir - collide["direction"])))
                    y_pos = self.height // 2 + self.direction_y - self.wall_height // 2 * 3 // dist + (self.wall_height // dist) * ((3-collide["layer"]))
                    y_pos += self.playerY / dist
                    y_pos -= self.entity_y[collide["id"]] / dist
                    size = 100 * self.height * collide["size"] / collide["dist"]
                    if size > 1500:
                        size = 1500


                    if not (collide["type"] == 1 or collide["type"] == 2 or collide["type"] == 3):
                        if collide["type"][0] == 0:
                            turn_dir = (time.time() - collide["type"][1]) * 360
                            if not self.different_textures.__contains__(self.get_key(texture,size,turn_dir)):
                                new_texture = pygame.transform.scale(texture,(size,size))
                                new_texture = pygame.transform.rotate(new_texture,turn_dir)
                                self.different_textures[self.get_key(texture,size,turn_dir)] = new_texture
                            else:
                                new_texture = self.different_textures[self.get_key(texture,size,turn_dir)]
                            rect = new_texture.get_rect(center=(x_pos - size / 2,y_pos - size / 2))
                            self.screen.blit(new_texture,rect)
                        elif collide["type"][0] == 4:
                            if not self.different_textures.__contains__(self.get_key(texture,size,0)):
                                new_texture = pygame.transform.scale(texture,(size,size))
                                self.different_textures[self.get_key(texture,size,0)] = new_texture
                            else:
                                new_texture = self.different_textures[self.get_key(texture,size,0)]
                            new_texture.set_alpha(collide["type"][1])
                            self.screen.blit(new_texture,(x_pos - size / 2,y_pos - size / 2))
                    else:
                        if not self.different_textures.__contains__(self.get_key(texture,size,0)):
                            new_texture = pygame.transform.scale(texture,(size,size))
                            self.different_textures[self.get_key(texture,size,0)] = new_texture
                        else:
                            new_texture = self.different_textures[self.get_key(texture,size,0)]
                        if not collide["lightness"] == 0:
                            new_texture = pygame.transform.hsl(new_texture,lightness=collide["lightness"])
                        self.screen.blit(new_texture,(x_pos - size / 2,y_pos - size / 2))
                    entity_pos[collide["id"]] = (x_pos - size / 2,y_pos - size / 2,collide["dist"],collide["type"])
                    drawn_entities[collide["layer"]].append(collide["id"])
                continue
            pos = collide["pos"]
            dist = collide["dist"]
            dist *= math.cos(math.radians(abs(dir - collide["direction"])))
            x_pos = collide["x"] * (self.width // self.ray_count)

            # pygame.draw.line(self.screen,color,start_pos,end_pos,1500 // count)
            n = (self.wall_height / dist / 100)
            if n > 1:
                n = 1
            if not collide["top"]:
                start_pos = (x_pos,self.height // 2 + self.direction_y - self.wall_height // 2 * 3 // dist + (self.wall_height // dist) * ((3-collide["layer"])))
                end_pos = (x_pos,self.height // 2 + self.direction_y - self.wall_height // 2 * 3 // dist + (self.wall_height // dist) * ((3-collide["layer"] + 1)))
                start_pos = (start_pos[0],start_pos[1] + (self.playerY / dist))
                end_pos = (end_pos[0],end_pos[1] + (self.playerY / dist))
                if self.textures:
                    item = self.map[self.world_width * self.world_height * (collide["layer"] - 1) + math.floor(pos[1]) * self.world_width + math.floor(pos[0])]
                    if item is None:
                        item = self.map[self.world_width * self.world_height * (collide["layer"] - 1) + math.floor(pos[1]) * self.world_width+ (math.floor(pos[0]) + 1)]
                        if item is None:
                            item = self.map[self.world_width * self.world_height * (collide["layer"] - 1) + math.floor(pos[1]) * self.world_width + (math.floor(pos[0]) - 1)]
                            if item is None:
                                item = self.map[self.world_width * self.world_height * (collide["layer"] - 1) + (math.floor(pos[1]) + 1) * self.world_width + math.floor(pos[0])]
                                if item is None:
                                    item = self.map[self.world_width * self.world_height * (collide["layer"] - 1) + (math.floor(pos[1]) - 1) * self.world_width + math.floor(pos[0])]
                    if not item is None:
                        self.line(item[0],start_pos,end_pos,n,item[1],dist)

                else:
                    pygame.draw.line(self.screen,(200 * n,0,0),start_pos,end_pos,1500 // self.ray_count)
            else:
                if self.playerY >= (collide["layer"] - 1) * self.wall_height:
                    if not check_collision(collide["pos"],collide["layer"] + 1,self.rect):
                        start_pos = (x_pos,self.cy + self.direction_y - self.wall_height // 2 * 3 // dist + (self.wall_height // dist) * ((3 - collide["layer"])))
                        start_pos = (start_pos[0],start_pos[1] + (self.playerY / dist))
                        color = self.top_map[4000000 * (collide["layer"] - 1) + (math.floor(pos[0])) + math.floor(pos[1]) * 2000]

                        if not color is None:
                            color = (color[0] * n,color[1] * n,color[2] * n)

                            size = 4 * self.width / dist
                            size2 = size * collide["dist"] * math.tan(math.radians(self.fov / self.ray_count))

                            pygame.draw.rect(self.screen,color,(start_pos[0],start_pos[1],size2,size * 1.2))


                else:
                    if self.playerY <= (collide["layer"] - 1) * self.wall_height:
                        if not check_collision(collide["pos"],collide["layer"] - 1,self.rect):

                            start_pos = (x_pos,self.cy + self.direction_y - self.wall_height // 2 * 3 // dist + (self.wall_height // dist) * ((3 - collide["layer"] + 1)))
                            start_pos = (start_pos[0],start_pos[1] + (self.playerY / dist))
                            color = self.top_map[4000000 * (collide["layer"] - 1) + (math.floor(pos[0])) + math.floor(pos[1]) * 2000]

                            if not color is None:
                                color = (color[0] * n,color[1] * n,color[2] * n)
                                size = 4 * self.width / dist
                                size2 = size * collide["dist"] * math.tan(math.radians(self.fov / self.ray_count))
                                pygame.draw.rect(self.screen,color,(start_pos[0],start_pos[1],size2,size * 1.2))
        return entity_pos




