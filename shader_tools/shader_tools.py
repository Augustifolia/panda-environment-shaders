from typing import Any
from array import array
import panda3d.core as p3d


def append_from_file(file: str, replace: dict[str, Any] = None) -> tuple[str, str]:
    """Read a shader file and prepare it for use with "append_shader" from complexpbr.
    The main function from the file will be extracted and returned as the main contribution.
    Everything before the main function will be put in the body. Do not write any code after the main function.
    """

    with open(f"assets/shaders/custom/{file}", "r") as f:
        string = f.read()

    if replace is not None:
        for key, value in replace.items():
            string = string.replace(key, str(value))

    string = string.rstrip()
    string = string.removesuffix("}")

    body, main = string.split("main()")

    body = body.rstrip()
    body = body.removesuffix("void")

    main = main.lstrip("\n {")

    return body, main


def get_ssbo(name: str, data: list[p3d.Vec4]) -> p3d.ShaderBuffer:
    """Initiate a SSBO (Compute Buffer) with the given name and data.

    The data has to be a list of Vec4, to make sure the alignment is correct for the shader.
    """
    data_py = []
    for d in data:
        data_py.extend(d)
    initial_data_bytes = array('f', data_py).tobytes()
    buffer = p3d.ShaderBuffer(
        name,
        initial_data_bytes,
        p3d.GeomEnums.UH_static,
    )

    return buffer


def enable_hardware_instancing(node: p3d.NodePath):
    """Set a new shader attrib on the node with "F_hardware_instancing" set to True.

    Should be called after the shader has been set on the node.
    This will probably overwrite any other shader attrib:s already set on the node.
    """
    shader = node.get_shader()

    sattr = p3d.ShaderAttrib.make(shader)
    # Comment this out to get regular instancing
    sattr = sattr.set_flag(p3d.ShaderAttrib.F_hardware_instancing, True)
    node.set_attrib(sattr)
