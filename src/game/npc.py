import pygame as pg
import math
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent

class NPC(pg.sprite.Sprite):
    def __init__(self, x: float, y: float):
        super().__init__()
        self.image = pg.image.load(BASE_DIR / "assets" / "aida.png").convert_alpha()
        self.image = pg.transform.scale(self.image, (self.image.get_width() * 1.5, self.image.get_height() * 1.5))
        self.rect = pg.Rect(x, y, 24, 16)
        self.image_rect = self.image.get_rect()
        self.speed = 100.0
        self.path = []
        self.current_node_index = 0
        self.movement_vector = pg.Vector2(0, 0)
        self.pos = pg.Vector2(self.rect.topleft)

    def update(self, dt: float, obstacle_rects: list[pg.Rect]):
        if self.path and self.current_node_index < len(self.path):
            target_node = self.path[self.current_node_index]
            target_pos = pg.Vector2(target_node.x * 64 + 20, target_node.y * 64 + 20)
            current_pos = pg.Vector2(self.rect.topleft)

            distance_vector = target_pos - current_pos
            distance = distance_vector.length()
            
            if distance < 4.0 or self.current_node_index >= len(self.path):
                self.current_node_index += 1
                return

            if distance > 0:
                direction = distance_vector.normalize()
                self.movement_vector = direction * self.speed * dt

                self.pos.x += self.movement_vector.x
                self.rect.x = int(self.pos.x)
                collision_x = self.resolve_collisions_axis(dt, obstacle_rects, axis='x')

                self.pos.y += self.movement_vector.y
                self.rect.y = int(self.pos.y)
                collision_y = self.resolve_collisions_axis(dt, obstacle_rects, axis='y')

                if collision_x and not collision_y and direction.y != 0:
                    vel_y = math.copysign(self.speed * dt, direction.y)
                    self.pos.y += vel_y - self.movement_vector.y
                    self.rect.y = int(self.pos.y)
                    self.resolve_collisions_axis(dt, obstacle_rects, axis='y')
                elif collision_y and not collision_x and direction.x != 0:
                    vel_x = math.copysign(self.speed * dt, direction.x)
                    self.pos.x += vel_x - self.movement_vector.x
                    self.rect.x = int(self.pos.x)
                    self.resolve_collisions_axis(dt, obstacle_rects, axis='x')
            

    def draw(self, screen: pg.Surface):
        self.image_rect.midbottom = self.rect.midbottom
        screen.blit(self.image, self.image_rect)
        pg.draw.rect(screen, (255, 0, 0), self.rect, 2)

    def resolve_collisions_axis(self, dt: float, obstacle_rects: list[pg.Rect], axis: str = 'x'):
        collision_occurred = False
        for obstacle_rect in obstacle_rects:
            if self.rect.colliderect(obstacle_rect):
                collision_occurred = True
                if axis == 'x':
                    if self.movement_vector.x > 0:
                        self.rect.right = obstacle_rect.left
                    elif self.movement_vector.x < 0:
                        self.rect.left = obstacle_rect.right
                    self.pos.x = float(self.rect.x)
                elif axis == 'y':
                    if self.movement_vector.y > 0:
                        self.rect.bottom = obstacle_rect.top
                    elif self.movement_vector.y < 0:
                        self.rect.top = obstacle_rect.bottom
                    self.pos.y = float(self.rect.y)
        return collision_occurred