import math
import heapq
import itertools
import pygame as pg

class Node:
    def __init__(self, x: int, y: int, type: int = 0):
        self.x, self.y = x, y
        self.type = type
        self.previous_node = None
        self.g = math.inf
        self.h = 0.0
        self.f = math.inf

    def draw(self, screen: pg.Surface):
        rect = pg.Rect(self.x * 64, self.y * 64, 64, 64)
        if self.type == 0:
            pg.draw.rect(screen, (255, 255, 255), rect, 2)
        elif self.type == 1:
            pg.draw.rect(screen, (0, 255, 0), rect)

    def is_pressed(self):
        mouse_btns = pg.mouse.get_pressed()
        mouse_pos = pg.mouse.get_pos()
        local_mouse_pos = mouse_pos[0] // 64, mouse_pos[1] // 64

        if mouse_btns[0] and local_mouse_pos == (self.x, self.y):
            return True
        return False

    def generate_obstacle(self):
        mouse_btns = pg.mouse.get_pressed()
        mouse_pos = pg.mouse.get_pos()
        local_mouse_pos = mouse_pos[0] // 64, mouse_pos[1] // 64

        if mouse_btns[2] and local_mouse_pos == (self.x, self.y):
            self.type = 1


class AStar:
    def __init__(self, start_node: Node, target_node: Node):
        self.start_node = start_node
        self.target_node = target_node
        self.map = []

        self._counter = itertools.count()

        self.open_heap = []

        self.open_set = set()
        self.closed_set = set()

    def create_map(self, width: int, height: int):
        self.map = [[Node(x, y) for y in range(height)] for x in range(width)]

    def heuristic(self, node: Node) -> float:
        return math.sqrt(
            (self.target_node.x - node.x) ** 2
            + (self.target_node.y - node.y) ** 2
        )

    def rebuild_way(self):
        way = []
        current_node = self.target_node
        while current_node is not None:
            way.append(current_node)
            current_node = current_node.previous_node
        way.reverse()
        return way

    def get_next_path_node(self):
        way = self.rebuild_way()
        if len(way) > 1:
            return way[1]
        return None

    def get_neighbors(self, node: Node):
        neighbors = []
        width = len(self.map)
        height = len(self.map[0]) if width else 0

        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                nx, ny = node.x + dx, node.y + dy
                if 0 <= nx < width and 0 <= ny < height:
                    candidate = self.map[nx][ny]
                    if candidate.type != 1:
                        neighbors.append(candidate)
        return neighbors

    def find_path(self):
        for column in self.map:
            for node in column:
                node.g = math.inf
                node.f = math.inf
                node.previous_node = None

        self.start_node.g = 0
        self.start_node.f = self.heuristic(self.start_node)

        self.open_heap = [(self.start_node.f, next(self._counter), self.start_node)]
        self.open_set = {self.start_node}
        self.closed_set = set()

        while self.open_heap:
            _, _, current_node = heapq.heappop(self.open_heap)

            if current_node in self.closed_set:
                continue

            self.open_set.discard(current_node)

            if current_node is self.target_node:
                return self.rebuild_way()

            self.closed_set.add(current_node)

            for neighbor in self.get_neighbors(current_node):
                if neighbor in self.closed_set:
                    continue

                step_cost = abs(current_node.x - neighbor.x) + abs(current_node.y - neighbor.y) 
                tentative_g = current_node.g + step_cost

                if tentative_g < neighbor.g:
                    neighbor.previous_node = current_node
                    neighbor.g = tentative_g
                    neighbor.h = self.heuristic(neighbor)
                    neighbor.f = neighbor.g + neighbor.h

                    heapq.heappush(
                        self.open_heap, (neighbor.f, next(self._counter), neighbor)
                    )
                    self.open_set.add(neighbor)

        return None