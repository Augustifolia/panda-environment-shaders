"""Module for showcasing some simple geometry instanced grass."""
from __future__ import annotations

import random
import panda3d.core as p3d
from direct.showbase.ShowBase import ShowBase
import complexpbr
from panda3d.core import PNMImage

from shader_tools.shader_tools import append_from_file
from src.camera_controller import OrbitingCameraController, FirstPersonCameraController, CameraController
from src.rendering import setup_complexpbr, setup_light, disable_vsync
from src.grass import setup_grass
from src.water import Water

import p3dimgui
from shader_tools.shader_slider import ShaderInputManager

base: Base


class Base(ShowBase):
    def __init__(self, quality: int = 3, cam: CameraController = CameraController.OrbitingCameraController) -> None:
        super().__init__()
        self.accept("escape", self.userExit)
        self.set_frame_rate_meter(True)
        p3dimgui.init()
        self.ShaderInputManager = ShaderInputManager()
        self.quality = quality
        self.height_map = None
        self.camera_controller = None
        self.instance_count = 1024**2
        self.instance_count_per_chunk = 128**2
        self.num_chunks = 6
        self.chunk_size = 20
        self.num_trees = 100
        self.lod_radius = 150
        self.custom_dir = "assets/shaders/"
        self.grass_root = p3d.NodePath("grass_root")
        self.ground_root = p3d.NodePath("ground_root")
        self.tree_root = p3d.NodePath("tree_root")
        self.sky_root = p3d.NodePath("sky_root")
        self.water_root = p3d.NodePath("water_root")
        self.render.explore()
        self.water_root.place()
        self.water = Water(self.water_root, self.chunk_size, self.num_chunks)

        self.camera_mask = p3d.BitMask32.bit(0)
        self.shadow_mask = p3d.BitMask32.bit(1)
        self.cube_mask = p3d.BitMask32.bit(2)

        setup_complexpbr(self.custom_dir, do_screenspace=True, cube_mask=self.cube_mask)
        setup_light(self.shadow_mask)
        self.setup_general(cam)
        self.setup_skybox()
        setup_grass(self.grass_root, self.chunk_size)
        self.setup_ground_instanced()
        self.setup_trees()
        # self.check_height()
        self.water.setup_water()

    def setup_general(self, cam: CameraController) -> None:
        # move camera
        if cam == CameraController.OrbitingCameraController:
            base.disable_mouse()
            self.camera_controller = OrbitingCameraController(base)
        elif cam == CameraController.FirstPersonCameraController:
            base.disable_mouse()
            self.camLens.set_fov(90)
            self.camera_controller = FirstPersonCameraController(base, self.get_height)

        self.cam.node().get_lens().setNear(0.1)
        self.cam.node().set_camera_mask(self.camera_mask)

        self.height_map = self.loader.loadTexture("height.jpg")
        self.render.set_shader_input("height", self.height_map)
        self.render.set_shader_input("num_chunks", self.num_chunks)
        self.render.set_shader_input("chunk_size", self.chunk_size)
        self.render.set_shader_input("camera", self.cam)

    def get_height(self, pos) -> float:
        image = PNMImage()
        self.height_map.store(image)
        x = int(-pos[1] * image.getXSize() / (self.chunk_size * self.num_chunks) + image.getXSize()/2)
        y = int(pos[0] * image.getYSize() / (self.chunk_size * self.num_chunks) + image.getYSize()/2)
        return image.get_pixel(y, x).get_red()/255*self.chunk_size

    def cull_debug(self):
        if self.camera_controller is not None:
            self.camera_controller.disable_mouse()
            self.enableMouse()

        self.oobeCull()
        self.oobeCullFrustum.setShaderOff(1)
        self.render.set_shader_input("camera", self.oobeCullFrustum)

        lens = self.cam.node().get_lens()
        far = lens.getFar()
        lens.setFar(100)
        bounds = lens.makeBounds()
        lens.setFar(far)

        vertexes = [p3d.Vec3(*[float(pos) for pos in position.strip().split()]) for position in
                    str(bounds).split("\n")[1:-2]]

        order = [1, 2, 3, 0, 4, 5, 1, 2, 6, 7, 3, 7, 4, 5, 6]
        lines = p3d.LineSegs()
        lines.move_to(vertexes[0])

        for ord_ in order:
            lines.drawTo(vertexes[ord_])

        lines.setThickness(4)
        node = lines.create()
        np = p3d.NodePath(node)
        np.setShaderOff(10)
        np.reparentTo(self.camera)

    def setup_skybox(self):
        self.sky_root.reparentTo(self.render)
        sky = self.loader.loadModel("daytime_skybox.bam")
        sky.reparentTo(self.sky_root)
        sky.set_color(p3d.Vec4(p3d.Vec3(5.), 1))

        sky.set_scale(1)
        sky.set_pos(0, 0, -300)

    def setup_trees(self):
        self.tree_root.reparentTo(self.render)
        positions = [((random.random() - 0.5) * self.chunk_size * (self.num_chunks - 1),
                      (random.random() - 0.5) * self.chunk_size * (self.num_chunks - 1)) for _ in range(self.num_trees)]

        pos = []
        for position in positions:
            if self.get_height(position) >= 5.3:
                pos.append(position)
        self.tree_root.set_shader_input("offset", pos)

        tree = self.loader.loadModel("tree.bam")
        # tree.set_scale(0.2)
        # tree.set_color_scale(10, 10)
        tree.reparentTo(self.tree_root)
        tree.flatten_strong()
        tree.set_instance_count(self.num_trees)
        tree.node().set_bounds(p3d.OmniBoundingVolume())
        tree.node().set_final(True)

        vert_body, vert_main = append_from_file("trees.vert", {"__instance_count__": self.num_trees})

        complexpbr.append_shader(self.tree_root, vert_body_mod=vert_body, vert_main_mod=vert_main)

    def setup_trees2(self):
        self.tree_root.reparentTo(self.render)
        positions = [((random.random() - 0.5) * self.chunk_size * (self.num_chunks - 1),
                      (random.random() - 0.5) * self.chunk_size * (self.num_chunks - 1)) for _ in range(self.num_trees)]

        self.tree_root.set_shader_input("offset", positions)

        for pos in positions:
            height = self.get_height(pos)
            if height < 6.5:
                continue
            tree = self.loader.loadModel("tree.bam")
            # tree.set_scale(0.2)
            # tree.set_color_scale(10, 10)
            tree.setPos(pos[0], pos[1], 0)  # , self.get_height(pos))
            tree.set_h(tree, random.randint(0, 360))
            tree.reparentTo(self.tree_root)
            tree.flatten_strong()

        vert_body, vert_main = append_from_file("tree2.vert", {"__instance_count__": self.num_trees})

        complexpbr.append_shader(self.tree_root, vert_body_mod=vert_body, vert_main_mod=vert_main)

    def check_height(self):
        self.tree_root.reparentTo(self.render)

        r = self.chunk_size * self.num_chunks // 3
        for i in range(-r + 1, r):
            for j in range(-r + 1, r):
                tree = self.loader.loadModel("models/smiley.egg")
                tree.setPos(i, j, self.get_height((i, j)))
                tree.reparentTo(self.tree_root)

    def setup_ground_instanced(self):
        self.ground_root.reparentTo(self.render)
        self.ground_root.set_scale(self.chunk_size)

        vert_body, vert_main = append_from_file("ground.vert")

        complexpbr.append_shader(self.ground_root, vert_body_mod=vert_body, vert_main_mod=vert_main)

        ground = self.loader.loadModel("ground.bam")
        ground.reparentTo(self.ground_root)
        ground.set_instance_count((self.num_chunks-1)**2)

        ground.node().set_bounds(p3d.OmniBoundingVolume())
        ground.node().set_final(True)
        # ground.set_render_mode_wireframe(1)

        ground.setDepthOffset(1)
        # ground.set_color_scale(2)


def main(quality, cam):
    p3d.load_prc_file("options.prc")

    disable_vsync()

    if cam == CameraController.FirstPersonCameraController:
        p3d.load_prc_file_data("", "cursor-hidden #t")

    base = Base(quality, cam)

    if cam == CameraController.FirstPersonCameraController:
        wp = p3d.WindowProperties()
        wp.fullscreen = True
        wp.size = p3d.LVector2i(base.pipe.get_display_width(), base.pipe.get_display_height())
        base.win.request_properties(wp)

    # base.cull_debug()
    base.run()


if __name__ == '__main__':
    main(3, CameraController.FirstPersonCameraController)
