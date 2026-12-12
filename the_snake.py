from collections import deque
from random import choice, randint
from typing import Deque, Tuple

import pygame


#  Константы для размеров поля и сетки:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

#  Направления движения:
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

#  Цвета
BOARD_BACKGROUND_COLOR = (0, 0, 0)          # цвет фона
BORDER_COLOR = (93, 216, 228)              # цвет границы ячейки
APPLE_COLOR = (255, 0, 0)                  # цвет яблока
SNAKE_COLOR = (0, 255, 0)                  # цвет змейки

#  Скорость движения змейки:
SPEED = 5

#  Настройка игрового окна:
pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption('Змейка')

#  Настройка времени:
clock = pygame.time.Clock()

#  Тут опишите все классы игры.


class GameObject:
    """Базовый класс, от которого наследуются все игровые объекты."""

    def __init__(self):
        """Создают игровой объект с пустыми позицией и цветом."""
        self.position = None
        self.body_color = None

    def draw(self, surface: pygame.Surface):
        """Пустой шаблон переопределяется в наследниках."""
        pass


class Apple(GameObject):
    """Яблоко это объект одной клетки."""

    def __init__(self):
        """Создают яблоко и помещают его в случайную клетку поля."""
        super().__init__()
        self.body_color = APPLE_COLOR
        self.position = (0, 0)
        self.randomize_position()

    def randomize_position(self,
                           occupied: Deque[Tuple[int, int]] | None = None):
        """Яблоко появится в свободной клетке поля."""
        while True:
            x = randint(0, GRID_WIDTH - 1) * GRID_SIZE
            y = randint(0, GRID_HEIGHT - 1) * GRID_SIZE
            if occupied is None or (x, y) not in occupied:
                self.position = (x, y)
                break

    def draw(self, surface: pygame.Surface):
        """Рисуют яблоко на игровой поверхности."""
        rect = pygame.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(surface, self.body_color, rect)
        pygame.draw.rect(surface, BORDER_COLOR, rect, 1)


class Snake(GameObject):
    """Змейка это список координат сегментов."""

    def __init__(self):
        # начальная позиция это центр экрана
        start_pos = (
            (GRID_WIDTH // 2) * GRID_SIZE,
            (GRID_HEIGHT // 2) * GRID_SIZE,
        )
        super().__init__()
        self.position = start_pos
        self.body_color = SNAKE_COLOR
        self.positions: Deque[Tuple[int, int]] = deque([start_pos])
        self.length = 1
        self.direction = RIGHT          # начальное направление
        self.next_direction = None
        self.last: Tuple[int, int] | None = None

    def get_head_position(self) -> Tuple[int, int]:
        """Возвращает координаты головы змейки."""
        return self.positions[0]

    def update_direction(self):
        """Если игрок выбрал допустимое направление, меняем его."""
        if self.next_direction:
            # не разрешаем поворот на 180°
            opposite = {UP: DOWN, DOWN: UP, LEFT: RIGHT, RIGHT: LEFT}
            if self.next_direction != opposite[self.direction]:
                self.direction = self.next_direction
            self.next_direction = None

    def move(self):
        """Перемещение змейки на одну клетку."""
        self.update_direction()
        dx, dy = self.direction
        head_x, head_y = self.get_head_position()
        new_head = (
            (head_x + dx * GRID_SIZE) % SCREEN_WIDTH,
            (head_y + dy * GRID_SIZE) % SCREEN_HEIGHT,
        )
        self.last = self.positions[-1] if self.positions else None
        self.positions.appendleft(new_head)
        if len(self.positions) > self.length:
            self.positions.pop()
        self.position = new_head

    def draw(self, surface: pygame.Surface):
        """Отрисовываем сегменты и стираем «следы»."""
        # стираем последний сегмент
        if self.last:
            rect = pygame.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(surface, BOARD_BACKGROUND_COLOR, rect)
        # отрисовка тела
        for position in self.positions:
            rect = pygame.Rect(*position, GRID_SIZE, GRID_SIZE)
            pygame.draw.rect(surface, self.body_color, rect)
            pygame.draw.rect(surface, BORDER_COLOR, rect, 1)
        # отрисовка головы
        head_rect = pygame.Rect(self.positions[0], (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(surface, self.body_color, head_rect)
        pygame.draw.rect(surface, BORDER_COLOR, head_rect, 1)

    def reset(self):
        """Сбрасываем змейку в начальное состояние."""
        start_pos = (
            (GRID_WIDTH // 2) * GRID_SIZE,
            (GRID_HEIGHT // 2) * GRID_SIZE,
        )
        self.positions = deque([start_pos])
        self.position = start_pos
        self.length = 1
        self.direction = choice([UP, DOWN, LEFT, RIGHT])
        self.next_direction = None
        self.last = None


#  Функция обработки действий пользователя

def handle_keys(game_object: Snake):
    """Обрабатывают события клавиатуры и меняют направление змейки."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit

        elif event.type == pygame.KEYDOWN:
            current = game_object.direction
            pending = game_object.next_direction
            active = pending if pending is not None else current

            if event.key == pygame.K_UP and active != DOWN:
                game_object.next_direction = UP
            elif event.key == pygame.K_DOWN and active != UP:
                game_object.next_direction = DOWN
            elif event.key == pygame.K_LEFT and active != RIGHT:
                game_object.next_direction = LEFT
            elif event.key == pygame.K_RIGHT and active != LEFT:
                game_object.next_direction = RIGHT


#  Основной цикл
def main():
    """Инициализируют игру и запускают основной игровой цикл."""
    snake = Snake()
    apple = Apple()

    while True:
        clock.tick(SPEED)

        handle_keys(snake)

        snake.move()

        if snake.get_head_position() == apple.position:
            snake.length += 1
            apple.randomize_position(occupied=snake.positions)

        if snake.get_head_position() in list(snake.positions)[1:]:
            snake.reset()
            apple.randomize_position()

        screen.fill(BOARD_BACKGROUND_COLOR)
        apple.draw(screen)
        snake.draw(screen)

        pygame.display.update()


if __name__ == '__main__':
    main()
