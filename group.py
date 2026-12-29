import pygame

from tsuki.consts import win_size

class Group:
    """Entity Grouping, used for rendering in groups"""
    def __init__(self, name="tsuki",groups=None):
        self.entities = []
        self.disabled = False

        if groups is not None:
            groups[name] = self

    def add_entity(self, entity):
        """add an entity to the group"""
        self.entities.append(entity)

    def remove_entity(self, entity):
        """remove an entity from the group"""
        self.entities.remove(entity)

    def update(self, renderer, camera):
        """update and render the entities in the group, checks camera culling, entity death"""
        # check if group disabled
        if self.disabled:
            return

        # y sorting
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

        # checking for dead entities through rendering iteration
        dead_entities = []

        # renderer beginning
        renderer.begin()
        sorted_entities = self.entities
        for entity in sorted_entities:

            # checking if entity is dead
            if not entity.alive:
                dead_entities.append(entity)
                continue

            # checking if entity is hidden to not render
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

        # kicking off dead entities
        for entity in dead_entities:
            self.remove_entity(entity)

    def disable(self):
        """disable group to not be used"""
        self.disabled = True

    def enable(self):
        """enable group to be used"""
        self.disabled = False

    def get_entities(self):
        """get all the entities in the group"""
        return self.entities
