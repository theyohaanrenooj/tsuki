import pygame

from tsuki.consts import win_size

groups = {}

class Group:
    def __init__(self, name="main", y=0):
        self.y = y
        self.entities = []
        self.disabled = False

        groups[name] = self

    def add_entity(self, entity):
        self.entities.append(entity)

    def remove_entity(self, entity):
        self.entities.remove(entity)

    def draw(self, renderer, camera):

        if self.disabled:
            return

        renderer.begin()

        sorted_entities = sorted(
            self.entities,
            key=lambda entity: entity.pos[1],
            reverse=True
        )

        # camera
        if camera:
            plane = camera.plane
            scroll = camera.scroll
        else:
            plane = pygame.Rect(0,0,win_size[0],win_size[1])
            scroll = (0, 0)

        for entity in sorted_entities:

            if entity.hidden:
                continue

            # camera culling
            en_rect = pygame.Rect(entity.pos[0],entity.pos[1],entity.width,entity.height)
            if not plane.colliderect(en_rect):
                continue

            renderer.submit(
                texture=entity.img,
                x=entity.pos[0],
                y=entity.pos[1],
                width=entity.width,
                height=entity.height,
                scroll=scroll,
                alpha=1.0
            )

        renderer.end()

    def disable(self):
        self.disabled = True

    def enable(self):
        self.disabled = False

    def get_entities(self):
        return self.entities


# Default group
Group()
