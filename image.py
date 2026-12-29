
import pygame
import os

from OpenGL.GL import *

from .consts import debug


class Texture:
    """Creates a texture to be rendered"""
    def __init__(self, tex_data, size):
        self.data = tex_data
        self.width = size[0]
        self.height = size[1]

    def get_width(self):
        """get width of the texture"""
        return self.width

    def get_height(self):
        """get height of the texture"""
        return self.height


def load_texture(path: str, scale=1, flip_h=False, flip_v=False) -> Texture:
    """load texture from image"""
    img = pygame.transform.flip(pygame.image.load(path),flip_h,flip_v).convert_alpha()
    img_data = pygame.image.tostring(img, "RGBA", True)

    width, height = img.get_size()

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

    texture = Texture(
        texture_id,
        (width * scale, height * scale)
    )

    if debug:
        print(f"Texture: '{path}' loaded successfully!")

    return texture


def load_texture_frames(path: str, scale=1, flip_h=False, flip_v=False) -> list[Texture]:
    """load a list of textures from image, for animations"""
    frames = []

    if os.path.exists(path):
        imgs = sorted(os.listdir(path))

        for img_name in imgs:
            img_path = os.path.join(path, img_name)

            if os.path.isfile(img_path):
                frames.append(load_texture(img_path, scale=scale, flip_h=flip_h, flip_v=flip_v))

    return frames
