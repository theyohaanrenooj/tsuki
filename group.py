import pygame, os
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *

from .image import load_texture, draw_texture
from .consts import debug
from .entity import Entity

groups = {}

class Group:
    def __init__(self,name="main", y=0):
        self.y = y
        self.entities = []
        self.disabled = False

        groups[name] = self

    def add_entity(self,entity):
        self.entities.append(entity)



    def draw(self,camera=None) -> None:

        # if the group is disabled, dont have to go through the entity list, saving performance
        if not self.disabled:

            # rendering group
            glEnable(GL_BLEND)
            glBlendFunc(GL_SRC_ALPHA, GL_ONE)  # for bloom

            if self.entities and camera:
                for entity in self.entities:
                        if entity.hidden:
                            continue
                        rect = pygame.Rect(
                            entity.pos[0],
                            entity.pos[1],
                            entity.width,
                            entity.height
                        )

                        if camera.plane.colliderect(rect):
                            draw_texture(
                                entity.img,            # texture
                                entity.pos[0],         # x
                                entity.pos[1],         # y
                                entity.width,          # w
                                entity.height,         # h
                                camera.scroll,         # alpha
                                1.0
                            )

            else: # if camera not given , draw normal without checking for camera plane collision
                os.system("clear")
                print("no camera given")

    def disable(self):
        self.disabled = True

    def enable(self):
        self.disabled = False

    def get_entities(self) -> list[Entity]:
        return self.entities


# creating main group
Group(name="main")
