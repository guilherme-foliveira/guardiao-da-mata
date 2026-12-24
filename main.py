
"""
=====================================================================
  GUARDIÃO DA MATA  -  Bomberman com Folclore Brasileiro (Pygame)
=====================================================================


"""
import math
import os
import random
import sys
import unicodedata
from array import array


if sys.platform.startswith("win"):
    os.environ.setdefault("SDL_AUDIODRIVER", "directsound")

import pygame


SCREEN_W, SCREEN_H = 1280, 720
FPS = 60

SPR = 16                      
TILE = 48                     
COLS, ROWS = 15, 11          
MAP_W, MAP_H = COLS * TILE, ROWS * TILE
MAP_X = (SCREEN_W - MAP_W) // 2          
MAP_Y = 108                              

EMPTY, WALL, BRUSH = 0, 1, 2             

BOMB_FUSE = 3               
EXPLOSION_TIME = 0.55        
DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1)]
FACE_OF = {(1, 0): "right", (-1, 0): "left", (0, 1): "down", (0, -1): "up"}


LEVELS = [
    {"name": "Clareira Sombria", "enemies": {"curupira": 5}, "brush": 0.62, "time": 240},
    {"name": "Rio das Brasas", "enemies": {"curupira": 2, "boitata": 2}, "brush": 0.58, "time": 240},
    {"name": "Coração da Mata", "enemies": {"curupira": 2, "boitata": 2, "mula": 2}, "brush": 0.55, "time": 270},
]

POWERUPS = { 
    "fogo": ("Fogo de Tupã", "+1 alcance da explosão"),
    "semente": ("Semente Extra", "+1 semente ao mesmo tempo"),
    "saci": ("Passo do Saci", "Mais velocidade"),
    "erva": ("Erva de Cura", "+1 vida (ou escudo)"),
}

STORY_TEXT = (
    "Uma névoa sombria despertou a fúria antiga da mata. As entidades protetoras "
    "perderam o controle e agora ameaçam destruir o equilíbrio da floresta. "
    "Como o último Guardião da Mata, você deve usar sementes explosivas mágicas "
    "(frutos de urucum e guaraná) para abrir caminho, purificar a floresta e "
    "acalmar os espíritos corrompidos."
)

MUSIC_KEY = {"menu": "menu", "lore": "menu", "story": "story", "play": "play",
             "gameover": "over", "victory": "win"}

GOLD = (255, 214, 64)
WHITE = (240, 240, 235)
LIGHT_GREEN = (150, 230, 140)
RED = (225, 60, 50)



def _new():
    return pygame.Surface((SPR, SPR), pygame.SRCALPHA)


def _r(s, c, x, y, w, h):
    pygame.draw.rect(s, c, (x, y, w, h))


def _outline(s, color=(26, 16, 14)):
    
    out = _new()
    sil = pygame.mask.from_surface(s).to_surface(setcolor=color, unsetcolor=(0, 0, 0, 0))
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        out.blit(sil, (dx, dy))
    out.blit(s, (0, 0))
    return out


class Sprites:
    

   
    @staticmethod
    def grass(v):
        bases = [(74, 150, 64), (68, 142, 58), (80, 158, 70)]
        s = _new()
        s.fill(bases[v % 3])
        rng = random.Random(v * 31 + 7)
        for _ in range(9):
            x, y = rng.randrange(1, 15), rng.randrange(2, 16)
            c = (98, 180, 82) if rng.random() < 0.55 else (50, 114, 46)
            s.set_at((x, y), c)
            s.set_at((x, y - 1), c)
        if v == 1:
            s.set_at((11, 4), (250, 235, 110))
            s.set_at((3, 11), (250, 250, 250))
        return s

    @staticmethod
    def tree(v=0):  
        s = _new()
        s.fill((40, 98, 44))
        _r(s, (98, 62, 34), 6, 8, 4, 8)
        _r(s, (66, 40, 22), 6, 8, 1, 8)
        _r(s, (66, 40, 22), 9, 12, 1, 4)
        for cx, cy, r, c in [(4, 6, 4, (28, 104, 48)), (12, 6, 4, (28, 104, 48)),
                             (8, 4, 5, (36, 126, 56)), (8, 8, 4, (26, 96, 44))]:
            pygame.draw.circle(s, c, (cx, cy), r)
        pygame.draw.circle(s, (72, 172, 84), (7, 3), 2)
        pygame.draw.circle(s, (60, 150, 70), (11, 5), 1)
        pygame.draw.circle(s, (60, 150, 70), (3, 6), 1)
        return s

    @staticmethod
    def rock(v=0):  
        s = _new()
        s.fill((48, 100, 52))
        pygame.draw.polygon(s, (122, 128, 134), [(2, 14), (1, 8), (4, 3), (10, 2), (14, 5), (15, 13), (12, 15), (4, 15)])
        pygame.draw.polygon(s, (88, 94, 102), [(1, 10), (15, 10), (15, 13), (12, 15), (4, 15), (2, 14)])
        for p in [(5, 4), (6, 4), (6, 5), (9, 3), (10, 3), (11, 4), (3, 7), (4, 7)]:
            s.set_at(p, (176, 182, 186))
        for p in [(4, 5), (5, 5), (3, 6), (9, 4), (10, 4), (11, 5), (7, 13), (8, 13), (8, 14), (12, 12), (2, 11)]:
            s.set_at(p, (70, 156, 62))
        return s

    @staticmethod
    def bush(v=0):  
        s = Sprites.grass(0)
        for cx, cy, r in [(5, 9, 5), (11, 9, 5), (8, 6, 5), (8, 10, 5)]:
            pygame.draw.circle(s, (26, 98, 40), (cx, cy), r)
        for cx, cy, r in [(6, 7, 3), (11, 8, 3), (8, 5, 2), (5, 11, 2)]:
            pygame.draw.circle(s, (46, 142, 58), (cx, cy), r)
        for p in [(6, 5), (7, 4), (10, 6), (12, 8), (4, 8)]:
            s.set_at(p, (104, 200, 96))
        for p in [(4, 10), (9, 8), (12, 11), (7, 12)]:
            s.set_at(p, (226, 50, 62))
            s.set_at((p[0], p[1] - 1), (255, 140, 150))
        return s

    @staticmethod
    def log(v=0):  
        s = Sprites.grass(2)
        _r(s, (126, 80, 42), 2, 4, 13, 9)
        _r(s, (88, 52, 28), 2, 7, 13, 1)
        _r(s, (88, 52, 28), 2, 10, 13, 1)
        _r(s, (150, 98, 54), 2, 4, 13, 1)
        pygame.draw.ellipse(s, (196, 146, 84), (0, 3, 6, 11))
        pygame.draw.ellipse(s, (150, 100, 52), (1, 5, 4, 7), 1)
        s.set_at((3, 8), (150, 100, 52))
        for p in [(8, 4), (9, 4), (12, 4), (7, 12), (11, 12)]:
            s.set_at(p, (70, 150, 62))
        _r(s, (88, 52, 28), 13, 2, 2, 2)
        return s

    
    @staticmethod
    def seed(v=0):
        s = _new()
        if v == 0:   
            pygame.draw.circle(s, (200, 36, 40), (8, 9), 6)
            pygame.draw.circle(s, (245, 240, 225), (8, 7), 3)
            pygame.draw.circle(s, (20, 14, 14), (8, 7), 2)
            s.set_at((7, 6), (140, 140, 140))
            s.set_at((5, 11), (255, 120, 110))
            _r(s, (50, 140, 60), 8, 2, 1, 2)
        else: 
            for dx, dy in [(0, -7), (0, 7), (7, 0), (-7, 0), (5, 5), (-5, 5), (5, -5), (-5, -5)]:
                pygame.draw.line(s, (130, 22, 20), (8, 8), (8 + dx, 8 + dy))
            pygame.draw.circle(s, (206, 44, 30), (8, 8), 5)
            pygame.draw.circle(s, (240, 90, 40), (7, 7), 2)
            for p in [(9, 9), (10, 8), (7, 10)]:
                s.set_at(p, (255, 190, 60))
        return _outline(s)

    
    @staticmethod
    def powerup_fogo(v=0):
        s = _new()
        pygame.draw.circle(s, (120, 30, 20), (8, 8), 7)
        pygame.draw.polygon(s, (255, 150, 30), [(8, 2), (11, 6), (12, 10), (8, 14), (4, 10), (5, 6)])
        pygame.draw.polygon(s, (255, 232, 96), [(8, 6), (10, 9), (8, 13), (6, 10)])
        return _outline(s)

    @staticmethod
    def powerup_semente(v=0):
        s = _new()
        pygame.draw.circle(s, (70, 40, 96), (8, 8), 7)
        pygame.draw.circle(s, (220, 40, 44), (5, 10), 3)
        pygame.draw.circle(s, (220, 40, 44), (11, 10), 3)
        s.set_at((4, 9), (255, 160, 150))
        s.set_at((10, 9), (255, 160, 150))
        _r(s, WHITE, 7, 2, 2, 5)
        _r(s, WHITE, 5, 4, 6, 1)
        return _outline(s)

    @staticmethod
    def powerup_saci(v=0):
        s = _new()
        pygame.draw.circle(s, (46, 84, 158), (8, 8), 7)
        for y, (x, w) in enumerate([(3, 10), (4, 8), (5, 6), (6, 4), (7, 2)]):
            _r(s, (235, 240, 250), x, 4 + y * 2, w, 1)
        _r(s, (214, 30, 36), 6, 2, 4, 2)
        return _outline(s)

    @staticmethod
    def powerup_erva(v=0):
        s = _new()
        pygame.draw.circle(s, (24, 100, 56), (8, 8), 7)
        pygame.draw.polygon(s, (126, 226, 112), [(8, 2), (13, 7), (8, 14), (3, 7)])
        pygame.draw.line(s, (24, 100, 56), (8, 4), (8, 13))
        pygame.draw.line(s, (24, 100, 56), (8, 8), (11, 6))
        pygame.draw.line(s, (24, 100, 56), (8, 10), (5, 8))
        return _outline(s)

    @staticmethod
    def heart(v=0):
        s = _new()
        pygame.draw.circle(s, (226, 40, 62), (5, 6), 3)
        pygame.draw.circle(s, (226, 40, 62), (10, 6), 3)
        pygame.draw.polygon(s, (226, 40, 62), [(2, 7), (13, 7), (8, 14)])
        s.set_at((4, 5), (255, 170, 176))
        s.set_at((5, 4), (255, 170, 176))
        return _outline(s)

   
    @staticmethod
    def player(v):
        face, frame = v
        s = _new()
        skin, hair = (214, 150, 98), (30, 22, 24)
       
        _r(s, (210, 50, 50), 4, 1, 2, 3)
        _r(s, (250, 210, 50), 6, 0, 2, 4)
        _r(s, (60, 140, 230), 8, 0, 2, 4)
        _r(s, (210, 50, 50), 10, 1, 2, 3)
        _r(s, (236, 226, 190), 4, 4, 8, 1)
        
        _r(s, skin, 4, 5, 8, 5)
        if face == "down":
            _r(s, hair, 4, 5, 8, 1)
            _r(s, hair, 5, 7, 1, 2)
            _r(s, hair, 10, 7, 1, 2)
            _r(s, (200, 40, 40), 5, 9, 2, 1)   
            _r(s, (200, 40, 40), 9, 9, 2, 1)
        elif face == "up":
            _r(s, hair, 4, 5, 8, 5)
        elif face == "left":
            _r(s, hair, 8, 5, 4, 5)
            _r(s, hair, 5, 7, 1, 2)
            _r(s, (200, 40, 40), 5, 9, 2, 1)
        else:
            _r(s, hair, 4, 5, 4, 5)
            _r(s, hair, 10, 7, 1, 2)
            _r(s, (200, 40, 40), 9, 9, 2, 1)
        
        _r(s, (48, 150, 70), 4, 10, 8, 4)
        _r(s, (30, 110, 52), 4, 13, 8, 1)
        _r(s, (130, 80, 40), 4, 12, 8, 1)
        _r(s, skin, 2, 10, 2, 3)
        _r(s, skin, 12, 10, 2, 3)
       
        leg = (190, 126, 80)
        _r(s, leg, 5, 14, 2, 2 if frame == 0 else 1)
        _r(s, leg, 9, 14, 2, 1 if frame == 0 else 2)
        return _outline(s)

   
    @staticmethod
    def curupira(v):
        face, frame = v
        f = frame
        s = _new()
        red, orange, yellow = (225, 45, 25), (255, 140, 25), (255, 225, 70)
        _r(s, red, 3, 5, 10, 3)
        pygame.draw.polygon(s, red, [(3, 5), (4, 1 + f), (6, 5)])
        pygame.draw.polygon(s, orange, [(5, 5), (7, 0 + f), (9, 5)])
        pygame.draw.polygon(s, red, [(8, 5), (10, 1 + (1 - f)), (13, 5)])
        pygame.draw.polygon(s, yellow, [(6, 5), (7, 2 + f), (8, 5)])
       
        _r(s, (222, 168, 110), 4, 7, 8, 4)
        if face == "up":
            _r(s, red, 4, 7, 8, 4)
        else:
            ex = {"down": [5, 9], "left": [5], "right": [9]}[face]
            for x in ex:
                _r(s, (255, 255, 255), x, 8, 2, 1)
                s.set_at((x + (1 if face != "left" else 0), 8), (30, 160, 60))
            _r(s, (150, 60, 40), 7, 10, 2, 1)
       
        _r(s, (112, 82, 42), 5, 11, 6, 3)
        _r(s, (60, 130, 60), 5, 11, 6, 1)
       
        _r(s, (80, 50, 30), 4, 14, 3, 2)
        _r(s, (80, 50, 30), 9, 14, 3, 2)
        toe = {"down": [(4, 13), (11, 13)], "up": [(5, 15), (10, 15)],
               "left": [(7, 14), (12, 14)], "right": [(3, 14), (8, 14)]}[face]
        for p in toe:
            s.set_at(p, (80, 50, 30))
        return _outline(s)


    @staticmethod
    def boitata(v):
        face, frame = v
        s = _new()
        ph = frame * 1.2                       
        path = []
        for i in range(15):                    
            t = i / 14
            x = 1.5 + t * 9.5
            y = 10 + 3.3 * math.sin(t * 7.0 + ph) * (0.5 + 0.5 * t)
            path.append((x, y))
        
        for x, y in path:
            pygame.draw.circle(s, (196, 36, 24), (round(x), round(y)), 2)
        for x, y in path[3:]:
            pygame.draw.circle(s, (255, 128, 26), (round(x), round(y)), 1)
        for i, (x, y) in enumerate(path):
            if i >= 5 and i % 3 == 0:
                s.set_at((round(x), round(y)), (255, 228, 100))
        tx, ty = path[0]
        s.set_at((round(tx), round(ty)), (255, 200, 60))          
        
        for i in (6, 10):
            x, y = round(path[i][0]), round(path[i][1]) - 3
            h = 2 + ((i // 4 + frame) % 2)
            pygame.draw.polygon(s, (255, 150, 30), [(x - 1, y + 1), (x, y - h + 1), (x + 1, y + 1)])
        
        hx, hy = round(path[-1][0]), round(path[-1][1])
        pygame.draw.circle(s, (214, 44, 24), (hx + 1, hy), 3)
        pygame.draw.rect(s, (255, 128, 26), (hx, hy - 2, 3, 2))
        pygame.draw.polygon(s, (255, 150, 30), [(hx - 1, hy - 2), (hx, hy - 5 - frame), (hx + 2, hy - 2)])
        pygame.draw.polygon(s, (255, 232, 110), [(hx, hy - 2), (hx + 1, hy - 4), (hx + 2, hy - 2)])
        pygame.draw.rect(s, (255, 255, 210), (hx + 1, hy - 1, 2, 2))
        s.set_at((hx + 2, hy), (20, 10, 10))
        if frame == 0:
            s.set_at((min(15, hx + 4), hy + 1), (255, 232, 110))
        s = _outline(s)
        return pygame.transform.flip(s, True, False) if face == "left" else s


    
    @staticmethod
    def mula(v):
        face, frame = v
        s = _new()
        brown, dark, hoof = (142, 92, 52), (96, 58, 30), (40, 28, 22)
        pygame.draw.polygon(s, (60, 38, 24), [(3, 6), (0, 8), (1, 13), (3, 10)])  
        _r(s, brown, 3, 6, 9, 5)
        _r(s, dark, 3, 10, 9, 1)
        _r(s, (190, 40, 40), 6, 5, 3, 2)                                          
        _r(s, brown, 10, 3, 3, 5)                                                
        f = frame
        pygame.draw.polygon(s, (230, 50, 20), [(9, 4), (11, 0 + f), (13, 4)])     
        pygame.draw.polygon(s, (255, 150, 30), [(10, 4), (12, 1), (14, 4)])
        pygame.draw.polygon(s, (255, 230, 90), [(11, 4), (12, 2 + f), (13, 4)])
        for i, x in enumerate((3, 5, 9, 11)):
            h = 4 if (i + frame) % 2 == 0 else 3
            _r(s, dark, x, 11, 2, h)
            _r(s, hoof, x, 11 + h, 2, 1)
        s = _outline(s)
        return pygame.transform.flip(s, True, False) if face == "left" else s


PROCEDURAL = {
    "grass": Sprites.grass, "tree": Sprites.tree, "rock": Sprites.rock,
    "bush": Sprites.bush, "log": Sprites.log, "seed": Sprites.seed,
    "powerup_fogo": Sprites.powerup_fogo, "powerup_semente": Sprites.powerup_semente,
    "powerup_saci": Sprites.powerup_saci, "powerup_erva": Sprites.powerup_erva,
    "heart": Sprites.heart, "player": Sprites.player, "curupira": Sprites.curupira,
    "boitata": Sprites.boitata, "mula": Sprites.mula,
}


class Assets:
    
    _cache = {}
    DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

    @classmethod
    def sprite(cls, name, variant=0, size=TILE):
        key = (name, variant, size)
        if key not in cls._cache:
            img = cls._load_png(name, variant, size)
            if img is None:
                img = pygame.transform.scale(PROCEDURAL[name](variant), (size, size))
            cls._cache[key] = img
        return cls._cache[key]

    @classmethod
    def _load_png(cls, name, variant, size):
        vtxt = "_".join(map(str, variant)) if isinstance(variant, tuple) else str(variant)
        for fname in (f"{name}_{vtxt}.png", f"{name}.png"):
            path = os.path.join(cls.DIR, fname)
            if os.path.isfile(path):
                try:
                    return pygame.transform.scale(pygame.image.load(path).convert_alpha(), (size, size))
                except pygame.error:
                    pass
        return None

    @classmethod
    def shadow(cls, w):
        key = ("shadow", w)
        if key not in cls._cache:
            s = pygame.Surface((w, w // 3), pygame.SRCALPHA)
            pygame.draw.ellipse(s, (0, 0, 0, 80), s.get_rect())
            cls._cache[key] = s
        return cls._cache[key]



class PowerUp:
   
    def __init__(self, gx, gy, kind):
        self.gx, self.gy, self.kind = gx, gy, kind
        self.age = 0.0

    def update(self, dt):
        self.age += dt

    def apply(self, p):
        if self.kind == "fogo":
            p.bomb_range = min(p.bomb_range + 1, 8)
            return "Alcance +1"
        if self.kind == "semente":
            p.max_bombs = min(p.max_bombs + 1, 6)
            return "Sementes +1"
        if self.kind == "saci":
            p.speed_level = min(p.speed_level + 1, 5)
            return "Velocidade +"
        if p.lives < p.MAX_LIVES:          
            p.lives += 1
            return "+1 Vida!"
        p.shield = 8.0
        return "Escudo por 8s!"

    def draw(self, surf):
        bob = math.sin(self.age * 5) * 3
        x, y = self.gx * TILE, self.gy * TILE + bob
        surf.blit(Assets.shadow(28), (x + 10, y + TILE - 14 - bob))
        surf.blit(Assets.sprite("powerup_" + self.kind), (x, y - 2))


class Bomb:
    

    def __init__(self, game, gx, gy, owner, rng_):
        self.game, self.gx, self.gy = game, gx, gy
        self.range = rng_
        self.timer = BOMB_FUSE
        self.owner = owner
        self.passable = {owner}              
        self.kind = random.randint(0, 1)
        self.phase = 0.0

    @property
    def rect(self):
        return pygame.Rect(self.gx * TILE, self.gy * TILE, TILE, TILE)

    def update(self, dt):
        self.timer -= dt
        self.phase += dt * (6 + (BOMB_FUSE - self.timer) * 4)   
        for who in list(self.passable):
            if not who.rect.colliderect(self.rect):
                self.passable.discard(who)

    def draw(self, surf):
        k = 0.82 + 0.18 * math.sin(self.phase)
        size = int(TILE * k)
        cx, cy = self.gx * TILE + TILE // 2, self.gy * TILE + TILE // 2
        glow = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
        pygame.draw.circle(glow, (255, 190, 60, 70 + int(50 * math.sin(self.phase))), (TILE // 2, TILE // 2), int(TILE * 0.5 * k))
        surf.blit(glow, (cx - TILE // 2, cy - TILE // 2))
        img = Assets.sprite("seed", self.kind, size)
        if self.timer < 0.7 and int(self.timer * 14) % 2 == 0:       
            img = img.copy()
            img.fill((110, 110, 110, 0), special_flags=pygame.BLEND_RGB_ADD)
        surf.blit(img, (cx - size // 2, cy - size // 2 + 2))


class Explosion:
   

    def __init__(self, cells):
        self.cells = cells
        self.cellset = set(cells)
        self.timer = EXPLOSION_TIME

    def update(self, dt):
        self.timer -= dt

    def draw(self, surf):
        t = max(self.timer, 0) / EXPLOSION_TIME
        age = 1 - t
        k = min(1.0, age * 5) * min(1.0, t * 3.5)
        for (x, y) in self.cells:
            cx, cy = x * TILE + TILE // 2, y * TILE + TILE // 2
            half = int((TILE // 2 - 4) * (0.6 + 0.4 * k))
            pygame.draw.rect(surf, (240, 100, 25), (cx - half, cy - half, half * 2, half * 2), border_radius=6)
            r_out = TILE * 0.52 * (0.55 + 0.45 * k)
            for r, col in ((r_out, (235, 70, 20)), (r_out * 0.78, (255, 150, 30)), (r_out * 0.5, (255, 235, 120))):
                pts = []
                for i in range(16):
                    ang = i * math.pi / 8 + age * 2.2
                    rr = r if i % 2 == 0 else r * 0.62
                    pts.append((cx + math.cos(ang) * rr, cy + math.sin(ang) * rr))
                pygame.draw.polygon(surf, col, pts)


class Player:
    
    HB = 34            
    MAX_LIVES = 5

    def __init__(self, game):
        self.game = game
        self.lives = 3
        self.max_bombs = 1
        self.bomb_range = 2
        self.speed_level = 0
        self.shield = 0.0
        self.invuln = 0.0
        self.facing = "down"
        self.anim = 0.0
        self.moving = False
        self.axis = "x"
        self.prev = (0, 0)
        self.step_t = 0.0
        self.reset_position(1, 1)

    @property
    def speed(self):                         
        return 140 + 22 * self.speed_level

    def reset_position(self, gx, gy):
        self.x = gx * TILE + (TILE - self.HB) / 2
        self.y = gy * TILE + (TILE - self.HB) / 2
        self.invuln = 1.5

    @property
    def rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.HB, self.HB)

    @property
    def center(self):
        return self.x + self.HB / 2, self.y + self.HB / 2

    @property
    def tile(self):
        cx, cy = self.center
        return int(cx // TILE), int(cy // TILE)

    
    def update(self, dt, keys):
        self.invuln = max(0.0, self.invuln - dt)
        self.shield = max(0.0, self.shield - dt)
        dx = int(bool(keys[pygame.K_RIGHT] or keys[pygame.K_d])) - int(bool(keys[pygame.K_LEFT] or keys[pygame.K_a]))
        dy = int(bool(keys[pygame.K_DOWN] or keys[pygame.K_s])) - int(bool(keys[pygame.K_UP] or keys[pygame.K_w]))
        if dx and dy:                         
            if self.prev[0] == 0:
                self.axis = "x"
            elif self.prev[1] == 0:
                self.axis = "y"
        elif dx:
            self.axis = "x"
        elif dy:
            self.axis = "y"
        self.prev = (dx, dy)
        self.moving = bool(dx or dy)
        if not self.moving:
            return
        amt = self.speed * dt
        if self.axis == "x" and dx:
            self.facing = "right" if dx > 0 else "left"
            self._move_axis("x", dx * amt)
        elif dy:
            self.facing = "down" if dy > 0 else "up"
            self._move_axis("y", dy * amt)
        self.anim += dt * 9
        self.step_t -= dt
        if self.step_t <= 0:
            self.step_t = 0.28
            self.game.audio.play("step", 0.5)

    def _collides(self):
        return self.game.rect_blocked(self.rect, self)

    def _shift(self, axis, amount):
        if axis == "x":
            self.x += amount
        else:
            self.y += amount
        if self._collides():
            if axis == "x":
                self.x -= amount
            else:
                self.y -= amount
            return False
        return True

    def _move_axis(self, axis, amount):
        if self._shift(axis, amount):
            return
        sign = 1 if amount > 0 else -1          
        for _ in range(int(abs(amount) / 0.25)):
            if not self._shift(axis, 0.25 * sign):
                break
        self._corner_assist(axis, amount)

    def _corner_assist(self, axis, amount):
       
        sign = 1 if amount > 0 else -1
        if axis == "x":
            ahead = int((self.x + self.HB + 1) // TILE) if sign > 0 else int((self.x - 1) // TILE)
            lo, hi = int(self.y // TILE), int((self.y + self.HB - 1) // TILE)
            cells = [(ahead, lo), (ahead, hi)]
            perp = "y"
        else:
            ahead = int((self.y + self.HB + 1) // TILE) if sign > 0 else int((self.y - 1) // TILE)
            lo, hi = int(self.x // TILE), int((self.x + self.HB - 1) // TILE)
            cells = [(lo, ahead), (hi, ahead)]
            perp = "x"
        if lo == hi:
            return
        free_lo = self.game.cell_walkable(*cells[0], who=self)
        free_hi = self.game.cell_walkable(*cells[1], who=self)
        if free_lo and not free_hi:
            self._shift(perp, -abs(amount))
        elif free_hi and not free_lo:
            self._shift(perp, abs(amount))

    
    def try_plant(self):
        gx, gy = self.tile
        active = len([b for b in self.game.bombs if b.owner is self])
        if active >= self.max_bombs or self.game.bomb_at(gx, gy) or self.game.grid[gy][gx] != EMPTY:
            return
        self.game.bombs.append(Bomb(self.game, gx, gy, self, self.bomb_range))
        self.game.audio.play("plant")

    def hurt(self):
        if self.invuln > 0 or self.shield > 0:
            return False
        self.lives -= 1
        self.invuln = 2.0
        self.game.shake = 0.3
        self.game.audio.play("player_death" if self.lives <= 0 else "hurt")
        return True

    def draw(self, surf):
        cx, cy = self.center
        surf.blit(Assets.shadow(30), (cx - 15, cy + 10))
        if self.invuln > 0 and int(self.invuln * 12) % 2 == 0:
            return                                   
        frame = int(self.anim) % 2 if self.moving else 0
        bob = -2 if (self.moving and frame) else 0
        surf.blit(Assets.sprite("player", (self.facing, frame)), (cx - TILE / 2, cy - TILE / 2 - 6 + bob))
        if self.shield > 0:
            r = 26 + int(2 * math.sin(self.shield * 8))
            aura = pygame.Surface((r * 2 + 4, r * 2 + 4), pygame.SRCALPHA)
            pygame.draw.circle(aura, (120, 220, 255, 60), (r + 2, r + 2), r)
            pygame.draw.circle(aura, (170, 240, 255, 200), (r + 2, r + 2), r, 2)
            surf.blit(aura, (cx - r - 2, cy - r - 4))



class Enemy:
    """
    Base: movimento tile a tile com interpolação suave.
    As subclasses implementam apenas `choose_direction()` (a "IA").
    """
    SPEED = 2.0       
    SCORE = 100
    NAME = "Inimigo"
    IDLE = None                 
    IDLE_EVERY = (3.0, 6.0)
    DEATH = "death_curupira"

    def __init__(self, game, gx, gy):
        self.game = game
        self.gx, self.gy = gx, gy              
        self.tx, self.ty = gx, gy              
        self.progress = 0.0
        self.dir = (0, 0)
        self.last_dir = random.choice(DIRS)
        self.face, self.face_h = "down", "right"
        self.anim = random.random() * 5
        self.dead = False
        self.dying = 0.0
        self.snd_timer = random.uniform(1.0, 4.0)

    
    @property
    def cx(self):
        return (self.gx + (self.tx - self.gx) * self.progress + 0.5) * TILE

    @property
    def cy(self):
        return (self.gy + (self.ty - self.gy) * self.progress + 0.5) * TILE

    @property
    def tile(self):
        return (self.tx, self.ty) if self.progress >= 0.5 else (self.gx, self.gy)

    def free_dirs(self):
        return [d for d in DIRS if self.game.enemy_can_enter(self.gx + d[0], self.gy + d[1])]

    def speed_now(self):
        return self.SPEED

    def choose_direction(self):          
        return (0, 0)

    def _idle_sound(self):
        if self.IDLE:
            self.game.audio.play_at(self.IDLE, self.cx, self.cy)
            self.snd_timer = random.uniform(*self.IDLE_EVERY)
        else:
            self.snd_timer = 5.0

    def hazards(self):                  
        return []

    def on_arrive(self):
        pass

    def hit(self):
        
        if not self.dead:
            self.dead = True
            self.dying = 0.5
            self.game.audio.play_at(self.DEATH, self.cx, self.cy, 0.4)
            self.game.score += self.SCORE
            self.game.popup(f"+{self.SCORE}", self.cx, self.cy - 20, GOLD)

    def _set_face(self, d):
        self.face = FACE_OF[d]
        if d[0]:
            self.face_h = FACE_OF[d]

    def _guard_target(self):
        
        if self.dir != (0, 0) and self.game.bomb_at(self.tx, self.ty) and not self.game.bomb_at(self.gx, self.gy):
            self.gx, self.gy, self.tx, self.ty = self.tx, self.ty, self.gx, self.gy
            self.progress = 1 - self.progress
            self.dir = (-self.dir[0], -self.dir[1])
            self.last_dir = self.dir
            self._set_face(self.dir)

    def update(self, dt):
        self.anim += dt
        if self.dead:
            self.dying -= dt
            return
        self._guard_target()
        self.snd_timer -= dt
        if self.snd_timer <= 0:
            self._idle_sound()
        move = self.speed_now() * dt
        guard = 0
        while move > 1e-6 and guard < 8:
            guard += 1
            if self.dir == (0, 0):
                d = self.choose_direction()
                if d == (0, 0):
                    break
                self.dir = self.last_dir = d
                self.tx, self.ty = self.gx + d[0], self.gy + d[1]
                self.progress = 0.0
                self._set_face(d)
            remaining = 1.0 - self.progress
            if move >= remaining:
                move -= remaining
                self.gx, self.gy = self.tx, self.ty
                self.progress = 0.0
                self.dir = (0, 0)
                self.on_arrive()
            else:
                self.progress += move
                move = 0

    def sprite(self):
        raise NotImplementedError

    def draw(self, surf):
        cx, cy = self.cx, self.cy
        img = self.sprite()
        if self.dead:
            if self.dying <= 0 or int(self.dying * 20) % 2 == 0:
                return
            k = max(0.2, self.dying / 0.5)
            img = pygame.transform.scale(img, (int(TILE * k), int(TILE * k)))
            surf.blit(img, (cx - img.get_width() / 2, cy - img.get_height() / 2))
            return
        bob = math.sin(self.anim * 10) * 1.5
        surf.blit(Assets.shadow(30), (cx - 15, cy + 10))
        surf.blit(img, (cx - TILE / 2, cy - TILE / 2 - 6 + bob))


class Curupira(Enemy):
    
    NAME, SPEED, SCORE = "Curupira", 2.9, 100
    IDLE, IDLE_EVERY, DEATH = "whistle", (4.0, 8.0), "death_curupira"

    def choose_direction(self):
        opts = self.free_dirs()
        if not opts:
            return (0, 0)
        back = (-self.last_dir[0], -self.last_dir[1])
        fwd = [d for d in opts if d != back]
        if not fwd:
            return back
        if back in opts and random.random() < 0.12:    
            self.game.audio.play_at("whistle", self.cx, self.cy)
            return back
        return random.choice(fwd)                         

    def sprite(self):
        return Assets.sprite("curupira", (self.face, int(self.anim * 8) % 2))


class Boitata(Enemy):
    
    NAME, SPEED, SCORE = "Boitatá", 2.1, 200
    IDLE, IDLE_EVERY, DEATH = "crackle", (1.2, 3.0), "death_boitata"

    def __init__(self, game, gx, gy):
        super().__init__(game, gx, gy)
        self.chasing = False
        self.embers = []                     
    def speed_now(self):
        return 2.8 if self.chasing else self.SPEED

    def hazards(self):
        return [(x, y) for x, y, t in self.embers if t > 0.15]

    def on_arrive(self):
        self.embers.append([self.gx, self.gy, 1.1])

    def update(self, dt):
        for e in self.embers:
            e[2] -= dt
        self.embers = [e for e in self.embers if e[2] > 0]
        super().update(dt)

    def choose_direction(self):
        opts = self.free_dirs()
        if not opts:
            return (0, 0)
        d = self.game.sight_dir(self.gx, self.gy)
        was_chasing = self.chasing
        self.chasing = d is not None
        if self.chasing and not was_chasing:
            self.game.audio.play_at("hiss", self.cx, self.cy)
        if d and d in opts:
            return d
        back = (-self.last_dir[0], -self.last_dir[1])
        fwd = [x for x in opts if x != back]
        if not fwd:
            return back
        if self.last_dir in fwd and random.random() > 0.2:   
            return self.last_dir
        return random.choice(fwd)

    def sprite(self):
        return Assets.sprite("boitata", (self.face_h, int(self.anim * 7) % 2))

    def draw_embers(self, surf):
        for x, y, t in self.embers:
            a = int(max(0, min(1, t / 1.1)) * 190)
            s = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
            pygame.draw.circle(s, (255, 110, 20, a), (TILE // 2, TILE // 2), int(TILE * 0.32))
            pygame.draw.circle(s, (255, 220, 80, a), (TILE // 2, TILE // 2), int(TILE * 0.16))
            surf.blit(s, (x * TILE, y * TILE))


class MulaSemCabeca(Enemy):
    
    NAME, SPEED, SCORE = "Mula Sem Cabeça", 1.3, 300
    DEATH = "death_mula"
    DASH_SPEED = 9.5

    def __init__(self, game, gx, gy):
        super().__init__(game, gx, gy)
        self.state = "patrol"          
        self.timer = 0.0
        self.dash_dir = (0, 0)

    def speed_now(self):
        return self.DASH_SPEED if self.state == "dash" else self.SPEED

    def update(self, dt):
        if not self.dead and self.state in ("windup", "recover"):
            self.anim += dt
            self.timer -= dt
            if self.timer <= 0:
                if self.state == "windup":
                    self.state, self.snd_timer = "dash", 0.0
                else:
                    self.state = "patrol"
            return
        super().update(dt)

    def _idle_sound(self):
        if self.state == "dash":
            self.game.audio.play_at("hoof", self.cx, self.cy)
            self.snd_timer = 0.09
        else:
            if self.dir != (0, 0):
                self.game.audio.play_at("clop", self.cx, self.cy)
            self.snd_timer = 0.55

    def choose_direction(self):
        opts = self.free_dirs()
        if self.state == "dash":
            if self.dash_dir in opts:
                return self.dash_dir
            self.state, self.timer = "recover", 0.9     
            self.game.audio.play_at("thud", self.cx, self.cy)
            return (0, 0)
        d = self.game.sight_dir(self.gx, self.gy)
        if d:                                            
            self.state, self.timer, self.dash_dir = "windup", 0.55, d
            self._set_face(d)
            self.game.audio.play_at("neigh", self.cx, self.cy)
            return (0, 0)
        if not opts:
            return (0, 0)
        back = (-self.last_dir[0], -self.last_dir[1])
        fwd = [x for x in opts if x != back] or [back]
        if self.last_dir in fwd and random.random() < 0.7:
            return self.last_dir
        return random.choice(fwd)

    def sprite(self):
        img = Assets.sprite("mula", (self.face_h, int(self.anim * (14 if self.state == "dash" else 6)) % 2))
        if self.state == "windup" and int(self.timer * 16) % 2 == 0:
            img = img.copy()
            img.fill((120, 0, 0, 0), special_flags=pygame.BLEND_RGB_ADD)
        return img

    def draw(self, surf):
        super().draw(surf)
        if self.state == "windup" and not self.dead:
            img = PixelFont(5).render("!", False, (255, 60, 40))
            surf.blit(img, (self.cx - img.get_width() / 2, self.cy - TILE + 4))


ENEMY_TYPES = {"curupira": Curupira, "boitata": Boitata, "mula": MulaSemCabeca}


INK = (22, 12, 20)                       
WOOD_HL, WOOD_LT, WOOD, WOOD_DK = (240, 192, 108), (186, 126, 62), (120, 74, 36), (62, 36, 22)
LEAF_TOP, LEAF_BOT = (34, 92, 64), (12, 42, 38)
GOLD_DK = (196, 124, 26)
CREAM = (252, 242, 216)


FONT_DATA = """
A .XXX. X...X X...X XXXXX X...X X...X X...X
B XXXX. X...X X...X XXXX. X...X X...X XXXX.
C .XXX. X...X X.... X.... X.... X...X .XXX.
D XXXX. X...X X...X X...X X...X X...X XXXX.
E XXXXX X.... X.... XXXX. X.... X.... XXXXX
F XXXXX X.... X.... XXXX. X.... X.... X....
G .XXX. X...X X.... X.XXX X...X X...X .XXXX
H X...X X...X X...X XXXXX X...X X...X X...X
I .XXX. ..X.. ..X.. ..X.. ..X.. ..X.. .XXX.
J ..XXX ...X. ...X. ...X. ...X. X..X. .XX..
K X...X X..X. X.X.. XX... X.X.. X..X. X...X
L X.... X.... X.... X.... X.... X.... XXXXX
M X...X XX.XX X.X.X X.X.X X...X X...X X...X
N X...X XX..X X.X.X X..XX X...X X...X X...X
O .XXX. X...X X...X X...X X...X X...X .XXX.
P XXXX. X...X X...X XXXX. X.... X.... X....
Q .XXX. X...X X...X X...X X.X.X X..X. .XX.X
R XXXX. X...X X...X XXXX. X.X.. X..X. X...X
S .XXXX X.... X.... .XXX. ....X ....X XXXX.
T XXXXX ..X.. ..X.. ..X.. ..X.. ..X.. ..X..
U X...X X...X X...X X...X X...X X...X .XXX.
V X...X X...X X...X X...X X...X .X.X. ..X..
W X...X X...X X...X X.X.X X.X.X XX.XX X...X
X X...X X...X .X.X. ..X.. .X.X. X...X X...X
Y X...X X...X .X.X. ..X.. ..X.. ..X.. ..X..
Z XXXXX ....X ...X. ..X.. .X... X.... XXXXX
0 .XXX. X...X X..XX X.X.X XX..X X...X .XXX.
1 ..X.. .XX.. ..X.. ..X.. ..X.. ..X.. .XXX.
2 .XXX. X...X ....X ...X. ..X.. .X... XXXXX
3 XXXX. ....X ....X .XXX. ....X ....X XXXX.
4 ...X. ..XX. .X.X. X..X. XXXXX ...X. ...X.
5 XXXXX X.... XXXX. ....X ....X X...X .XXX.
6 .XXX. X.... X.... XXXX. X...X X...X .XXX.
7 XXXXX ....X ...X. ..X.. .X... .X... .X...
8 .XXX. X...X X...X .XXX. X...X X...X .XXX.
9 .XXX. X...X X...X .XXXX ....X ....X .XXX.
. ..... ..... ..... ..... ..... .XX.. .XX..
, ..... ..... ..... ..... ..XX. ..XX. ..X..
: ..... .XX.. .XX.. ..... .XX.. .XX.. .....
; ..... .XX.. .XX.. ..... .XX.. ..X.. .X...
! ..X.. ..X.. ..X.. ..X.. ..X.. ..... ..X..
? .XXX. X...X ....X ...X. ..X.. ..... ..X..
- ..... ..... ..... XXXXX ..... ..... .....
+ ..... ..X.. ..X.. XXXXX ..X.. ..X.. .....
/ ....X ....X ...X. ..X.. .X... X.... X....
( ...X. ..X.. .X... .X... .X... ..X.. ...X.
) .X... ..X.. ...X. ...X. ...X. ..X.. .X...
' ..X.. ..X.. .X... ..... ..... ..... .....
% XX..X XX..X ...X. ..X.. .X... X..XX X..XX
_ ..... ..... ..... ..... ..... ..... XXXXX
> X.... .X... ..X.. ...X. ..X.. .X... X....
< ....X ...X. ..X.. .X... ..X.. ...X. ....X
* ..... X.X.X .XXX. XXXXX .XXX. X.X.X .....
= ..... ..... XXXXX ..... XXXXX ..... .....
"""
GLYPHS = {}
for _line in FONT_DATA.strip().splitlines():
    _ch, *_rows = _line.split()
    GLYPHS[_ch] = _rows
ACCENTS = {"\u0301": ("...X.", "..X.."),      
           "\u0300": (".X...", "..X.."),     
           "\u0302": ("..X..", ".X.X."),      
           "\u0303": (".X..X", "X.XX.")}      
CEDILLA = ("..X..", ".XX..")
_GLYPH_CACHE = {}


def glyph_pixels(ch):
   
    pix = _GLYPH_CACHE.get(ch)
    if pix is None:
        decomposed = unicodedata.normalize("NFD", ch.upper())
        base, marks = decomposed[0], decomposed[1:]
        pix = []
        if base != " ":
            for ry, row in enumerate(GLYPHS.get(base, GLYPHS["?"])):
                pix += [(rx, ry + 3) for rx, c in enumerate(row) if c == "X"]
        for m in marks:
            if m == "\u0327":
                for ry, row in enumerate(CEDILLA):
                    pix += [(rx, 10 + ry) for rx, c in enumerate(row) if c == "X"]
            elif m in ACCENTS:
                for ry, row in enumerate(ACCENTS[m]):
                    pix += [(rx, ry) for rx, c in enumerate(row) if c == "X"]
        _GLYPH_CACHE[ch] = pix
    return pix


class PixelFont:
  
    def __init__(self, scale):
        self.scale = scale
        self.height = 9 * scale
        self.cache = {}

    def size(self, text):
        return (max(0, 6 * len(text) - 1) * self.scale, self.height)

    def render(self, text, antialias=False, color=(255, 255, 255)):
        key = (text, tuple(color[:3]))
        img = self.cache.get(key)
        if img is None:
            n = max(1, 6 * len(text) - 1)
            small = pygame.Surface((n, 12), pygame.SRCALPHA)
            col = tuple(color[:3]) + (255,)
            for i, ch in enumerate(text):
                for gx, gy in glyph_pixels(ch):
                    small.set_at((i * 6 + gx, gy), col)
            img = pygame.transform.scale(small, (n * self.scale, 12 * self.scale))
            if len(self.cache) > 800:
                self.cache.clear()
            self.cache[key] = img
        return img


def wrap_text(text, font, max_w):
    lines, cur = [], ""
    for w in text.split(" "):
        test = (cur + " " + w).strip()
        if font.size(test)[0] <= max_w:
            cur = test
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


class Scene:
 
    W, H = 427, 240

    def __init__(self, dark=False):
        rng = random.Random(9 if dark else 5)
        if dark:
            sky = [(8, 6, 20), (18, 10, 34), (32, 14, 46), (52, 18, 56), (80, 24, 60), (116, 38, 62)]
            tones = [(56, 28, 64), (38, 18, 50), (22, 10, 32)]
            moon, fog_col = (208, 58, 54), (190, 120, 170, 34)
        else:
            sky = [(10, 16, 46), (16, 30, 70), (26, 50, 98), (40, 82, 124), (74, 124, 146), (128, 170, 160)]
            tones = [(40, 100, 102), (24, 72, 74), (12, 46, 48)]
            moon, fog_col = (248, 242, 204), (170, 205, 215, 34)
        self.sky = self._make_sky(sky, moon, rng)
        self.stars = [(rng.randrange(self.W), rng.randrange(0, 100), rng.uniform(0, 6.3)) for _ in range(55)]
        self.layers = []
        for i, (base, hmin, hmax, gap, speed) in enumerate(((150, 44, 70, 20, 2), (176, 54, 84, 26, 5),
                                                             (212, 66, 100, 34, 10))):
            self.layers.append((self._make_layer(tones[i], base, hmin, hmax, gap, i == 2, rng), speed))
        self.fog = [(self._make_fog(fog_col, rng), y, sp) for y, sp in ((118, 6), (168, 11))]
        self.flies = [[rng.uniform(0, self.W), rng.uniform(110, 218), rng.uniform(0, 6.28), rng.uniform(0.3, 1.0)]
                      for _ in range(26)]
        self.small = pygame.Surface((self.W, self.H))
        self.veils = {}

    def _make_sky(self, bands, moon, rng):
        W, H = self.W, self.H
        s = pygame.Surface((W, H))
        n = len(bands) - 1
        last = int(H * 0.78)
        for y in range(H):
            t = min(1.0, y / last) * n
            i = min(int(t), n - 1)
            frac = t - i
            c0, c1 = bands[i], bands[i + 1]
            if 0.35 < frac < 0.65:                      
                for x in range(W):
                    s.set_at((x, y), c1 if (x + y) & 1 else c0)
            else:
                pygame.draw.line(s, c1 if frac >= 0.65 else c0, (0, y), (W - 1, y))
        mx, my, r = 330, 46, 15
        for yy in range(my - 34, my + 35):               
            for xx in range(mx - 34, mx + 35):
                if 0 <= xx < W and 0 <= yy < H and (xx + yy) % 2 == 0 and r < math.hypot(xx - mx, yy - my) < 30:
                    b = s.get_at((xx, yy))[:3]
                    s.set_at((xx, yy), tuple(int(b[k] + (moon[k] - b[k]) * 0.22) for k in range(3)))
        pygame.draw.circle(s, moon, (mx, my), r)
        pygame.draw.circle(s, tuple(min(255, v + 12) for v in moon), (mx - 5, my - 5), 6)
        crater = tuple(int(v * 0.82) for v in moon)
        for cx, cy, cr in ((4, 5, 3), (-6, 3, 2), (3, -7, 2)):
            pygame.draw.circle(s, crater, (mx + cx, my + cy), cr)
        return s

    @staticmethod
    def _pine(surf, x, base, h, col, light):
        for i in range(4):
            top = base - h + int(i * h * 0.2)
            bot = top + int(h * 0.36)
            half = int(h * (0.13 + 0.085 * i))
            pygame.draw.polygon(surf, col, [(x, top), (x - half, bot), (x + half, bot)])
            pygame.draw.polygon(surf, light, [(x, top), (x - half, bot), (x - max(1, half // 2), bot)])
        pygame.draw.rect(surf, tuple(max(0, c - 10) for c in col), (x - 1, base - int(h * 0.08), 3, int(h * 0.08) + 2))

    def _make_layer(self, col, base, hmin, hmax, gap, grass, rng):
        W, H = self.W, self.H
        surf = pygame.Surface((W, H), pygame.SRCALPHA)
        light = tuple(min(255, c + 16) for c in col)
        x = 0
        while x < W:
            h = rng.randint(hmin, hmax)
            for dx in (-W, 0, W):
                self._pine(surf, x + dx, base, h, col, light)
            x += rng.randint(gap, gap + 14)
        pygame.draw.rect(surf, col, (0, base, W, H - base))
        if grass:                                        
            for gx in range(0, W, 4):
                gy = base + rng.randint(1, 3)
                surf.set_at((gx, gy), light)
                surf.set_at((gx, gy - 1), light)
            for _ in range(14):
                surf.set_at((rng.randrange(W), base + rng.randint(4, H - base - 2)), (250, 220, 110))
        return surf

    def _make_fog(self, color, rng):
        surf = pygame.Surface((self.W, 44), pygame.SRCALPHA)
        for _ in range(5):
            x, w = rng.randrange(self.W), rng.randint(90, 170)
            for dx in (-self.W, 0, self.W):
                pygame.draw.ellipse(surf, color, (x + dx, rng.randint(2, 18), w, rng.randint(14, 26)))
        return surf

    def draw(self, target, t, dim=0):
        W, H, s = self.W, self.H, self.small
        s.blit(self.sky, (0, 0))
        for x, y, ph in self.stars:
            v = 110 + int(145 * (0.5 + 0.5 * math.sin(t * 2.2 + ph)))
            s.set_at((x, y), (v, v, min(255, v + 25)))
        for img, speed in self.layers:
            off = int(t * speed) % W
            s.blit(img, (-off, 0))
            s.blit(img, (W - off, 0))
        for img, y, sp in self.fog:
            off = int(t * sp) % W
            s.blit(img, (-off, y))
            s.blit(img, (W - off, y))
        for f in self.flies:
            x = int(f[0] + math.sin(t * 0.7 * f[3] + f[2]) * 14)
            y = int(f[1] + math.cos(t * 0.9 * f[3] + f[2]) * 8)
            a = 0.5 + 0.5 * math.sin(t * 2 * f[3] + f[2])
            if a > 0.3:
                s.set_at((x % W, y), (255, 240, 130))
                if a > 0.7:
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        s.set_at(((x + dx) % W, y + dy), (150, 140, 70))
        target.blit(pygame.transform.scale(s, (W * 3, H * 3)), (0, 0))
        if dim:
            if dim not in self.veils:
                veil = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
                veil.fill((0, 0, 0, dim))
                self.veils[dim] = veil
            target.blit(self.veils[dim], (0, 0))



def _osc(wave, ph):
    x = ph % 1.0
    if wave == "sine":
        return math.sin(6.283185307 * x)
    if wave == "square":
        return 1.0 if x < 0.5 else -1.0
    if wave == "saw":
        return 2.0 * x - 1.0
    return 4.0 * abs(x - 0.5) - 1.0            


class Audio:
    
    SOUND_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "sounds")

    def __init__(self):
        self.ok = False
        self.muted = False
        self.game = None
        self.sounds = {}
        self.amb_vol = 0.0
        self.mus_vol = 0.0
        self.error = ""
        try:
            if not pygame.mixer.get_init():
                try:
                    pygame.mixer.init(22050, -16, 2, 512)
                except pygame.error:
                    pygame.mixer.init()                 
            self.rate, fmt, self.ch = pygame.mixer.get_init()
            if fmt != -16:                               
                pygame.mixer.quit()
                pygame.mixer.init(22050, -16, 2, 512, allowedchanges=0)
                self.rate, fmt, self.ch = pygame.mixer.get_init()
            if fmt != -16:
                raise RuntimeError("formato de áudio %s não suportado" % fmt)
            print("Áudio iniciado:", pygame.mixer.get_init())
            pygame.mixer.set_num_channels(24)
            pygame.mixer.set_reserved(2)            
            self.amb = pygame.mixer.Channel(0)
            self.mus = pygame.mixer.Channel(1)
            self._build()
            self.ok = True
        except Exception as exc:                     
            self.error = "%s: %s" % (type(exc).__name__, exc)
            print("Aviso: áudio desativado (%s)" % self.error)

   
    def sweep(self, f0, f1, dur, wave="square", vol=0.4, decay=1.5, vib=None, attack=0.004):
       
        n = int(dur * self.rate)
        out = [0.0] * n
        ph = 0.0
        att = max(1.0, attack * self.rate)
        for i in range(n):
            p = i / n
            f = f0 + (f1 - f0) * p
            if vib:
                f *= 1.0 + vib[1] * math.sin(6.283185307 * vib[0] * i / self.rate)
            ph += f / self.rate
            out[i] = _osc(wave, ph) * vol * min(1.0, i / att) * (1.0 - p) ** decay
        return out

    def noise(self, dur, vol=0.5, decay=2.0, lp=0.3, hp=False):
        
        n = int(dur * self.rate)
        out = [0.0] * n
        y = 0.0
        gain = 1.0 if hp else 1.0 / math.sqrt(lp / (2.0 - lp))
        att = 0.003 * self.rate
        rnd = random.random
        for i in range(n):
            x = rnd() * 2.0 - 1.0
            y += lp * (x - y)
            p = i / n
            out[i] = ((x - y) if hp else y * gain * 0.6) * vol * min(1.0, i / att) * (1.0 - p) ** decay
        return out

    @staticmethod
    def mix(*tracks):
        out = [0.0] * max(len(t) for t in tracks)
        for t in tracks:
            for i, v in enumerate(t):
                out[i] += v
        return out

    @staticmethod
    def seq(*tracks):
        out = []
        for t in tracks:
            out += t
        return out

    def delay(self, track, secs):
        return [0.0] * int(secs * self.rate) + track

    def fit(self, track, secs):
        n = int(secs * self.rate)
        return (track + [0.0] * n)[:n]

    def _snd(self, samples, gain=0.9):
        buf = array("h")
        for s in samples:
            v = int(max(-1.0, min(1.0, s * gain)) * 32767)
            for _ in range(self.ch):
                buf.append(v)
        return pygame.mixer.Sound(buffer=buf.tobytes())

    def _load_file(self, name):
        for ext in (".wav", ".ogg", ".mp3"):
            path = os.path.join(self.SOUND_DIR, name + ext)
            if os.path.isfile(path):
                try:
                    return pygame.mixer.Sound(path)
                except pygame.error:
                    pass
        return None

    
    def _build(self):
        S, N, mix, seq, dl = self.sweep, self.noise, self.mix, self.seq, self.delay

        def notes(freqs, dur, wave="square", vol=0.25, decay=0.6):
            return seq(*[S(f, f, dur, wave, vol, decay) for f in freqs])

        def melody(items, wave="square", vol=0.25, mult=1.0):
            return seq(*[S(f * mult, f * mult, d, wave, vol, 0.8) for f, d in items])

        def pops():
            return mix(*[dl(N(0.03, 0.8, 2.0, 0.3, True), random.uniform(0.0, 0.35)) for _ in range(6)])

        vic = [(523, .15), (523, .15), (523, .15), (659, .35), (587, .15), (659, .15), (784, .5), (1047, .9)]
        G = {
            
            "plant": (lambda: mix(S(520, 180, 0.14, "sine", 0.7, 2.0), dl(N(0.3, 0.25, 1.0, 0.3, True), 0.04)), 0.9),
            "step": (lambda: N(0.05, 0.3, 2.5, 0.25), 2.5),
            "hurt": (lambda: mix(S(420, 110, 0.32, "saw", 0.45, 1.3), N(0.2, 0.4, 2.0, 0.4)), 0.9),
            "player_death": (lambda: mix(S(600, 70, 1.1, "saw", 0.5, 0.8, vib=(9, 0.05)), N(0.5, 0.35, 2.0, 0.3)), 0.9),
            
            "explosion": (lambda: mix(N(0.8, 1.0, 2.2, 0.12), S(110, 35, 0.7, "sine", 0.9, 1.8), N(0.25, 0.5, 3.0, 0.6)), 0.9),
            "crunch": (lambda: mix(N(0.22, 0.8, 2.5, 0.45), dl(N(0.15, 0.5, 3.0, 0.7), 0.08)), 0.8),
            "powerup": (lambda: notes((523, 659, 784, 1047), 0.07), 2.0),
            "heal": (lambda: seq(S(784, 784, .1, "sine", .4, .8), S(988, 988, .1, "sine", .4, .8), S(1319, 1319, .3, "sine", .4, 1.5)), 0.9),
            "tick": (lambda: S(1100, 1100, 0.05, "square", 0.22, 1.0), 2.2),
            
            "death_curupira": (lambda: seq(S(900, 1800, .12, "sine", .5, .2), S(1800, 250, .3, "square", .3, 1.2)), 0.9),
            "death_boitata": (lambda: mix(N(0.6, 0.6, 1.5, 0.25, True), S(260, 60, 0.55, "saw", 0.4, 1.2)), 0.9),
            "death_mula": (lambda: seq(S(500, 950, .15, "saw", .35, .2, vib=(14, .05)), S(950, 260, .4, "saw", .35, 1.0, vib=(14, .05))), 0.9),
            "whistle": (lambda: seq(S(1300, 1900, .1, "sine", .35, .3), S(1900, 1400, .14, "sine", .35, .8)), 0.8),
            "hiss": (lambda: N(0.5, 0.5, 1.2, 0.25, True), 0.8),
            "crackle": (pops, 0.7),
            "neigh": (lambda: seq(S(500, 1000, .15, "saw", .35, .2, vib=(14, .04)), S(1000, 350, .45, "saw", .35, 1.0, vib=(14, .04))), 0.9),
            "hoof": (lambda: mix(N(0.07, 0.8, 3.0, 0.1), S(140, 70, 0.09, "sine", 0.8, 2.0)), 0.9),
            "clop": (lambda: mix(N(0.05, 0.4, 3.0, 0.12), S(160, 90, 0.06, "sine", 0.4, 2.0)), 0.8),
            "thud": (lambda: mix(S(150, 40, 0.2, "sine", 0.9, 2.0), N(0.15, 0.5, 3.0, 0.1)), 0.9),
            
            "type0": (lambda: mix(S(1000, 900, .03, "square", .12, 1.5), N(0.02, 0.2, 2.0, 0.3, True)), 2.2),
            "type1": (lambda: mix(S(1100, 950, .03, "square", .12, 1.5), N(0.02, 0.2, 2.0, 0.3, True)), 2.2),
            "type2": (lambda: mix(S(1200, 1000, .03, "square", .12, 1.5), N(0.02, 0.2, 2.0, 0.3, True)), 2.2),
            "menu_move": (lambda: S(660, 740, 0.05, "square", 0.18, 1.0), 2.0),
            "menu_select": (lambda: seq(S(700, 700, .06, "square", .2, .5), S(1050, 1050, .12, "square", .2, 1.0)), 2.0),
            "pause": (lambda: seq(S(600, 400, .08, "square", .2, .5), S(400, 300, .1, "square", .2, 1.0)), 2.0),
           
            "start": (lambda: notes((392, 523, 659), 0.14, "tri", 0.5, 0.5), 0.9),
            "clear": (lambda: seq(notes((523, 659, 784), 0.14, "square", 0.25, 0.4),
                                  mix(S(1047, 1047, .6, "square", .25, 1.2), S(784, 784, .6, "tri", .3, 1.2))), 0.9),
            "gameover": (lambda: seq(notes((392, 349, 330), 0.3, "tri", 0.55, 0.6),
                                     mix(S(262, 262, 1.0, "tri", .55, 1.5), S(131, 131, 1.0, "sine", .5, 1.5))), 0.9),
            "victory": (lambda: mix(melody(vic), melody(vic, "tri", 0.3, 0.5)), 0.9),
           
            "ambient": (self._ambient, 0.8),
            "music_menu": (self._music_menu, 0.6),
            "music_game": (self._music_game, 0.6),
            "story_drone": (self._story_drone, 0.8),
        }
        for name, (make, gain) in G.items():
            self.sounds[name] = self._load_file(name) or self._snd(make(), gain)

    def _ambient(self):
        
        R = self.rate
        n = int(8 * R)
        wind = self.noise(8.0, 1.0, 0.0, 0.02)
        fade = int(0.04 * R)
        for i in range(n):
            w = min(1.0, i / fade, (n - i) / fade)
            wind[i] *= 0.2 * (0.65 + 0.35 * math.sin(6.283185307 * i / n)) * w
        parts = [wind]
        pulse = self.sweep(4300, 4300, 0.012, "sine", 0.5, 0.5, attack=0.001) + [0.0] * int(0.014 * R)
        chirp = [x * 0.18 for x in pulse * 3]
        for t in (0.6, 2.3, 3.9, 5.6, 7.0):
            parts.append(self.delay(chirp, t))
        bird = self.sweep(2600, 3800, 0.09, "sine", 0.4, 0.8) + [0.0] * int(0.07 * R)
        bird = [x * 0.25 for x in bird * 2 + self.sweep(3800, 2400, 0.12, "sine", 0.4, 0.8)]
        for t in (1.4, 4.8):
            parts.append(self.delay(bird, t))
        return self.fit(self.mix(*parts), 8.0)

    def _music_menu(self):
        S = self.sweep
        notes = (440, 523, 659, 784, 659, 523, 440, 392, 440, 523, 587, 659, 587, 523, 440, 330)
        parts = [[0.0] * int(8 * self.rate)]
        for i, f in enumerate(notes):
            parts.append(self.delay(S(f, f, 0.6, "tri", 0.3, 2.5), i * 0.5))
            parts.append(self.delay(S(f * 2, f * 2, 0.4, "sine", 0.08, 3.0), i * 0.5))
        parts.append(S(110, 110, 3.8, "tri", 0.3, 0.6))
        parts.append(self.delay(S(98, 98, 3.8, "tri", 0.3, 0.6), 4.0))
        return self.fit(self.mix(*parts), 8.0)

    def _music_game(self):
        S, dl = self.sweep, self.delay
        step = 0.25
        parts = [[0.0] * int(8 * self.rate)]
        for s in (0, 6, 8, 14, 16, 22, 24, 30):                       
            parts.append(dl(S(120, 45, 0.2, "sine", 0.8, 2.0), s * step))
        for s in (3, 11, 19, 27, 31):                                 
            parts.append(dl(S(230, 120, 0.12, "sine", 0.45, 2.0), s * step))
        for i, f in enumerate((110, 131, 147, 98)):                   
            parts.append(dl(S(f, f, 1.9, "tri", 0.35, 0.8), i * 2.0))
        for s, f, d in ((4, 440, .5), (7, 523, .3), (10, 587, .5), (16, 659, .5),
                        (19, 587, .3), (22, 523, .4), (26, 440, .6)):  
            parts.append(dl(S(f, f, d, "sine", 0.2, 0.6, vib=(5, 0.012)), s * step))
        return self.fit(self.mix(*parts), 8.0)

    def _story_drone(self):
        R = self.rate
        n = int(8 * R)
        w = 6.283185307
        out = [0.0] * n
        for i in range(n):
            t = i / R
            tr = 0.7 + 0.3 * math.sin(w * t / 8)
            out[i] = (0.22 * math.sin(w * 55 * t) + 0.2 * math.sin(w * 55.5 * t) + 0.12 * math.sin(w * 77.5 * t)) * tr
        beat = self.mix(self.sweep(60, 35, 0.2, "sine", 0.7, 2.0), self.delay(self.sweep(55, 32, 0.25, "sine", 0.5, 2.0), 0.28))
        return self.fit(self.mix(out, *[self.delay(beat, k * 2.0) for k in range(4)]), 8.0)

    
    def play(self, name, vol=1.0):
        if not self.ok or self.muted or name not in self.sounds:
            return
        ch = self.sounds[name].play()
        if ch:
            ch.set_volume(max(0.0, min(1.0, vol)))

    def play_at(self, name, x, y, floor=0.0):
        
        if not self.ok or self.muted or self.game is None:
            return
        px, py = self.game.player.center
        d = math.hypot(x - px, y - py) / TILE
        vol = max(floor, (max(0.0, 1.0 - d / 10.0)) ** 1.5)
        if vol >= 0.03:
            self.play(name, vol)

    def _loop(self, ch, name, vol):
        if ch is self.amb:
            self.amb_vol = vol
        else:
            self.mus_vol = vol
        ch.play(self.sounds[name], loops=-1)
        ch.set_volume(0.0 if self.muted else vol)

    def music_for(self, key):
        if not self.ok:
            return
        pygame.mixer.unpause()
        self.amb.stop()
        self.mus.stop()
        if key == "menu":
            self._loop(self.amb, "ambient", 0.5)
            self._loop(self.mus, "music_menu", 0.45)
        elif key == "story":
            self._loop(self.mus, "story_drone", 0.7)
        elif key == "play":
            self._loop(self.amb, "ambient", 0.5)
            self._loop(self.mus, "music_game", 0.35)
        elif key == "over":
            self.play("gameover")
        elif key == "win":
            self.play("victory")

    def stop_music(self):
        if self.ok:
            self.amb.fadeout(600)
            self.mus.fadeout(600)

    def pause(self, paused):
        if self.ok:
            pygame.mixer.pause() if paused else pygame.mixer.unpause()

    def toggle_mute(self):
        self.muted = not self.muted
        if self.ok:
            self.amb.set_volume(0.0 if self.muted else self.amb_vol)
            self.mus.set_volume(0.0 if self.muted else self.mus_vol)




class Game:
    def __init__(self):
        try:   
            pygame.mixer.pre_init(22050, -16, 2, 512)
        except Exception:
            pass
        pygame.init()
        pygame.display.set_caption("Guardião da Mata - Lendas do Folclore Brasileiro")
        try:   
            self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H), pygame.SCALED | pygame.RESIZABLE)
        except pygame.error:
            self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
        self.clock = pygame.time.Clock()
        
        self.f_title, self.f_big, self.f_med = PixelFont(10), PixelFont(6), PixelFont(4)
        self.f_small, self.f_tiny, self.f_story = PixelFont(3), PixelFont(2), PixelFont(3)
        self.screen.fill(INK)
        self.text(self.screen, "CARREGANDO...", self.f_med, GOLD, (SCREEN_W // 2, SCREEN_H // 2 - 20), "center")
        pygame.display.flip()
        pygame.event.pump()
        self.audio = Audio()
        self.audio.game = self
        self.scene = Scene(False)            
        self.scene_dark = Scene(True)        
        self.world = pygame.Surface((MAP_W, MAP_H))
        self.fade_surf = pygame.Surface((SCREEN_W, SCREEN_H))
        self.fade_surf.fill(INK)
        self.logos = {}
        self.fade = 1.0
        self.confetti = []

        self.state = "menu"
        self._prev_state = None
        self._music_key = None
        self._last_chars = 0
        self._last_sec = -1
        self.mute_msg = 0.0
        self.menu_index = 0
        self.t = 0.0
        self.story_chars = 0.0
        self.paused = False
        self.shake = 0.0
        self.popups = []
        self.score = 0
        self.level_idx = 0
        self.player = Player(self)
        self.grid = []
        self.bombs, self.explosions, self.powerups, self.enemies = [], [], [], []
        self.hidden = {}
        self.phase, self.phase_timer, self.level_time = "intro", 0, 0
    
    def text(self, surf, txt, font, color, pos, align="left", shadow=INK):
        img = font.render(txt, True, color)
        r = img.get_rect()
        setattr(r, {"left": "topleft", "center": "midtop", "right": "topright"}[align], pos)
        if shadow:
            off = getattr(font, "scale", 2)          
            surf.blit(font.render(txt, True, shadow), r.move(off, off))
        surf.blit(img, r)
        return r

    def window(self, rect, title=None, fill=True):
        """Janela estilo RPG de SNES: moldura de madeira entalhada + fundo em degradê de folhas."""
        s = self.screen
        x, y, w, h = rect
        pygame.draw.rect(s, INK, (x, y, w, h))
        pygame.draw.rect(s, WOOD_LT, (x + 3, y + 3, w - 6, h - 6))
        pygame.draw.rect(s, WOOD_HL, (x + 3, y + 3, w - 6, 3))
        pygame.draw.rect(s, WOOD_HL, (x + 3, y + 3, 3, h - 6))
        pygame.draw.rect(s, WOOD_DK, (x + 3, y + h - 6, w - 6, 3))
        pygame.draw.rect(s, WOOD_DK, (x + w - 6, y + 3, 3, h - 6))
        pygame.draw.rect(s, INK, (x + 9, y + 9, w - 18, h - 18))
        if fill:
            span = max(1, h - 24)
            for yy in range(y + 12, y + h - 12, 3):
                k = (yy - y - 12) / span
                col = tuple(int(LEAF_TOP[i] + (LEAF_BOT[i] - LEAF_TOP[i]) * k) for i in range(3))
                pygame.draw.rect(s, col, (x + 12, yy, w - 24, min(3, y + h - 12 - yy)))
        for cx, cy in ((x + 6, y + 6), (x + w - 9, y + 6), (x + 6, y + h - 9), (x + w - 9, y + h - 9)):
            pygame.draw.rect(s, GOLD, (cx, cy, 3, 3))          
        if title:
            tw = self.f_small.size(title)[0]
            tx, ty = x + w // 2 - (tw + 36) // 2, y - 18
            pygame.draw.rect(s, INK, (tx, ty, tw + 36, 36))
            pygame.draw.rect(s, WOOD_LT, (tx + 3, ty + 3, tw + 30, 30))
            pygame.draw.rect(s, WOOD_HL, (tx + 3, ty + 3, tw + 30, 3))
            pygame.draw.rect(s, WOOD_DK, (tx + 3, ty + 30, tw + 30, 3))
            self.text(s, title, self.f_small, CREAM, (x + w // 2, ty + 3), "center")

    def logo(self, txt, scale, top, bottom):
       
        key = (txt, scale, top, bottom)
        out = self.logos.get(key)
        if out is None:
            base = PixelFont(scale).render(txt, False, (255, 255, 255))
            w, h = base.get_size()
            grad = pygame.Surface((w, h), pygame.SRCALPHA)
            for y in range(0, h, 3):
                k = y / max(1, h - 1)
                col = tuple(int(top[i] + (bottom[i] - top[i]) * k) for i in range(3))
                pygame.draw.rect(grad, col + (255,), (0, y, w, 3))
            grad.blit(base, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
            o = 3
            out = pygame.Surface((w + 2 * o, h + 2 * o + 6), pygame.SRCALPHA)
            sil = pygame.mask.from_surface(base).to_surface(setcolor=INK + (255,), unsetcolor=(0, 0, 0, 0))
            for dx in (-o, 0, o):
                for dy in (-o, 0, o, o + 6):
                    out.blit(sil, (o + dx, o + dy))
            out.blit(grad, (o, o))
            self.logos[key] = out
        return out

    def popup(self, txt, x, y, color=WHITE):
        self.popups.append([txt, x, y, 1.2, color])

   
    def bomb_at(self, x, y):
        return any(b.gx == x and b.gy == y for b in self.bombs)

    def enemy_can_enter(self, x, y):
        return 0 <= x < COLS and 0 <= y < ROWS and self.grid[y][x] == EMPTY and not self.bomb_at(x, y)

    def cell_walkable(self, x, y, who=None):
        if not (0 <= x < COLS and 0 <= y < ROWS) or self.grid[y][x] != EMPTY:
            return False
        return all(not (b.gx == x and b.gy == y) or who in b.passable for b in self.bombs)

    def rect_blocked(self, rect, who=None):
        x0, x1 = rect.left // TILE, (rect.right - 1) // TILE
        y0, y1 = rect.top // TILE, (rect.bottom - 1) // TILE
        for ty in range(y0, y1 + 1):
            for tx in range(x0, x1 + 1):
                if not (0 <= tx < COLS and 0 <= ty < ROWS) or self.grid[ty][tx] != EMPTY:
                    return True
        return any(b.rect.colliderect(rect) and who not in b.passable for b in self.bombs)

    def sight_dir(self, gx, gy):
       
        px, py = self.player.tile
        if (px, py) == (gx, gy):
            return None
        if px == gx:
            step = (0, 1 if py > gy else -1)
        elif py == gy:
            step = (1 if px > gx else -1, 0)
        else:
            return None
        x, y = gx + step[0], gy + step[1]
        while (x, y) != (px, py):
            if self.grid[y][x] != EMPTY or self.bomb_at(x, y):
                return None
            x, y = x + step[0], y + step[1]
        return step

    
    def new_game(self):
        self.score = 0
        self.player = Player(self)
        self.start_level(0)
        self.state = "play"

    def start_level(self, idx):
        self.level_idx = idx
        cfg = LEVELS[idx]
        rng = random
        self.grid = [[EMPTY] * COLS for _ in range(ROWS)]
        for y in range(ROWS):
            for x in range(COLS):
                if x in (0, COLS - 1) or y in (0, ROWS - 1) or (x % 2 == 0 and y % 2 == 0):
                    self.grid[y][x] = WALL                      
                elif (x - 1) + (y - 1) > 2 and rng.random() < cfg["brush"]:
                    self.grid[y][x] = BRUSH                      
       
        kinds = ["fogo"] * 30 + ["semente"] * 30 + ["saci"] * 25 + ["erva"] * 15
        self.hidden = {(x, y): rng.choice(kinds) for y in range(ROWS) for x in range(COLS)
                       if self.grid[y][x] == BRUSH and rng.random() < 0.30}
        
        self.enemies = []
        free = [(x, y) for y in range(1, ROWS - 1) for x in range(1, COLS - 1)
                if self.grid[y][x] != WALL and (x - 1) + (y - 1) >= 8]
        rng.shuffle(free)
        for kind, n in cfg["enemies"].items():
            for _ in range(n):
                x, y = free.pop()
                self.grid[y][x] = EMPTY
                self.hidden.pop((x, y), None)
                for d in rng.sample(DIRS, 4):
                    nx, ny = x + d[0], y + d[1]
                    if self.grid[ny][nx] == BRUSH:
                        self.grid[ny][nx] = EMPTY
                        self.hidden.pop((nx, ny), None)
                        break
                self.enemies.append(ENEMY_TYPES[kind](self, x, y))
        
        self.ground = pygame.Surface((MAP_W, MAP_H))
        for y in range(ROWS):
            for x in range(COLS):
                self.ground.blit(Assets.sprite("grass", (x * 5 + y * 3) % 3), (x * TILE, y * TILE))
        self.bombs, self.explosions, self.powerups, self.popups = [], [], [], []
        self.player.reset_position(1, 1)
        self.player.facing = "down"
        self.level_time = cfg["time"]
        self.phase, self.phase_timer = "intro", 2.4
        self.paused = False
        self.audio.play("start")

    
    def detonate(self, b):
        self.bombs.remove(b)
        cells, brushes = [(b.gx, b.gy)], []
        for dx, dy in DIRS:
            for i in range(1, b.range + 1):
                x, y = b.gx + dx * i, b.gy + dy * i
                t = self.grid[y][x]
                if t == WALL:
                    break
                cells.append((x, y))
                if t == BRUSH:                    
                    brushes.append((x, y))
                    break
        cs = set(cells)
        for other in self.bombs:                  
            if (other.gx, other.gy) in cs:
                other.timer = 0
        self.powerups = [p for p in self.powerups if not ((p.gx, p.gy) in cs and p.age > 0.7)]
        for (x, y) in brushes:
            self.grid[y][x] = EMPTY
            self.score += 5
            if (x, y) in self.hidden:
                self.powerups.append(PowerUp(x, y, self.hidden.pop((x, y))))
        self.explosions.append(Explosion(cells))
        self.audio.play("explosion", 0.9)
        if brushes:
            self.audio.play("crunch", 0.7)

    
    def update_play(self, dt):
        if self.paused:
            return
        self.shake = max(0.0, self.shake - dt)
        for p in self.popups:
            p[2] -= 30 * dt
            p[3] -= dt
        self.popups = [p for p in self.popups if p[3] > 0]
        for e in self.explosions:
            e.update(dt)
        self.explosions = [e for e in self.explosions if e.timer > 0]

        if self.phase == "intro":
            self.phase_timer -= dt
            if self.phase_timer <= 0:
                self.phase = "play"
            return
        if self.phase in ("clear", "lost"):
            self.phase_timer -= dt
            for en in self.enemies:
                if en.dead:
                    en.update(dt)
            if self.phase_timer <= 0:
                if self.phase == "lost":
                    self.state = "gameover"
                elif self.level_idx + 1 < len(LEVELS):
                    self.start_level(self.level_idx + 1)
                else:
                    self.state = "victory"
            return

        pl = self.player
        pl.update(dt, pygame.key.get_pressed())
        self.level_time -= dt
        sec = int(self.level_time)
        if 0 <= sec < 10 and sec != self._last_sec:     
            self.audio.play("tick", 0.6)
        self._last_sec = sec
        for b in self.bombs:
            b.update(dt)
        while True:                                   
            ready = [b for b in self.bombs if b.timer <= 0]
            if not ready:
                break
            for b in ready:
                self.detonate(b)
        for en in self.enemies:
            en.update(dt)
        for p in self.powerups:
            p.update(dt)

        
        for p in list(self.powerups):
            if (p.gx, p.gy) == pl.tile:
                msg = p.apply(pl)
                self.audio.play("heal" if p.kind == "erva" else "powerup")
                self.powerups.remove(p)
                self.score += 25
                self.popup(f"{POWERUPS[p.kind][0]}: {msg}", p.gx * TILE + TILE // 2, p.gy * TILE, LIGHT_GREEN)

        
        for ex in self.explosions:
            for en in self.enemies:
                if not en.dead and en.tile in ex.cellset:
                   en.hit()
            if pl.tile in ex.cellset:
                pl.hurt()
        
        for en in self.enemies:
            if en.dead:
                continue
            if math.hypot(en.cx - pl.center[0], en.cy - pl.center[1]) < TILE * 0.62:
                pl.hurt()
            if pl.tile in en.hazards():
                pl.hurt()

        if pl.lives <= 0 or self.level_time <= 0:
            self.phase, self.phase_timer = "lost", 1.6
            if pl.lives > 0:                      
                self.audio.play("player_death")
            self.audio.stop_music()
        elif all(en.dead for en in self.enemies):
            bonus = int(self.level_time) * 5
            self.score += 100 + bonus
            self.phase, self.phase_timer = "clear", 3.2
            self.audio.play("clear")
            self.player.invuln = 99
            self.popup(f"Bônus de tempo +{bonus}", MAP_W / 2, MAP_H / 2 + 50, GOLD)

    def update(self, dt):
        self.t += dt
        if self.state != self._prev_state:        
            self._prev_state = self.state
            self.fade = 1.0
        self.fade = max(0.0, self.fade - dt * 2.5)
        if self.state == "victory":                
            if len(self.confetti) < 140:
                self.confetti.append([random.uniform(0, SCREEN_W), -8, random.uniform(80, 180),
                                      random.choice([(255, 214, 64), (232, 64, 56), (90, 200, 120), (90, 160, 240)])])
            for c in self.confetti:
                c[1] += c[2] * dt
                if c[1] > SCREEN_H:
                    c[0], c[1] = random.uniform(0, SCREEN_W), -8
        self.mute_msg = max(0.0, self.mute_msg - dt)
        key = MUSIC_KEY[self.state]
        if key != self._music_key:              
            self._music_key = key
            self.audio.music_for(key)
        if self.state == "story":
            self.story_chars = min(len(STORY_TEXT), self.story_chars + 38 * dt)
            n = int(self.story_chars)
            if n > self._last_chars:             
                if STORY_TEXT[n - 1] != " " and n % 2 == 0:
                    self.audio.play("type%d" % random.randint(0, 2), 0.6)
                self._last_chars = n
        elif self.state == "play":
            self.update_play(dt)

     
    def handle_key(self, key):
        enter = key in (pygame.K_RETURN, pygame.K_KP_ENTER)
        if key == pygame.K_F11:
            pygame.display.toggle_fullscreen()
        elif key == pygame.K_m:
            self.audio.toggle_mute()
            self.mute_msg = 1.5
        elif self.state == "menu":
            if key in (pygame.K_UP, pygame.K_w):
                self.menu_index = (self.menu_index - 1) % 3
                self.audio.play("menu_move")
            elif key in (pygame.K_DOWN, pygame.K_s):
                self.menu_index = (self.menu_index + 1) % 3
                self.audio.play("menu_move")
            elif enter:
                self.audio.play("menu_select")
                if self.menu_index == 0:
                    self.state, self.story_chars, self._last_chars = "story", 0.0, 0
                elif self.menu_index == 1:
                    self.state = "lore"
                else:
                    pygame.quit()
                    sys.exit()
        elif self.state == "lore":
            if enter or key == pygame.K_ESCAPE:
                self.audio.play("menu_move")
                self.state = "menu"
        elif self.state == "story":
            if key == pygame.K_ESCAPE:
                self.state = "menu"
            elif enter:
                if self.story_chars >= len(STORY_TEXT):
                    self.new_game()
                else:
                    self.story_chars = len(STORY_TEXT)       
        elif self.state == "play":
            if key == pygame.K_SPACE and self.phase == "play" and not self.paused:
                self.player.try_plant()
            elif key == pygame.K_p:
                self.paused = not self.paused
                self.audio.pause(self.paused)
                if not self.paused:
                    self.audio.play("pause")
            elif key == pygame.K_ESCAPE:
                self.state = "menu"
        elif self.state in ("gameover", "victory"):
            if enter:
                self.new_game()
            elif key == pygame.K_ESCAPE:
                self.state = "menu"

   
    def draw_menu(self):
        s = self.screen
        self.scene.draw(s, self.t)
        bob = int(math.sin(self.t * 2) * 2) * 3
        for img, y in ((self.logo("GUARDIÃO", 10, (255, 240, 130), (238, 140, 30)), 26 + bob),
                       (self.logo("DA MATA", 10, (170, 246, 150), (30, 150, 72)), 132 + bob)):
            s.blit(img, (SCREEN_W // 2 - img.get_width() // 2, y))
        self.text(s, "SEMENTES DE URUCUM E GUARANÁ CONTRA A FÚRIA DO FOLCLORE", self.f_small, CREAM,
                  (SCREEN_W // 2, 252), "center")
        win = pygame.Rect(SCREEN_W // 2 - 350, 318, 700, 250)
        self.window(win)
        for i, label in enumerate(("JOGAR", "HISTÓRIA / LENDAS", "SAIR")):
            y = win.y + 40 + i * 64
            sel = i == self.menu_index
            if sel:                                          
                bar = pygame.Rect(win.x + 28, y - 8, win.w - 56, 54)
                pygame.draw.rect(s, INK, bar)
                pygame.draw.rect(s, GOLD_DK, bar.inflate(-6, -6))
                pygame.draw.rect(s, (150, 84, 24), bar.inflate(-12, -12))
                k = int(math.sin(self.t * 8) * 2)
                s.blit(Assets.sprite("seed", 0, 48), (bar.x + 6, bar.y + 3 + k))
                s.blit(Assets.sprite("seed", 1, 48), (bar.right - 54, bar.y + 3 - k))
            self.text(s, label, self.f_med, GOLD if sel else CREAM, (SCREEN_W // 2, y), "center")
        x0 = int(self.t * 70) % (SCREEN_W + 520) - 140     
        for i, nm in enumerate(("player", "curupira", "boitata", "mula")):
            fr = int(self.t * 6 + i) % 2
            s.blit(Assets.sprite(nm, ("right", fr)), (x0 - i * 96, 594 + (-3 if fr else 0)))
        self.text(s, "SETAS OU W/S: ESCOLHER    ENTER: CONFIRMAR    M: SOM    F11: TELA CHEIA",
                  self.f_tiny, CREAM, (SCREEN_W // 2, 690), "center")

    def draw_lore(self):
        s = self.screen
        self.scene.draw(s, self.t, dim=150)
        t = self.logo("BESTIÁRIO DA MATA", 6, (255, 240, 130), (238, 140, 30))
        s.blit(t, (SCREEN_W // 2 - t.get_width() // 2, 8))
        cards = [
            ("curupira", ("down", 0), "CURUPIRA",
             "PROTETOR DAS MATAS, DE CABELO DE FOGO E PÉS VIRADOS PARA TRÁS. MUDA DE RUMO NOS "
             "CRUZAMENTOS E ÀS VEZES DÁ MEIA-VOLTA PARA TE ENGANAR."),
            ("boitata", ("right", 0), "BOITATÁ",
             "SERPENTE DE FOGO QUE NUNCA PARA. SE VOCÊ CRUZAR O SEU OLHAR, ELE VEM ATRÁS. "
             "DEIXA BRASAS NO CHÃO, MAS SÓ AS SEMENTES O ABATEM."),
            ("mula", ("right", 0), "MULA SEM CABEÇA",
             "PATRULHA DEVAGAR, MAS SE TE VIR EM LINHA RETA, EMPINA E DISPARA NUMA ARRANCADA "
             "FEROZ. DESVIE PARA O LADO!"),
        ]
        for i, (nm, v, title, desc) in enumerate(cards):
            r = pygame.Rect(40 + i * 408, 100, 388, 324)
            self.window(r)
            hop = -int(abs(math.sin(self.t * 3 + i)) * 2) * 3
            fr = int(self.t * 4 + i) % 2
            big = pygame.transform.scale(Assets.sprite(nm, (v[0], fr)), (96, 96))
            s.blit(big, (r.centerx - 48, r.y + 22 + hop))
            tf = self.f_med if self.f_med.size(title)[0] <= r.w - 40 else self.f_small
            self.text(s, title, tf, GOLD, (r.centerx, r.y + 124 + (6 if tf is self.f_small else 0)), "center")
            for j, line in enumerate(wrap_text(desc, self.f_tiny, r.w - 52)):
                self.text(s, line, self.f_tiny, CREAM, (r.x + 26, r.y + 172 + j * 22))
        pw = pygame.Rect(40, 462, SCREEN_W - 80, 206)
        self.window(pw, "PODERES DA FLORESTA")
        for i, kind in enumerate(POWERUPS):
            x = 76 + i * 296
            s.blit(Assets.sprite("powerup_" + kind, 0, 64), (x, 494))
            self.text(s, POWERUPS[kind][0], self.f_tiny, LIGHT_GREEN, (x + 76, 498))
            for j, line in enumerate(wrap_text(POWERUPS[kind][1], self.f_tiny, 190)):
                self.text(s, line, self.f_tiny, CREAM, (x + 76, 526 + j * 22))
        self.text(s, "CUIDADO: AS SEMENTES EXPLOSIVAS TAMBÉM FEREM O GUARDIÃO!", self.f_tiny, GOLD,
                  (SCREEN_W // 2, 604), "center")
        self.text(s, "ENTER OU ESC: VOLTAR", self.f_small, CREAM, (SCREEN_W // 2, 686), "center")

    def draw_story(self):
        s = self.screen
        self.scene_dark.draw(s, self.t)
        title = self.logo("O DESPERTAR DA NÉVOA", 5, (255, 130, 110), (200, 40, 60))
        s.blit(title, (SCREEN_W // 2 - title.get_width() // 2, 18))
        for nm, v, x in (("curupira", ("down", 0), 560), ("boitata", ("right", 0), 720), ("mula", ("left", 0), 900)):
            sil = pygame.transform.scale(Assets.sprite(nm, v), (96, 96))
            sil.fill((26, 12, 34, 255), special_flags=pygame.BLEND_RGBA_MIN)     
            y = 244 - int(abs(math.sin(self.t * 2 + x)) * 2) * 3
            s.blit(sil, (x, y))
            if nm == "curupira" and math.sin(self.t * 1.5) > -0.6:               
                pygame.draw.rect(s, (255, 50, 40), (x + 30, y + 48, 12, 6))
                pygame.draw.rect(s, (255, 50, 40), (x + 54, y + 48, 12, 6))
        guardian = pygame.transform.scale(Assets.sprite("player", ("right", 0)), (144, 144))
        s.blit(guardian, (300, 206))
        box = pygame.Rect(90, 376, 1100, 290)
        self.window(box, "NARRADOR")
        remaining = int(self.story_chars)               
        for i, line in enumerate(wrap_text(STORY_TEXT, self.f_story, box.w - 60)):
            part = line[:max(0, remaining)]
            remaining -= len(line) + 1
            if part:
                self.text(s, part, self.f_story, CREAM, (box.x + 30, box.y + 38 + i * 36))
        done = self.story_chars >= len(STORY_TEXT)
        if done and int(self.t * 2) % 2 == 0:           
            ax, ay = box.right - 52, box.bottom - 40
            pygame.draw.polygon(s, INK, [(ax - 3, ay - 3), (ax + 27, ay - 3), (ax + 12, ay + 18)])
            pygame.draw.polygon(s, GOLD, [(ax, ay), (ax + 24, ay), (ax + 12, ay + 12)])
        self.text(s, "ENTER: COMEÇAR A JORNADA" if done else "ENTER: ACELERAR O TEXTO", self.f_tiny, CREAM,
                  (SCREEN_W // 2, 678), "center")

    def draw_end(self, victory):
        s = self.screen
        (self.scene if victory else self.scene_dark).draw(s, self.t, dim=60)
        if victory:
            lg = self.logo("FLORESTA SALVA!", 8, (255, 244, 140), (240, 150, 30))
            lines = ("OS ESPÍRITOS SE ACALMARAM E A NÉVOA SE DISSIPOU.", "VOCÊ É O VERDADEIRO GUARDIÃO DA MATA!")
            for c in self.confetti:
                pygame.draw.rect(s, c[3], (int(c[0]), int(c[1]), 6, 6))
        else:
            lg = self.logo("FIM DE JOGO", 10, (255, 130, 110), (190, 30, 50))
            lines = ("A NÉVOA VENCEU... POR ENQUANTO.", "A MATA PRECISA DO SEU GUARDIÃO. TENTE DE NOVO!")
        s.blit(lg, (SCREEN_W // 2 - lg.get_width() // 2, 36))
        win = pygame.Rect(SCREEN_W // 2 - 520, 230, 1040, 270)
        self.window(win)
        self.text(s, lines[0], self.f_small, CREAM, (SCREEN_W // 2, win.y + 34), "center")
        self.text(s, lines[1], self.f_small, LIGHT_GREEN, (SCREEN_W // 2, win.y + 74), "center")
        self.text(s, "PONTUAÇÃO FINAL", self.f_small, CREAM, (SCREEN_W // 2, win.y + 130), "center")
        self.text(s, "%06d" % self.score, self.f_big, GOLD, (SCREEN_W // 2, win.y + 164), "center")
        names = ("player", "curupira", "boitata", "mula") if victory else ("curupira", "boitata", "mula")
        for i, nm in enumerate(names):
            fr = int(self.t * 3 + i) % 2
            s.blit(Assets.sprite(nm, ("right", fr)), (SCREEN_W // 2 - len(names) * 56 + i * 112, 536))
        if int(self.t * 2) % 2 == 0:
            self.text(s, "ENTER: JOGAR DE NOVO", self.f_med, WHITE, (SCREEN_W // 2, 600), "center")
        self.text(s, "ESC: MENU PRINCIPAL", self.f_small, CREAM, (SCREEN_W // 2, 660), "center")

    
    def draw_play(self):
        s = self.screen
        self.scene.draw(s, self.t, dim=140)
        self.draw_hud()
        w = self.world
        w.blit(self.ground, (0, 0))
        for en in self.enemies:
            if isinstance(en, Boitata):
                en.draw_embers(w)
        for p in self.powerups:
            p.draw(w)
        for y in range(ROWS):
            for x in range(COLS):
                t = self.grid[y][x]
                if t == WALL:
                    border = x in (0, COLS - 1) or y in (0, ROWS - 1)
                    name = "tree" if border or (x // 2 + y // 2) % 3 else "rock"
                    w.blit(Assets.sprite(name), (x * TILE, y * TILE))
                elif t == BRUSH:
                    w.blit(Assets.sprite("log" if (x + y * 2) % 4 == 0 else "bush"), (x * TILE, y * TILE))
        for b in self.bombs:
            b.draw(w)
        for e in self.explosions:
            e.draw(w)
        for en in self.enemies:
            en.draw(w)
        self.player.draw(w)
        for txt, x, y, t, col in self.popups:
            img = self.f_tiny.render(txt, True, col)
            sh = self.f_tiny.render(txt, True, INK)
            px = min(max(x - img.get_width() / 2, 2), MAP_W - img.get_width() - 4)
            w.blit(sh, (px + 2, y + 2))
            w.blit(img, (px, y))
        ox = oy = 0
        if self.shake > 0:
            ox, oy = random.randint(-4, 4), random.randint(-4, 4)
        self.window(pygame.Rect(MAP_X - 12, MAP_Y - 12, MAP_W + 24, MAP_H + 24), fill=False)
        s.set_clip(pygame.Rect(MAP_X, MAP_Y, MAP_W, MAP_H))
        s.blit(w, (MAP_X + ox, MAP_Y + oy))
        s.set_clip(None)

        if self.phase == "intro":                               
            self.banner("FASE %d" % (self.level_idx + 1), LEVELS[self.level_idx]["name"])
        elif self.phase == "clear":
            self.banner("FASE CONCLUÍDA!", "A MATA RESPIRA ALIVIADA...")
        elif self.phase == "lost":
            self.banner("O GUARDIÃO CAIU...", "", RED)
        if self.paused:
            self.banner("PAUSADO", "PRESSIONE P PARA CONTINUAR")

    def banner(self, big, small, color=GOLD):
        r = pygame.Rect(SCREEN_W // 2 - 380, MAP_Y + MAP_H // 2 - 80, 760, 160)
        self.window(r)
        self.text(self.screen, big, self.f_big, color, (SCREEN_W // 2, r.y + 30), "center")
        if small:
            self.text(self.screen, small, self.f_small, CREAM, (SCREEN_W // 2, r.y + 100), "center")

    def draw_hud(self):
        s, pl = self.screen, self.player
        self.window(pygame.Rect(8, 6, 1264, 80))                 
        self.text(s, "FASE %d" % (self.level_idx + 1), self.f_med, GOLD, (34, 24))
        self.text(s, LEVELS[self.level_idx]["name"], self.f_tiny, LIGHT_GREEN, (190, 40))
        self.text(s, "PONTOS", self.f_tiny, CREAM, (SCREEN_W // 2, 16), "center")
        self.text(s, "%06d" % self.score, self.f_med, WHITE, (SCREEN_W // 2, 34), "center")
        for i in range(Player.MAX_LIVES):                        
            img = Assets.sprite("heart", 0, 32)
            if i >= pl.lives:
                img = img.copy()
                img.fill((255, 255, 255, 60), special_flags=pygame.BLEND_RGBA_MULT)
            s.blit(img, (840 + i * 38, 30))
        secs = max(0, int(self.level_time))
        self.text(s, "TEMPO", self.f_tiny, CREAM, (1160, 16), "center")
        self.text(s, "%02d:%02d" % (secs // 60, secs % 60), self.f_med, RED if secs < 30 else WHITE,
                  (1160, 34), "center")

        left = pygame.Rect(12, 116, 240, 404)                   
        self.window(left, "PODERES")
        active = len([b for b in self.bombs if b.owner is pl])
        rows = [("fogo", "ALCANCE", "%d" % pl.bomb_range),
                ("semente", "SEMENTES", "%d/%d" % (pl.max_bombs - active, pl.max_bombs)),
                ("saci", "VELOCIDADE", "NV %d/5" % pl.speed_level),
                ("erva", "ESCUDO", "%ds" % pl.shield if pl.shield > 0 else "--")]
        for i, (kind, label, val) in enumerate(rows):
            y = left.y + 44 + i * 84
            s.blit(Assets.sprite("powerup_" + kind, 0, 48), (left.x + 24, y))
            self.text(s, label, self.f_tiny, CREAM, (left.x + 84, y + 2))
            self.text(s, val, self.f_small, GOLD if val != "--" else (150, 140, 130), (left.x + 84, y + 22))

        right = pygame.Rect(SCREEN_W - 252, 116, 240, 520)       
        self.window(right, "LEGENDA")
        for i, kind in enumerate(POWERUPS):
            y = right.y + 44 + i * 72
            s.blit(Assets.sprite("powerup_" + kind, 0, 32), (right.x + 20, y))
            self.text(s, POWERUPS[kind][0], self.f_tiny, LIGHT_GREEN, (right.x + 62, y))
            for j, line in enumerate(wrap_text(POWERUPS[kind][1], self.f_tiny, 160)):
                self.text(s, line, self.f_tiny, CREAM, (right.x + 62, y + 22 + j * 20))
        left_en = len([e for e in self.enemies if not e.dead])
        self.text(s, "ESPÍRITOS", self.f_tiny, CREAM, (right.centerx, right.y + 346), "center")
        self.text(s, "%d" % left_en, self.f_big, RED if left_en else LIGHT_GREEN, (right.centerx, right.y + 366), "center")
        for i, nm in enumerate(("curupira", "boitata", "mula")):
            s.blit(Assets.sprite(nm, ("right", int(self.t * 3 + i) % 2)), (right.x + 24 + i * 62, right.y + 456))
        self.text(s, "WASD/SETAS: MOVER   ESPAÇO: PLANTAR   P: PAUSA   M: SOM   ESC: MENU", self.f_tiny, CREAM,
                  (SCREEN_W // 2, 664), "center")

    def draw(self):
        {"menu": self.draw_menu, "lore": self.draw_lore, "story": self.draw_story,
         "play": self.draw_play, "gameover": lambda: self.draw_end(False),
         "victory": lambda: self.draw_end(True)}[self.state]()
        a = int(self.fade * 255) // 32 * 32                      
        if a > 0:
            self.fade_surf.set_alpha(min(255, a))
            self.screen.blit(self.fade_surf, (0, 0))
        if not self.audio.ok:
            self.text(self.screen, "SEM ÁUDIO: " + self.audio.error[:70], self.f_tiny, (255, 130, 110),
                      (10, SCREEN_H - 24))
        if self.mute_msg > 0:
            self.text(self.screen, "SOM: DESLIGADO (M)" if self.audio.muted else "SOM: LIGADO (M)",
                      self.f_small, WHITE, (SCREEN_W - 20, SCREEN_H - 40), "right")
        pygame.display.flip()

    
    def run(self):
        while True:
            dt = min(self.clock.tick(FPS) / 1000.0, 0.05)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    self.handle_key(event.key)
            self.update(dt)
            self.draw()


if __name__ == "__main__":
    Game().run()
