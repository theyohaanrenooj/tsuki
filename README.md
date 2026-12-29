# TSUKI

a non gui, game engine based on top of opengl for rendering and [pygame](https://www.pygame.org/news) for event and window handling.

## Features

- Entity System
- Texture loader
- Camera system
- Entity group renderer
- Animation Manager
- Scene Based lifecycle

## Basic Example

```python

import tsuki

class Game(tsuki.Scene):
    def __init__(self):
        super().__init__()

    def update(self,dt):
        pass

    def events(self,event):
        pass

game = tsuki.Tsuki(Game,screen_width=800,screen_height=600,title="Hellooo")

```

## DOCUMENTATION

Can be found as a html file in tsuki_docs folder!
