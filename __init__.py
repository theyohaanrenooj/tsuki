
import os
import sys
import numpy as np
from OpenGL.GL import *

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

import pygame
from pygame.locals import *

# Import modules in dependency order
from .consts import *
from .scene import *
from .animator import *
from .camera import *
from .image import *
from .group import *
from .entity import *
from .renderer import BatchRenderer

# Default scene manager
scene_manager = SceneManager()


class Tsuki:
    def __init__(self, start_scene=None):
        self.pygame_init()
        self.gl_init()

        self.renderer = BatchRenderer(
            width=win_size[0],
            height=win_size[1]
        )

        if start_scene is not None:
            scene_manager.change_scene(start_scene())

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
        while True:
            dt = self.cl.tick(frame_rate) / 1000.0
            glClear(GL_COLOR_BUFFER_BIT)

            for event in pygame.event.get():
                if scene_manager.current_scene:
                    scene_manager.current_scene.events(event)

                if event.type == QUIT:
                    pygame.quit()
                    sys.exit()

            if scene_manager.current_scene:
                scene_manager.current_scene.update(dt)

                for name, group in scene_manager.current_scene.groups.items():
                    group.update(
                        renderer=self.renderer,
                        camera=scene_manager.current_scene.camera
                    )

            pygame.display.flip()
