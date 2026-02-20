import pygame
import sys
import random
from collections import deque

WIDTH, HEIGHT = 600, 650
GRID_SIZE = 10
CELL_SIZE = WIDTH // GRID_SIZE

WHITE, LIGHT_GRAY, DARK = (255, 255, 255), (230, 230, 230), (30, 30, 30)
BLUE = (0, 0, 255)

class DungeonEscape:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Logical Dungeon Escape - Fixed")
        self.font = pygame.font.SysFont("Arial", 18)
        self.clock = pygame.time.Clock()
        
        self.player_pos = (0, 0)
        self.exit_pos = (9, 9)
        self.stamina = 200
        self.game_over = False
        self.status = "System Ready"
        self.monster_tick = 0
        
        self.monsters, self.traps, self.walls = [], [], []
        self.generate_dungeon()
        self.load_assets()

    def load_assets(self):
        try:
            self.img_player = pygame.transform.scale(pygame.image.load("rover.png"), (CELL_SIZE, CELL_SIZE))
            self.img_monster = pygame.transform.scale(pygame.image.load("monster.png"), (CELL_SIZE, CELL_SIZE))
            self.img_trap = pygame.transform.scale(pygame.image.load("trap.png"), (CELL_SIZE, CELL_SIZE))
            self.img_exit = pygame.transform.scale(pygame.image.load("exit.png"), (CELL_SIZE, CELL_SIZE))
            self.img_wall = pygame.transform.scale(pygame.image.load("wall.png"), (CELL_SIZE, CELL_SIZE))
        except:
            self.img_player = self.img_monster = self.img_trap = self.img_exit = self.img_wall = None

    def generate_dungeon(self):
        
        while len(self.monsters) < 6:
            pos = [random.randint(1, 8), random.randint(1, 8)]
            if pos not in self.monsters and tuple(pos) != self.exit_pos:
                self.monsters.append(pos)
        
      
        while len(self.traps) < 6:
            pos = (random.randint(1, 9), random.randint(1, 9))
            if pos not in self.traps and pos not in [tuple(m) for m in self.monsters] and pos != self.exit_pos:
                self.traps.append(pos)
                
        
        while len(self.walls) < 12:
            pos = (random.randint(0, 9), random.randint(0, 9))
            if pos not in self.walls and pos not in self.traps and pos not in [tuple(m) for m in self.monsters]:
                if pos != (0, 0) and pos != self.exit_pos:
                    self.walls.append(pos)

    def move_monsters(self):
        self.monster_tick += 1
        if self.monster_tick % 2 != 0: return 
        
        for m in self.monsters:
            dirs = [(-1, 0), (1, 0), (0, -1), (0, 1)]
            random.shuffle(dirs)
            for dx, dy in dirs:
                nx, ny = m[0] + dx, m[1] + dy
                if 0 <= nx < GRID_SIZE and 0 <= ny < GRID_SIZE:
                   
                    if (nx, ny) not in self.walls and (nx, ny) not in self.traps and (nx, ny) != self.exit_pos:
                        m[0], m[1] = nx, ny
                        break

    def get_neighbors(self, pos):
        n = []
        danger_zone = set()
        for m in self.monsters:
            danger_zone.add((m[0], m[1]))
            for dx, dy in [(-1,0), (1,0), (0,-1), (0,1)]:
                danger_zone.add((m[0]+dx, m[1]+dy))
        
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nx, ny = pos[0] + dx, pos[1] + dy
            if 0 <= nx < GRID_SIZE and 0 <= ny < GRID_SIZE:
                if (nx, ny) not in self.walls and (nx, ny) not in self.traps:
                   
                    if (nx, ny) not in danger_zone or (nx, ny) == self.exit_pos:
                        n.append((nx, ny))
        return n

    def bfs(self):
        q = deque([(self.player_pos, [])])
        v = {self.player_pos}
        while q:
            (curr), p = q.popleft()
            if curr == self.exit_pos: return p
            for nxt in self.get_neighbors(curr):
                if nxt not in v:
                    v.add(nxt)
                    q.append((nxt, p + [nxt]))
        return None

    def update(self):
        if self.game_over: return
        self.move_monsters()
      
        x, y = self.player_pos
        self.status = "Scanning path..."
        for m in self.monsters:
            if abs(x - m[0]) + abs(y - m[1]) <= 1:
                self.status = "LOGIC: I smell a monster!"
        if abs(x - self.exit_pos[0]) + abs(y - self.exit_pos[1]) < 4:
            self.status = "LOGIC: Exit light detected!"

        path = self.bfs()
        if path:
            self.player_pos = path[0]
            self.stamina -= 1
        else:
            self.status = "WAITING: Paths are blocked by monsters!"
        
        if self.player_pos == self.exit_pos:
            self.status = "GOAL: Escaped!"
            self.game_over = True
        elif self.stamina <= 0:
            self.status = "FAILED: Out of stamina!"
            self.game_over = True
        
        for m in self.monsters:
            if self.player_pos == (m[0], m[1]):
                self.status = "GAME OVER: Caught!"
                self.game_over = True

    def draw(self):
        self.screen.fill(WHITE)
        for y in range(GRID_SIZE):
            for x in range(GRID_SIZE):
                r = pygame.Rect(x*CELL_SIZE, y*CELL_SIZE, CELL_SIZE, CELL_SIZE)
                pygame.draw.rect(self.screen, LIGHT_GRAY, r, 1)
        
        for x, y in self.walls: self.screen.blit(self.img_wall, (x*CELL_SIZE, y*CELL_SIZE))
        for x, y in self.traps: self.screen.blit(self.img_trap, (x*CELL_SIZE, y*CELL_SIZE))
        for m in self.monsters: self.screen.blit(self.img_monster, (m[0]*CELL_SIZE, m[1]*CELL_SIZE))
        self.screen.blit(self.img_exit, (self.exit_pos[0]*CELL_SIZE, self.exit_pos[1]*CELL_SIZE))
        self.screen.blit(self.img_player, (self.player_pos[0]*CELL_SIZE, self.player_pos[1]*CELL_SIZE))

        pygame.draw.rect(self.screen, LIGHT_GRAY, (0, 600, WIDTH, 50))
        info = self.font.render(f"Stamina: {self.stamina} | {self.status}", True, DARK)
        self.screen.blit(info, (10, 615))

    def run(self):
        while True:
            for e in pygame.event.get():
                if e.type == pygame.QUIT: pygame.quit(); sys.exit()
            self.update()
            self.draw()
            pygame.display.flip()
            self.clock.tick(5) 

if __name__ == "__main__":
    DungeonEscape().run()