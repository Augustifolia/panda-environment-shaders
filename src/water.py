from direct.showbase.DirectObject import DirectObject
from src.lod_helpers import get_lod
import complexpbr
import random
from shader_tools.shader_tools import append_from_file, enable_hardware_instancing
import panda3d.core as p3d
from direct.showbase.ShowBase import ShowBase
base: ShowBase


def generate_wave_data(
        node: p3d.NodePath,
        amplitude_modifier: float = 1.0,
        wavelength_modifier: float = 1.0,
        wave_modifier: float = 1.0,
        phase_modifier: float = 1.0,
        amp_exponent: float = 1.0,
        wind_direction: int = 1,
        wind_direction_spread: int = 30,
):

    def rotate_vec(vec: p3d.Vec3, angle: int) -> p3d.LVecBase3:
        axis = p3d.Vec3(0, 0, 1)
        # the axis vector must be unit length
        axis.normalize()
        # the angle is given in degrees
        quat = p3d.Quat()
        quat.setFromAxisAngle(angle, axis)
        rotated_vec = quat.xform(vec)
        return rotated_vec

    amplitude_list = []
    wavelength_list = []
    phase_list = []
    direction_list = []
    circular_list = []
    num_waves = 32
    length = 4
    speed = 5
    wind_direction = rotate_vec(p3d.Vec3(.6, .2, 0), wind_direction)

    for wave in range(1, num_waves):
        x = 10 / num_waves * (wave + 1)
        amp = x ** (-0.8 * amp_exponent)
        direction = rotate_vec(p3d.Vec3(wind_direction),
                               random.randint(-wind_direction_spread, wind_direction_spread))
        wave = (9.82 * 2 * 3.14 / length) ** (1 / 2) * 2 * (random.random() + 0.5) * wave_modifier
        phase = speed * 2 / length * phase_modifier
        amplitude_list.append(amp * 0.03 * amplitude_modifier)
        wavelength_list.append(wave / amp * wavelength_modifier)
        phase_list.append(phase)
        direction_list.append((direction[0], direction[1]))
        circular_list.append(False)

    node.setShaderInputs(
        amplitude=amplitude_list,
        wavelength=wavelength_list,
        phase=phase_list,
        direction=direction_list,
        circular=circular_list,
    )


class Water(DirectObject):
    def __init__(self, root: p3d.NodePath, chunk_size: int, num_chunks: int):
        super().__init__()
        self.root = root
        self.chunk_size = chunk_size
        self.num_chunks = num_chunks

        self.root.shader_inputs(
            generate_wave_data,
            dict(

                amplitude_modifier=2.81,
                wavelength_modifier=0.06,
                wave_modifier=0.79,
                phase_modifier=0.98,
                amp_exponent=1.91,
                wind_direction=1,
                wind_direction_spread=30
            ),
            dict(
                wind_direction=int,
                wind_direction_spread=int,
            )
        )

    def setup_water(self):
        self.root.hide(base.cube_mask)
        self.root.hide(base.shadow_mask)
        self.root.reparentTo(base.render)
        self.root.set_transparency(0)
        self.root.set_z(6)

        water = base.loader.loadModel("water.bam")
        lods = get_lod(water)

        vert_body, vert_main = append_from_file("water.vert")
        complexpbr.append_shader(
            self.root,
            vert_body_mod=vert_body,
            vert_main_mod=vert_main,
        )

        enable_hardware_instancing(self.root)

        instances = []
        for lod in lods:
            inst = p3d.InstancedNode("inst")
            inst.set_bounds_type(p3d.BoundingVolume.BT_best)
            inst_path = base.water_root.attach_new_node(inst)
            lod.reparentTo(inst_path)
            lod.flattenStrong()
            instances.append(inst)

        limits = [3, 15, 30, 60]
        r = self.num_chunks * 10
        for i in range(-r + 1, r):
            for j in range(-r + 1, r):
                for index, limit in enumerate(limits):
                    if p3d.Vec2(i, j).length() < limit:
                        inst = instances[index]
                        inst.instances.append(pos=(i * self.chunk_size, j * self.chunk_size, -index / 3),
                                              hpr=(0, 0, 0),
                                              scale=self.chunk_size)
                        break

        generate_wave_data(self.root,2.81, 0.06, 0.79, 0.98, 1.91, 1, 30)
        self.do_method_later(0.2, generate_wave_data, "generate_wave_data",
                             extraArgs=[self.root, 2.81, 0.06, 0.79, 0.98, 1.91, 1, 30])

        self.add_task(self.move_lod, "move_lod")

    def move_lod(self, task):
        pos = base.camera.get_pos(base.render)
        self.root.set_x(int(pos.x/self.chunk_size)*self.chunk_size)
        self.root.set_y(int(pos.y/self.chunk_size)*self.chunk_size)
        return task.cont
