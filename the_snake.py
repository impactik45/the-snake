from collections import deque
from random import randint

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
BORDER_COLOR = (93, 216, 228)               # цвет границы ячейки
APPLE_COLOR = (255, 0, 0)                   # цвет яблока
SNAKE_COLOR = (0, 255, 0)                   # цвет змейки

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
        body_color: tuple[int, int, int] = BOARD_BACKGROUND_COLOR,
        position: tuple[int, int] = (0, 0)
    ) -> None:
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
        super().__init__(APPLE_COLOR)
        self.randomize_position()

    def randomize_position(
        self,
        occupied: deque[tuple[int, int]] | None = None
    ) -> None:
        """Перемещаем яблоко в случайную свободную клетку.
        occupied: Список или очередь занятых клеток,
        куда нельзя ставить яблоко.
        """
        if occupied is not None and len(occupied) >= GRID_WIDTH * GRID_HEIGHT:
            return

        while True:
            self.position = (
                randint(0, GRID_WIDTH - 1) * GRID_SIZE,
                randint(0, GRID_HEIGHT - 1) * GRID_SIZE,
            )

            if occupied is None or self.position not in occupied:
                break

    def draw(self, surface: pygame.Surface) -> None:
        """Рисуем яблоко на игровой поверхности."""
        rect = pygame.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(surface, self.body_color, rect)
        pygame.draw.rect(surface, BORDER_COLOR, rect, 1)


class Snake(GameObject):
    """Змейка это список координат сегментов."""

    def __init__(self) -> None:
        """Создаем змейку по центру экрана."""
        super().__init__(SNAKE_COLOR)
        self.positions: deque[tuple[int, int]]
        self.length: int
        self.direction: tuple[int, int]
        self.next_direction: tuple[int, int] | None
        self.last: tuple[int, int] | None
        self.reset(RIGHT)

    def reset(self, direction: tuple[int, int] = RIGHT) -> None:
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

    def get_head_position(self) -> tuple[int, int]:
        """Возвращаем координаты головы змейки."""
        return self.positions[0]

    def update_direction(self) -> None:
        """Если игрок выбрал направление, применяем его."""
        if self.next_direction is not None:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self) -> None:
        """Перемещение змейки на одну клетку."""
        self.update_direction()

        head = self.get_head_position()
        new_head = (
            (head[0] + self.direction[0] * GRID_SIZE) % SCREEN_WIDTH,
            (head[1] + self.direction[1] * GRID_SIZE) % SCREEN_HEIGHT,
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
    """Обрабатываем события клавиатуры и меняем направление змейки.

    Здесь же запрещаем разворот на 180 градусов: нажатие на
    противоположное направление игнорируется.
    """
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP and game_object.direction != DOWN:
                game_object.next_direction = UP
            elif (
                event.key == pygame.K_DOWN
                and game_object.direction != UP
            ):
                game_object.next_direction = DOWN
            elif (
                event.key == pygame.K_LEFT
                and game_object.direction != RIGHT
            ):
                game_object.next_direction = LEFT
            elif (
                event.key == pygame.K_RIGHT
                and game_object.direction != LEFT
            ):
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
