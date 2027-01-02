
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
from .font import *

# Default scene manager
scene_manager = SceneManager()

class Tsuki:
    """Main engine class"""
    def __init__(self, start_scene=None,screen_width=None,screen_height=None,title=None):
        if screen_width and screen_height:
            win_size[0] = screen_width
            win_size[1] = screen_height

        if title:
            win_title = title

        # init core engines
        self.pygame_init()
        self.gl_init()

        self.renderer = BatchRenderer(
            width=win_size[0],
            height=win_size[1]
        )

        # debug text
        self.debug_font = Font(None, 18)
        self.debug_enabled = False

        if start_scene is not None:
            scene_manager.change_scene(start_scene())

        self.loop()

    def pygame_init(self):
        """pygame initializing for windows and image loading"""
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
        """opengl for rendering"""
        glViewport(0, 0, win_size[0], win_size[1])
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glClearColor(0.08, 0.08, 0.10, 1.0)

    def loop(self):
        """main engine loop"""
        while True:
            dt = self.cl.tick(frame_rate) / 1000.0
            glClear(GL_COLOR_BUFFER_BIT)

            # stat reset for debugging
            self.renderer.reset_stats()

            for event in pygame.event.get():
                if scene_manager.current_scene:
                    scene_manager.current_scene.events(event)

                if event.type == QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == KEYDOWN and event.key == K_F3:
                    self.debug_enabled = not self.debug_enabled

            if scene_manager.current_scene:
                scene_manager.current_scene.update(dt)

                for group in scene_manager.current_scene.groups.values():
                    group.update(
                        dt,
                        renderer=self.renderer,
                        camera=scene_manager.current_scene.camera
                    )

                scene_manager.current_scene.draw(self.renderer)
                self.draw_debug(dt)

            pygame.display.flip()

    def get_debug_text(self, dt):
        scene = scene_manager.current_scene

        if not scene:
            return "No active scene"

        lines = []

        lines.append("========== TSUKI DEBUG ==========")
        lines.append(f"FPS: {self.cl.get_fps():.1f}")
        lines.append(f"Frame: {dt * 1000:.2f} ms")

        lines.append("")
        lines.append("[Renderer]")

        for key, value in self.renderer.stats.items():
            lines.append(f"{key.replace('_', ' ').title()}: {value}")

        lines.append("")
        lines.append("[Groups]")

        for name, group in scene.groups.items():
            lines.append(f"{name}")

            for key, value in group.stats.items():
                lines.append(f"  {key.replace('_', ' ').title()}: {value}")

        return "\n".join(lines)

    def draw_debug(self, dt):
        if not self.debug_enabled:
            return

        debug_text = self.get_debug_text(dt)

        renderer_stats = self.renderer.stats.copy()

        try:
            self.renderer.begin()
            self.debug_font.draw(
                debug_text,
                10,
                win_size[1] - 25,
                self.renderer,
                color=(100, 255, 120),
                scale=0.5,
                line_spacing=1.1
            )
            self.renderer.end()
        finally:
            self.renderer.stats = renderer_stats
