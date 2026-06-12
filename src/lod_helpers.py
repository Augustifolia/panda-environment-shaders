import panda3d.core as p3d
from collections.abc import Callable


def get_lod(node_path: p3d.NodePath) -> list[p3d.NodePath]:
    """Get all lod:s defined in the node path.
    Lod:s are defined by being named "lod{n}" i.e. "lod0", "lod1", "lod2", etc.
    Useful for having all lod:s for a model in the same blend file.

    Returns a list of NodePaths.
    """
    lod_list = []
    for index in range(100):
        lod = node_path.find(f"lod{index}")
        if lod.is_empty():
            break

        lod.set_pos(p3d.Vec3(0))
        lod_list.append(lod)

    return lod_list


def lod_grid(node_path: p3d.NodePath, half_width: int, lod_list: list[p3d.NodePath], falloff_func: Callable = None):
    """Generate a grid of lod nodes. Useful for terrain.
    half_width: half the width of the grid
    lod_list: list of lod nodes, used for each position in the grid
    falloff_func: function to get switch ranges for the lod:s
    """
    def falloff(x) -> int:
        return 100*x**2

    falloff_func = falloff_func if falloff_func else falloff

    for i in range(-half_width + 1, half_width):
        for j in range(-half_width + 1, half_width):
            lod = p3d.LODNode(f"{node_path.get_name()}_lod{i}_{j}")
            lod_np = p3d.NodePath(lod)
            lod_np.reparentTo(node_path)
            lod_np.set_pos(i, j, 0)

            for index, model in enumerate(lod_list):
                lod.add_switch(falloff_func(index + 1), falloff_func(index))
                model.copy_to(lod_np)
