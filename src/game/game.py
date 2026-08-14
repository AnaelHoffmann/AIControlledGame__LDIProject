import sys
import os

if hasattr(sys, '_MEIPASS'):
    sys.path.append(sys._MEIPASS)
else:
    sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

import pygame as pg
from src.astar.astar import AStar, Node
from src.game.npc import NPC

pg.init()
screen = pg.display.set_mode((1280, 720))
pg.display.set_caption("A* Pathfinding Visualization")
clock = pg.time.Clock()
is_running = True

grid_cols, grid_rows = 20, 11
astar = AStar(start_node=None, target_node=None)
astar.create_map(grid_cols, grid_rows)

start_gx, start_gy = 1, 5
finish_gx, finish_gy = 5, 10

astar.start_node = astar.map[start_gx][start_gy]
astar.target_node = astar.map[finish_gx][finish_gy]

npc = NPC(start_gx * 64, start_gy * 64)

def recalculate_npc_path():
    current_gx = int(npc.rect.left // 64)
    current_gy = int(npc.rect.top // 64)
    
    if 0 <= current_gx < len(astar.map) and 0 <= current_gy < len(astar.map[0]):
        astar.start_node = astar.map[current_gx][current_gy]
        new_path = astar.find_path()
        if new_path:
            npc.path = new_path
            npc.current_node_index = 0

recalculate_npc_path()


def build_grid_surface(astar: AStar) -> pg.Surface:
    width = len(astar.map) * 64
    height = len(astar.map[0]) * 64
    surface = pg.Surface((width, height))
    surface.fill((0, 0, 0))
    for col in astar.map:
        for node in col:
            node.draw(surface)
    return surface

def get_obstacle_rects(astar) -> list[pg.Rect]:
    rects = []
    for col in astar.map:
        for node in col:
            if node.type == 1:
                rects.append(pg.Rect(node.x * 64, node.y * 64, 64, 64))
    return rects

def redraw_node(surface: pg.Surface, node: Node):
    rect = pg.Rect(node.x * 64, node.y * 64, 64, 64)
    surface.fill((0, 0, 0), rect)
    node.draw(surface)

def draw_way(way_nodes: list[Node], cell_width: int = 64):
    if not way_nodes or len(way_nodes) < 2:
        return

    RED = (255, 0, 0)
    half_cell = cell_width // 2

    for i in range(len(way_nodes) - 1):
        current_node = way_nodes[i]
        next_node = way_nodes[i + 1]

        current_center = pg.Vector2(
            (current_node.x * cell_width) + half_cell, 
            (current_node.y * cell_width) + half_cell
        )
        next_center = pg.Vector2(
            (next_node.x * cell_width) + half_cell, 
            (next_node.y * cell_width) + half_cell
        )

        pg.draw.line(screen, RED, current_center, next_center, 4)


grid_surface = build_grid_surface(astar)
last_obstacle_cell = None

while is_running:
    dt = clock.tick(60) / 1000

    mouse_btns = pg.mouse.get_pressed()
    mouse_pos = pg.mouse.get_pos()

    for event in pg.event.get():
        if event.type == pg.QUIT:
            is_running = False
        if event.type == pg.MOUSEBUTTONUP and event.button == 3:
            last_obstacle_cell = None

    map_width, map_height = len(astar.map), len(astar.map[0])
    gx, gy = mouse_pos[0] // 64, mouse_pos[1] // 64
    in_bounds = 0 <= gx < map_width and 0 <= gy < map_height

    if mouse_btns[0] and in_bounds:
        clicked_node = astar.map[gx][gy]
        if clicked_node is not astar.target_node and clicked_node.type != 1:
            astar.target_node = clicked_node
            recalculate_npc_path()

    if mouse_btns[2] and in_bounds:
        if (gx, gy) != last_obstacle_cell:
            obstacle_node = astar.map[gx][gy]

            if obstacle_node is not astar.target_node:
                obstacle_node.type = 1
                redraw_node(grid_surface, obstacle_node)
                last_obstacle_cell = (gx, gy)

                recalculate_npc_path()
    obstacles = get_obstacle_rects(astar)
    npc.update(dt, obstacles)

    screen.fill((0, 0, 0))
    screen.blit(grid_surface, (0, 0))
    npc.draw(screen)

    if hasattr(npc, 'path') and npc.path:
        draw_way(npc.path)

    pg.display.flip()

pg.quit()