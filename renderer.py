
import numpy as np
import ctypes

from OpenGL.GL import *


VERTEX_SHADER = """
#version 330 core

layout (location = 0) in vec2 aPos;
layout (location = 1) in vec2 aTexCoord;
layout (location = 2) in float aAlpha;

out vec2 TexCoord;
out float Alpha;

uniform mat4 projection;

void main()
{
    gl_Position = projection * vec4(aPos, 0.0, 1.0);
    TexCoord = aTexCoord;
    Alpha = aAlpha;
}
"""

FRAGMENT_SHADER = """
#version 330 core

in vec2 TexCoord;
in float Alpha;

out vec4 FragColor;

uniform sampler2D spriteTexture;
uniform vec3 tintColor;

void main()
{
    vec4 texColor = texture(spriteTexture, TexCoord);
    FragColor = vec4(texColor.rgb * tintColor, texColor.a * Alpha);
}
"""


def compile_shader(source, shader_type):
    """ignore this even im confused"""
    shader = glCreateShader(shader_type)
    glShaderSource(shader, source)
    glCompileShader(shader)

    if not glGetShaderiv(shader, GL_COMPILE_STATUS):
        error = glGetShaderInfoLog(shader).decode()
        raise RuntimeError(f"Shader compilation failed:\n{error}")

    return shader


def create_shader_program():
    """again confusing"""
    vertex = compile_shader(VERTEX_SHADER, GL_VERTEX_SHADER)
    fragment = compile_shader(FRAGMENT_SHADER, GL_FRAGMENT_SHADER)

    program = glCreateProgram()
    glAttachShader(program, vertex)
    glAttachShader(program, fragment)
    glLinkProgram(program)

    if not glGetProgramiv(program, GL_LINK_STATUS):
        error = glGetProgramInfoLog(program).decode()
        raise RuntimeError(f"Shader linking failed:\n{error}")

    glDeleteShader(vertex)
    glDeleteShader(fragment)

    return program


class BatchRenderer:
    """for rendering entities with minimal render calls, (bery fast)"""
    def __init__(self, width, height, max_sprites=100000):

        self.max_sprites = max_sprites
        self.vertices = []
        self.current_texture = None

        # Projection: pixel coordinates -> OpenGL clip coordinates.
        # Origin is bottom-left, matching your old gluOrtho2D setup.
        self.projection = np.array([
            [2.0 / width, 0, 0, -1],
            [0, 2.0 / height, 0, -1],
            [0, 0, -1, 0],
            [0, 0, 0, 1]
        ], dtype=np.float32)

        self.shader = create_shader_program()

        self.projection_loc = glGetUniformLocation(
            self.shader, "projection"
        )
        self.tint_loc = glGetUniformLocation(
            self.shader, "tintColor"
        )
        self.texture_loc = glGetUniformLocation(
            self.shader, "spriteTexture"
        )

        # Create VAO, VBO and EBO
        self.vao = glGenVertexArrays(1)
        self.vbo = glGenBuffers(1)
        self.ebo = glGenBuffers(1)

        glBindVertexArray(self.vao)

        # Allocate vertex buffer
        glBindBuffer(GL_ARRAY_BUFFER, self.vbo)
        glBufferData(
            GL_ARRAY_BUFFER,
            max_sprites * 4 * 5 * 4,
            None,
            GL_DYNAMIC_DRAW
        )

        # Each sprite has 4 vertices and 6 indices
        indices = []

        for i in range(max_sprites):
            offset = i * 4
            indices.extend([
                offset, offset + 1, offset + 2,
                offset + 2, offset + 3, offset
            ])

        indices = np.array(indices, dtype=np.uint32)

        glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, self.ebo)
        glBufferData(
            GL_ELEMENT_ARRAY_BUFFER,
            indices.nbytes,
            indices,
            GL_STATIC_DRAW
        )

        # Vertex layout:
        # x, y, u, v, alpha
        stride = 5 * 4

        glEnableVertexAttribArray(0)
        glVertexAttribPointer(
            0, 2, GL_FLOAT, GL_FALSE, stride, ctypes.c_void_p(0)
        )

        glEnableVertexAttribArray(1)
        glVertexAttribPointer(
            1, 2, GL_FLOAT, GL_FALSE, stride, ctypes.c_void_p(8)
        )

        glEnableVertexAttribArray(2)
        glVertexAttribPointer(
            2, 1, GL_FLOAT, GL_FALSE, stride, ctypes.c_void_p(16)
        )

        glBindVertexArray(0)

        # debugging tools
        self.stats = {
            "draw_calls": 0,
            "rendered_sprites": 0,
            "texture_switches": 0,
            "color_switches": 0
        }

    def begin(self):
        """ starts the renderer """
        self.vertices = []
        self.current_texture = None
        self.current_color = None

    def submit(self, texture, x, y, width, height, scroll=(0, 0), alpha=1.0, color=(1,1,1)):
        """ submit a texture for rendering"""

        # Flush when the texture changes, preserving sprite order.
        if self.vertices:
            if self.current_texture != texture.data: # debug metrics
                self.stats["texture_switches"] += 1

            if self.current_color != color: # debug metrics
                self.stats["color_switches"] += 1

            if (
                self.current_texture != texture.data
                or self.current_color != color
            ):
                self.flush()

        self.current_texture = texture.data
        self.current_color = color



        x -= scroll[0]
        y -= scroll[1]

        # Apply render scale to sprite dimensions.
        from .consts import render_scale

        width *= render_scale
        height *= render_scale

        u0, u1 = texture.u
        v0, v1 = texture.v

        self.vertices.extend([
            x,          y,          u0, v0, alpha,
            x + width,  y,          u1, v0, alpha,
            x + width,  y + height, u1, v1, alpha,
            x,          y + height, u0, v1, alpha
        ])

        # Flush if the batch is full.
        if len(self.vertices) >= self.max_sprites * 4 * 5:
            self.flush()

    def flush(self):
        """ stops rendering ops """
        if not self.vertices:
            return

        vertex_data = np.array(self.vertices, dtype=np.float32)

        glUseProgram(self.shader)

        # Upload projection matrix
        glUniformMatrix4fv(
            self.projection_loc,
            1,
            GL_TRUE,
            self.projection
        )

        glUniform1i(self.texture_loc, 0)

        color = self.current_color or (1.0, 1.0, 1.0)
        glUniform3f(self.tint_loc, *color)

        glActiveTexture(GL_TEXTURE0)
        glBindTexture(GL_TEXTURE_2D, self.current_texture)

        glBindVertexArray(self.vao)

        glBindBuffer(GL_ARRAY_BUFFER, self.vbo)
        glBufferSubData(
            GL_ARRAY_BUFFER,
            0,
            vertex_data.nbytes,
            vertex_data
        )

        sprite_count = len(self.vertices) // 20

        # debug stats
        self.stats["draw_calls"] += 1
        self.stats["rendered_sprites"] += sprite_count

        glDrawElements(
            GL_TRIANGLES,
            sprite_count * 6,
            GL_UNSIGNED_INT,
            None
        )

        glBindVertexArray(0)

        self.vertices = []
        self.current_texture = None

    def end(self):
        """ stop the renderer"""
        self.flush()

    def reset_stats(self):
        """Reset statistics at the beginning of each frame."""
        for key in self.stats:
            self.stats[key] = 0
