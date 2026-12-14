from collections import deque
from random import randint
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


class GameObject:
    """Базовый класс, от которого наследуются все игровые объекты."""

    def __init__(
        self,
        body_color: Tuple[int, int, int] = (0, 0, 0),
        position: Tuple[int, int] = (0, 0)
    ):
        """Создаем игровой объект с заданным цветом и позицией."""
        self.body_color = body_color
        self.position = position

    def draw(self, surface: pygame.Surface) -> None:
        """Пустой шаблон переопределяется в наследниках."""
        raise NotImplementedError(
            'Метод draw() должен быть реализован в дочернем классе.'
        )


class Apple(GameObject):
    """Яблоко это объект одной клетки."""

    def __init__(self) -> None:
        """Создаем яблоко и помещаем в случайную клетку поля."""
        super().__init__(APPLE_COLOR, self.random_position())

    @staticmethod
    def random_position() -> Tuple[int, int]:
        """Возвращаем случайные координаты."""
        x = randint(0, GRID_WIDTH - 1) * GRID_SIZE
        y = randint(0, GRID_HEIGHT - 1) * GRID_SIZE
        return x, y

    def randomize_position(
        self,
        occupied: Deque[Tuple[int, int]] | None = None
    ) -> None:
        """Перемещаем яблоко в свободную клетку."""
        if occupied is not None and len(occupied) >= GRID_WIDTH * GRID_HEIGHT:
            return

        while True:
            new_position = self.random_position()
            if occupied is None or new_position not in occupied:
                self.position = new_position
                break

    def draw(self, surface: pygame.Surface) -> None:
        """Рисуем яблоко на игровой поверхности."""
        rect = pygame.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(surface, self.body_color, rect)
        pygame.draw.rect(surface, BORDER_COLOR, rect, 1)


class Snake(GameObject):
    """Змейка это список координат сегментов."""

    positions: Deque[Tuple[int, int]]
    length: int
    direction: Tuple[int, int]
    next_direction: Tuple[int, int] | None
    last: Tuple[int, int] | None

    def __init__(self) -> None:
        """Создаем змейку по центру экрана."""
        start_pos = (
            (GRID_WIDTH // 2) * GRID_SIZE,
            (GRID_HEIGHT // 2) * GRID_SIZE,
        )
        super().__init__(SNAKE_COLOR, start_pos)
        self.reset(RIGHT)

    def reset(self, direction: Tuple[int, int] = RIGHT) -> None:
        """Сбрасываем змейку в начальное состояние."""
        start_pos = (
            (GRID_WIDTH // 2) * GRID_SIZE,
            (GRID_HEIGHT // 2) * GRID_SIZE,
        )
        self.position = start_pos
        self.positions = deque([start_pos])
        self.length = 1
        self.direction = direction
        self.next_direction = None
        self.last = None

    def get_head_position(self) -> Tuple[int, int]:
        """Возвращаем координаты головы змейки."""
        return self.positions[0]

    def update_direction(self) -> None:
        """Если игрок выбрал направление, меняем его."""
        if self.next_direction is not None:
            opposite = {UP: DOWN, DOWN: UP, LEFT: RIGHT, RIGHT: LEFT}
            if self.next_direction != opposite[self.direction]:
                self.direction = self.next_direction
            self.next_direction = None

    def move(self) -> None:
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

    def draw(self, surface: pygame.Surface) -> None:
        """Отрисовываем сегменты змейки."""
        for position in self.positions:
            rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(surface, self.body_color, rect)
            pygame.draw.rect(surface, BORDER_COLOR, rect, 1)


def handle_keys(game_object: Snake) -> None:
    """Обрабатываем события клавиатуры и меняем направление змейки."""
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


def main() -> None:
    """Инициализируем игру и запускаем основной игровой цикл."""
    snake = Snake()
    apple = Apple()

    apple.randomize_position(occupied=snake.positions)

    while True:
        clock.tick(SPEED)

        handle_keys(snake)

        snake.move()

        if snake.get_head_position() == apple.position:
            snake.length += 1
            apple.randomize_position(occupied=snake.positions)

        if len(snake.positions) > 1:
            if snake.get_head_position() in list(snake.positions)[1:]:
                snake.reset()
                apple.randomize_position(occupied=snake.positions)

        screen.fill(BOARD_BACKGROUND_COLOR)
        apple.draw(screen)
        snake.draw(screen)

        pygame.display.update()


if __name__ == '__main__':
    main()
