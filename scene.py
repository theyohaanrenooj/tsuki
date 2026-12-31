class SceneManager:
    """Manage all scenes of a game, accessible as "tsuki.scene_manager" by default"""
    def __init__(self):
        self.current_scene = None

    def change_scene(self, scene):
        """change to a different scene"""
        if self.current_scene:
            self.current_scene.on_exit()

        self.current_scene = scene
        self.current_scene.on_enter()

class Scene:
    """The scene object that the scene manager, manages"""
    def __init__(self):
        self.groups = {}
        self.camera = None

    def update(self,dt):
        """ update """
        pass

    def draw(self, renderer):
        """ drawing scene level content after entity groups"""
        pass

    def events(self,event):
        """ events """
        pass

    def on_enter(self):
        """ on scene enter, scene manager runs this"""
        pass

    def on_exit(self):
        """ on scene exit, scene manager runs this"""
        pass
