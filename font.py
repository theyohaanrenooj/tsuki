import pygame

from .consts import render_scale
from .image import _atlas_manager, Texture

class Glyph:
    """object type for text"""
    def __init__(self, texture, width, height, advance, bearing_x, bearing_y):
        self.texture = texture
        self.width = width
        self.height = height
        self.advance = advance
        self.bearing_x = bearing_x
        self.bearing_y = bearing_y

class Font:
    """Font object for font loading and text rendering"""
    def __init__(self, path, size):
        if not pygame.font.get_init():
            pygame.font.init()

        self.font = pygame.font.Font(path, size)
        self.size = size
        self.glyphs = {}

    def _load_glyph(self, char):
        if char in self.glyphs:
            return self.glyphs[char]

        metrics = self.font.metrics(char)[0]
        if metrics is None:
            return None

        # pos val (just min_x)
        min_x, _max_x, _min_y, _max_y, advance = metrics

        # char surface to render
        surface = self.font.render(
            char,
            False,
            (255, 255, 255)
        )

        # width and height of glyph
        width, height = surface.get_size()

        # yes
        atlas_result = _atlas_manager.add(
            surface,
            width,
            height
        )

        if atlas_result is None:
            raise RuntimeError(f"Could not allocate glyph '{char}' in texture atlas")

        texture_id, u, v = atlas_result

        texture = Texture(
            texture_id,
            (width, height),
            u,
            v
        )

        glyph = Glyph(
            texture=texture,
            width=width,
            height=height,
            advance=advance,
            bearing_x=min_x,
            bearing_y=self.font.get_ascent()
        )

        self.glyphs[char] = glyph

        return glyph

    def draw(
        self, text, x, y, renderer,
        color=(255, 255, 255),
        scale=1.0,
        camera=None,
        line_spacing=1.0,
        align="left"
    ):
        # camera setup
        if camera:
            scroll = camera.scroll
        else:
            scroll = (0, 0)

        # color of ze text
        tint = tuple(component / 255 for component in color)

        line_height = (
            self.font.get_linesize()
            * render_scale
            * scale
            * line_spacing
        )

        lines = text.split("\n")

        # Calculate the width of every line
        line_widths = []

        for line in lines:
            width = 0

            for char in line:
                glyph = self._load_glyph(char)

                if glyph:
                    width += glyph.advance

            line_widths.append(width)

        cursor_y = y

        # Render each line
        for line_index, line in enumerate(lines):
            line_width = line_widths[line_index]

            if align == "left":
                line_x = x
            elif align == "center":
                line_x = x - (line_width * render_scale * scale) / 2
            elif align == "right":
                line_x = x - line_width * render_scale * scale
            else:
                raise ValueError(f"Unknown text alignment: {align}")

            cursor_x = line_x

            for char in line:
                glyph = self._load_glyph(char)

                if glyph is None:
                    continue

                draw_x = (
                    line_x
                    + (cursor_x - line_x + glyph.bearing_x)
                    * render_scale
                    * scale
                )

                # draw ze text
                renderer.submit(
                    texture=glyph.texture,
                    x=draw_x,
                    y=cursor_y,
                    width=glyph.width * scale,
                    height=glyph.height * scale,
                    scroll=scroll,
                    color=tint
                )

                cursor_x += glyph.advance

            cursor_y -= line_height
