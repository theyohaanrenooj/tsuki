class SceneManager:
    def __init__(self):
        self.current_scene = None

    def change_scene(self, scene):
        if self.current_scene:
            self.current_scene.on_exit()

        self.current_scene = scene
        self.current_scene.on_enter()

class Scene:
    def __init__(self):
        self.groups = {}
        self.camera = None

    def update(self,dt):
        pass

    def events(self,event):
        pass

    def on_enter(self):
        pass

    def on_exit(self):
        pass
