import pygame

from .image import load_texture
from .group import groups


class Entity:
    def __init__(self, name="tsuki", img=None, pos=(0, 0), group="main"):
        self.name = name
        self.group = group

        # image
        if img:
            self.img = img
        else:
            self.img = load_texture("tsuki/no.png", scale=1)

        # dimensions and coords
        self.pos = list(pos)
        self.width = self.img.width
        self.height = self.img.height

        # rendering parameters
        self.hidden = False

        # creating entity
        try:
            groups[group].add_entity(self)
        except KeyError:
            print(f"Group '{group}' doesn't exist")
            print(f"Didnt create entity: {name}")
            del self

    def get_pos(self):
        return self.pos

    def get_rect(self):
        return pygame.Rect(
            self.pos[0],
            self.pos[1],
            self.width,
            self.height
        )

    def update_dimensions(self):
        self.width = self.img.width
        self.height = self.img.height

    def collide(self, entity):
        return self.get_rect().colliderect(entity.get_rect())


    def hide(self):
        self.hidden = True

    def show(self):
        self.hidden = False

    def kill(self):
        groups[self.group].remove_entity(self)
        del self
