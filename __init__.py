import os
import sys
import numpy as np
from OpenGL.GL import *

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

import pygame
from pygame.locals import *

# Import modules in dependency order
from .consts import *
from .animator import *
from .camera import *
from .image import *
from .group import *
from .entity import *
from .renderer import BatchRenderer

# default camera
camera = Camera()

class Tsuki:

    def __init__(self):

        self.pygame_init()
        self.gl_init()

        # Create renderer after OpenGL context exists
        self.renderer = BatchRenderer(
            width=win_size[0],
            height=win_size[1]
        )

        # Import game only after renderer and GL context exist
        import importlib
        self.game = importlib.import_module("game")

        self.update_func = getattr(self.game, "update", None)
        self.events_func = getattr(self.game, "events", None)

        self.loop()

    def pygame_init(self):

        pygame.init()

        pygame.display.gl_set_attribute(
            pygame.GL_CONTEXT_MAJOR_VERSION, 3
        )
        pygame.display.gl_set_attribute(
            pygame.GL_CONTEXT_MINOR_VERSION, 3
        )
        pygame.display.gl_set_attribute(
            pygame.GL_CONTEXT_PROFILE_MASK,
            pygame.GL_CONTEXT_PROFILE_CORE
        )

        self.win = pygame.display.set_mode(
            win_size,
            pygame.OPENGL | pygame.DOUBLEBUF
        )

        pygame.display.set_caption(win_title)
        self.cl = pygame.time.Clock()

    def gl_init(self):

        glViewport(0, 0, win_size[0], win_size[1])
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glClearColor(0.08, 0.08, 0.10, 1.0)

    def loop(self):

        # sorting groups before runtime
        sorted_groups = sorted(
            groups.items(),
            key=lambda item: item[1].y
        )

        while True:

            # dt calculation
            dt = self.cl.tick(frame_rate) / 1000.0
            #print(f"FPS: {self.cl.get_fps():.1f}")

            glClear(GL_COLOR_BUFFER_BIT)

            # events
            for event in pygame.event.get():
                if self.events_func:
                    self.events_func(event)

                if event.type == QUIT:
                    pygame.quit()
                    sys.exit()

            # updating
            if self.update_func:
                self.update_func(dt)

            # rendering
            for name, group in sorted_groups:
                group.draw(renderer=self.renderer, camera=camera)

            pygame.display.flip()
