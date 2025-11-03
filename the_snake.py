import sys
from random import choice, randint

import pygame as pg

# Константы для размеров поля и сетки:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE
X_SCREEN_CENTER = SCREEN_WIDTH // 2
Y_SCREEN_CENTER = SCREEN_HEIGHT // 2
SCREEN_CENTER = (X_SCREEN_CENTER), (Y_SCREEN_CENTER)
START_X = GRID_WIDTH // 2 * GRID_SIZE
START_Y = GRID_HEIGHT // 2 * GRID_SIZE

# Направления движения:
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Цвета поля и объектов, скорость игры:
BOARD_BACKGROUND_COLOR = (0, 0, 0)
BORDER_COLOR = (93, 216, 228)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)
SPEED = 10

# Настройка игрового окна:
screen = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)

# Заголовок окна игрового поля:
pg.display.set_caption('Змейка')

# Настройка времени:
clock = pg.time.Clock()


class GameObject:
    """Содержит базовые атрибуты всех объектов."""

    def __init__(
        self, position=(SCREEN_CENTER), body_color=None
    ):
        self.position = position
        self.body_color = body_color

    def draw(self):
        """
        Функция отрисовки объектов.

        Переопределяется в дочерних классах.
        """

    def draw_cell(self, get_position=None):
        """Отрисовывает объект на игровой поверхности."""
        if get_position is None:
            get_position = self.position
        rect = pg.Rect(get_position, (GRID_SIZE, GRID_SIZE))
        pg.draw.rect(screen, self.body_color, rect)
        pg.draw.rect(screen, BORDER_COLOR, rect, 1)


class Apple(GameObject):
    """Описывает логику работы яблока."""

    def __init__(self, body_color=APPLE_COLOR, occupied_positions=None):
        super().__init__(body_color=body_color)
        self.occupied_positions = occupied_positions or []
        self.randomize_position()

    def draw(self):
        """Отрисовывает яблоко на игровой поверхности."""
        self.draw_cell()

    def randomize_position(self, occupied_positions=None):
        """Устанавливает случайное положение яблока на поле."""
        self.occupied_positions = occupied_positions or []
        while True:
            axis_x = randint(0, GRID_WIDTH - 1)
            axis_y = randint(0, GRID_HEIGHT - 1)
            self.position = (axis_x * GRID_SIZE, axis_y * GRID_SIZE)
            if self.position not in self.occupied_positions:
                break


class Snake(GameObject):
    """Описывает логику работы змейки."""

    def __init__(self, body_color=SNAKE_COLOR, position=(START_X, START_Y)):
        super().__init__(position=position, body_color=body_color)
        self.length = 1
        self.positions = [self.position]
        self.direction = RIGHT
        self.next_direction = None
        self.last = None

    def draw(self):
        """Отрисовывает змейку на игровой поверхности."""
        for position in self.positions[:-1]:
            self.draw_cell(position)
        self.draw_cell(self.get_head_position())
        if self.last:
            last_rect = pg.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pg.draw.rect(screen, BOARD_BACKGROUND_COLOR, last_rect)

    def get_head_position(self):
        """Возвращает позицию головы змейки."""
        return self.positions[0]

    def update_direction(self):
        """Обновляет направление движения змейки (есть в прекоде)."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self):
        """
        Обновляет позицию змейки.

        Определяет направление движения змейки
        и добавляет голову в начало списка.
        Удаляет последний элемент, если длина змейки не увеличилась.
        """
        dx, dy = self.direction
        head_x, head_y = self.get_head_position()
        new_head_x = (head_x + dx * GRID_SIZE) % SCREEN_WIDTH
        new_head_y = (head_y + dy * GRID_SIZE) % SCREEN_HEIGHT
        new_head = (new_head_x, new_head_y)
        self.positions.insert(0, new_head)
        self.last = (self.positions.pop() if
                     len(self.positions) > self.length else None)

    def reset(self):
        """Сбрасывает змейку в начальное состояние."""
        self.length = 1
        self.positions = [SCREEN_CENTER]
        self.direction = choice([UP, DOWN, LEFT, RIGHT])
        self.next_direction = None


def handle_keys(game_object):
    """
    Обрабатывает нажатия клавиш.

    Изменяет направление движения змейки.

            Параметры:
                    game_object (Any) : управляемый объект
    """
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            sys.exit()
        elif event.type == pg.KEYDOWN:
            if event.key == pg.K_UP and game_object.direction != DOWN:
                game_object.next_direction = UP
            elif event.key == pg.K_DOWN and game_object.direction != UP:
                game_object.next_direction = DOWN
            elif event.key == pg.K_LEFT and game_object.direction != RIGHT:
                game_object.next_direction = LEFT
            elif event.key == pg.K_RIGHT and game_object.direction != LEFT:
                game_object.next_direction = RIGHT


def main():
    """Описывает логику игры."""
    pg.init()
    snake = Snake()
    apple = Apple(occupied_positions=snake.positions)
    speed_up = SPEED

    while True:
        clock.tick(speed_up)
        handle_keys(snake)
        snake.update_direction()
        apple.draw()
        snake.draw()
        snake.move()
        if snake.get_head_position() == apple.position:
            snake.length += 1
            apple.randomize_position(snake.positions)
            speed_up += 1
        elif snake.get_head_position() in snake.positions[4:]:
            snake.reset()
        pg.display.update()


if __name__ == '__main__':
    main()
