import pygame
import random
import config


class Food:

    def __init__(self):

        self.x = random.randint(4, config.WIDTH - 4)
        self.y = random.randint(4, config.HEIGHT - 4)
        self.radius = 3

    def draw(self, screen):

        pygame.draw.circle(
            screen,
            config.FOOD_COLOR,
            (self.x, self.y),
            self.radius
        )