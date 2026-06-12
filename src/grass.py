import complexpbr
from shader_tools.shader_tools import append_from_file, get_ssbo
import panda3d.core as p3d
import random
import math
from direct.showbase.ShowBase import ShowBase
base: ShowBase


def setup_grass(root_node: p3d.NodePath, chunk_size: int):
    root_node.hide(base.shadow_mask)
    root_node.hide(base.cube_mask)
    root_node.reparentTo(base.render)

    instance_count_per_chunk = 128 ** 2

    vert_body, vert_main = append_from_file("grass.vert")

    complexpbr.append_shader(root_node, vert_body_mod=vert_body, vert_main_mod=vert_main)

    chunk_size = chunk_size / 2

    side = 128
    initial_data_py = []
    step = chunk_size / side
    for i in range(side):
        for j in range(side):
            initial_data_py.append(p3d.Vec4(i * step - chunk_size / 2, j * step - chunk_size / 2, random.random(), 0))
    grass_buffer = get_ssbo("GrassDataBuffer", initial_data_py)

    root_node.set_shader_input("GrassBuffer", grass_buffer)
    grass = base.loader.loadModel("grass.bam")

    # half_width = self.num_chunks
    half_width = 5
    for i in range(-half_width + 1, half_width):
        for j in range(-half_width + 1, half_width):
            x, y = i * chunk_size, j * chunk_size
            lod = p3d.LODNode(f"{root_node.get_name()}_lod{i}_{j}")
            lod_np = p3d.NodePath(lod)
            lod_np.reparentTo(root_node)
            lod_np.set_pos(x, y, 0)

            lod.add_switch(500, 0)
            np = grass.copy_to(lod_np)
            np.set_two_sided(True)  # should be visible from both sides
            np.set_instance_count(instance_count_per_chunk)  # the number of grass blades for this node
            height = base.get_height((x, y))
            np.node().set_bounds(p3d.BoundingSphere(p3d.Vec3(0, 0, height), chunk_size / math.sqrt(2)))
            np.node().set_final(True)
            # np.show_bounds()
