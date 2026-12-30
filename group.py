import math
import pygame

from tsuki.consts import win_size

class Group:
    """Entity Grouping, used for rendering in groups"""
    def __init__(self, name="tsuki",groups=None,chunk=False,chunk_size=500,surrounding_chunks=1):

        # chunk stuff
        self.chunk = None

        self.surrounding_chunks = surrounding_chunks
        self.chunk_size = chunk_size
        self.chunks = {}
        self.loaded_chunk_entities = []

        if chunk:
            self.chunk = chunk
        else:
            self.entities = []
        self.disabled = False

        if groups is not None:
            groups[name] = self

    def add_entity(self, entity):
        """add an entity to the group"""
        if self.chunk: # adding entity to chunk if chunk exis else make
            chunk_pos = (math.floor(entity.pos[0]/self.chunk_size),math.floor(entity.pos[1]/self.chunk_size))
            if self.chunks.get(chunk_pos):
                self.chunks[chunk_pos].append(entity)
            else:
                self.chunks[chunk_pos] = [entity]
            entity.chunk_pos = chunk_pos
        else:
            self.entities.append(entity)

    def remove_entity(self, entity):
        """remove an entity from the group"""
        if self.chunk: # removingentity from chunk if chunk exis
            if self.chunks.get(entity.chunk_pos):
                chunk = self.chunks[entity.chunk_pos]
                chunk.remove(entity)

                if not chunk:
                    del self.chunks[entity.chunk_pos]

                entity.chunk_pos = None


        else: # normal remove
            self.entities.remove(entity)

    def update_entity_chunk(self,entity):
        """ updates the chunk position of an entity"""
        new_chunk_pos = (math.floor(entity.pos[0]/self.chunk_size),math.floor(entity.pos[1]/self.chunk_size))
        if entity.chunk_pos == new_chunk_pos:
            return

        old_chunk = self.chunks.get(entity.chunk_pos)
        if old_chunk:
            old_chunk.remove(entity)

            if not old_chunk:
                del self.chunks[entity.chunk_pos]

        if self.chunks.get(new_chunk_pos):
            self.chunks[new_chunk_pos].append(entity)
        else:
            self.chunks[new_chunk_pos] = [entity]
        entity.chunk_pos = new_chunk_pos

    def update(self, renderer, camera):
        """update and render the entities in the group, checks camera culling, entity death"""
        # check if group disabled
        if self.disabled:
            return

        # camera
        if camera:
            plane = camera.plane
            scroll = camera.scroll
            camera_chunk_pos = (math.floor(camera.target_pos[0]/self.chunk_size),math.floor(camera.target_pos[1]/self.chunk_size))
        else:
            plane = pygame.Rect(0,0,win_size[0],win_size[1])
            scroll = (0, 0)
            camera_chunk_pos = (0,0)

        # entities to be rendered
        sorted_entities = []

        # chunk entities or normals
        if self.chunk:
            self.loaded_chunk_entities = []
            for y in range(camera_chunk_pos[1]-self.surrounding_chunks,camera_chunk_pos[1]+self.surrounding_chunks+1):
                for x in range(camera_chunk_pos[0]-self.surrounding_chunks,camera_chunk_pos[0]+self.surrounding_chunks+1):
                    chunk_entities = self.chunks.get((x,y),[])
                    for entity in chunk_entities:
                        self.loaded_chunk_entities.append(entity)

            sorted_entities = sorted(
                self.loaded_chunk_entities,
                key=lambda entity: entity.pos[1],
                reverse=True
            )

        else:
            # y sorting
            sorted_entities = sorted(
                self.entities,
                key=lambda entity: entity.pos[1],
                reverse=True
            )

        # checking for dead entities through rendering iteration
        dead_entities = []

        # renderer beginning
        renderer.begin()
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
        if self.chunk:
            return [
                entity
                for chunk in self.chunks.values()
                for entity in chunk
            ]

        return self.entities
