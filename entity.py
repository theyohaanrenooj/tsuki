import pygame

from .image import load_texture

class Entity:
    """Entity class for everything in game"""
    def __init__(self, name="tsuki", img=None, color=(255,255,255) , pos=(0, 0), group=None):

        # life and death
        self.name = name
        self.group = group
        self.alive = True
        self.update_mode = "loaded"

        # image
        if img:
            self.img = img
        else:
            self.img = load_texture("tsuki/no.png", scale=1)

        # dimensions and coords
        self._pos = list(pos)
        self.chunk_pos = None
        self.width = self.img.width
        self.height = self.img.height

        # rendering parameters
        self.hidden = False
        self.color = color

        if group:
            group.add_entity(self)
        else:
            print("Group not found")


    def update(self,dt):
        """entity updates"""

    @property
    def pos(self):
        """get entity position"""
        return self._pos

    def set_pos(self,x,y):
        """set position of player"""
        self._pos = [x,y]

        if self.group and self.group.chunk:
            self.group.update_entity_chunk(self)

    def move_by(self,x,y):
        self._pos[0] += x
        self._pos[1] += y

        self.set_pos(self._pos[0],self._pos[1])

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
        if self.alive:
            self.width = self.img.width
            self.height = self.img.height

    def collide(self, entity):
        """checks basic AABB collision between two entities"""
        if not self.alive or not entity.alive:
            return False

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
