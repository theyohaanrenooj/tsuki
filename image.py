
import pygame
import os

from OpenGL.GL import *

from .consts import debug


class Texture:
    """Creates a texture to be rendered"""
    def __init__(self, tex_data, size, u=(0.0, 1.0), v=(0.0, 1.0)):
        self.data = tex_data

        self.width = size[0]
        self.height = size[1]

        self.u = u
        self.v = v

    def get_width(self):
        """get width of the texture"""
        return self.width

    def get_height(self):
        """get height of the texture"""
        return self.height

class _AtlasPage:
    """A single texture atlas page."""

    def __init__(self, size, padding=1):
        self.size = size
        self.padding = padding

        self.cursor_x = 0
        self.cursor_y = 0
        self.row_height = 0

        self.texture_id = glGenTextures(1)

        glBindTexture(GL_TEXTURE_2D, self.texture_id)

        glTexImage2D(
            GL_TEXTURE_2D,
            0,
            GL_RGBA,
            size,
            size,
            0,
            GL_RGBA,
            GL_UNSIGNED_BYTE,
            None
        )

        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST)

        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE)

    def allocate(self, width, height):
        """Find space for an image and return its position."""

        padding = self.padding

        allocated_width = width + padding * 2
        allocated_height = height + padding * 2

        if allocated_width > self.size or allocated_height > self.size:
            return None

        # Start a new row if the current one is full.
        if self.cursor_x + allocated_width > self.size:
            self.cursor_x = 0
            self.cursor_y += self.row_height
            self.row_height = 0

        # The page is full.
        if self.cursor_y + allocated_height > self.size:
            return None

        x = self.cursor_x + padding
        y = self.cursor_y + padding

        self.cursor_x += allocated_width
        self.row_height = max(self.row_height, allocated_height)

        return x, y

class _TextureAtlasManager:
    """Manages texture atlas pages internally."""

    def __init__(self, page_size=2048):
        self.page_size = page_size
        self.pages = []

    def _create_page(self):
        page = _AtlasPage(self.page_size)
        self.pages.append(page)
        return page

    def add(self, img, width, height):
        """Add an image to an atlas and return its texture information."""

        if width + 2 > self.page_size or height + 2 > self.page_size:
            return None

        if not self.pages:
            self._create_page()

        page = self.pages[-1]
        position = page.allocate(width, height)

        if position is None:
            page = self._create_page()
            position = page.allocate(width, height)

            if position is None:
                raise RuntimeError(
                    f"Failed to allocate texture of size {width}x{height} "
                    f"on a new atlas page."
                )

        x, y = position
        padding = page.padding

        # Create a padded surface.
        padded = pygame.Surface(
            (width + padding * 2, height + padding * 2),
            pygame.SRCALPHA,
            32
        )

        # Main image.
        padded.blit(img, (padding, padding))

        # Top and bottom edges.
        padded.blit(img, (padding, 0), (0, 0, width, padding))
        padded.blit(
            img,
            (padding, height + padding),
            (0, height - padding, width, padding)
        )

        # Left and right edges.
        padded.blit(img, (0, padding), (0, 0, padding, height))
        padded.blit(
            img,
            (width + padding, padding),
            (width - padding, 0, padding, height)
        )

        # Four corners.
        padded.blit(img, (0, 0), (0, 0, padding, padding))
        padded.blit(
            img,
            (width + padding, 0),
            (width - padding, 0, padding, padding)
        )
        padded.blit(
            img,
            (0, height + padding),
            (0, height - padding, padding, padding)
        )
        padded.blit(
            img,
            (width + padding, height + padding),
            (width - padding, height - padding, padding, padding)
        )

        padded_data = pygame.image.tostring(padded, "RGBA", True)

        glBindTexture(GL_TEXTURE_2D, page.texture_id)

        glTexSubImage2D(
            GL_TEXTURE_2D,
            0,
            x - padding,
            y - padding,
            width + padding * 2,
            height + padding * 2,
            GL_RGBA,
            GL_UNSIGNED_BYTE,
            padded_data
        )

        u = (
            (x + 0.5) / self.page_size,
            (x + width - 0.5) / self.page_size
        )

        v = (
            (y + 0.5) / self.page_size,
            (y + height - 0.5) / self.page_size
        )

        return page.texture_id, u, v

_atlas_manager = _TextureAtlasManager()

def load_texture(path: str, scale=1, flip_h=False, flip_v=False) -> Texture:
    """Load an image and automatically store it in a texture atlas."""

    img = pygame.transform.flip(
        pygame.image.load(path),
        flip_h,
        flip_v
    ).convert_alpha()

    img_data = pygame.image.tostring(img, "RGBA", True)

    width, height = img.get_size()

    # Try adding the image to an atlas.
    atlas_result = _atlas_manager.add(img, width, height)

    if atlas_result is not None:
        texture_id, u, v = atlas_result

    else:
        # Oversized images get their own standalone OpenGL texture.
        texture_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, texture_id)

        glTexImage2D(
            GL_TEXTURE_2D,
            0,
            GL_RGBA,
            width,
            height,
            0,
            GL_RGBA,
            GL_UNSIGNED_BYTE,
            img_data
        )

        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST)

        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE)

        u = (0.0, 1.0)
        v = (0.0, 1.0)

    texture = Texture(
        texture_id,
        (width * scale, height * scale),
        u,
        v
    )

    if debug:
        print(f"Texture: '{path}' loaded successfully!")

    return texture


def load_texture_frames(path: str, scale=1, flip_h=False, flip_v=False) -> list[Texture]:
    """load a list of textures from images in a folder, for animations"""
    frames = []

    if os.path.exists(path):
        imgs = sorted(os.listdir(path))

        for img_name in imgs:
            img_path = os.path.join(path, img_name)

            if os.path.isfile(img_path):
                frames.append(load_texture(img_path, scale=scale, flip_h=flip_h, flip_v=flip_v))

    return frames
