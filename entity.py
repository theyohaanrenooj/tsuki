import pygame

from .image import load_texture

class Entity:
    """Entity class for everything in game"""
    def __init__(self, name="tsuki", img=None, pos=(0, 0), group=None):
        self.name = name
        self.group = group
        self.alive = True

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

        if group:
            group.add_entity(self)
        else:
            print("Group not found")

    def get_pos(self):
        """get entity position"""
        return self.pos

    def get_rect(self):
        """get entity collider"""
        return pygame.Rect(
            self.pos[0],
            self.pos[1],
            self.width,
            self.height
        )

    def update_dimensions(self):
        """updates the dimensions of the entity, make it chonky heheheh"""
        self.width = self.img.width
        self.height = self.img.height

    def collide(self, entity):
        """checks basic AABB collision between two entities"""
        return self.get_rect().colliderect(entity.get_rect())

    def hide(self):
        """hide"""
        self.hidden = True

    def show(self):
        """show yourself"""
        self.hidden = False

    def kill(self):
        """kill the entity off"""
        self.alive = False
