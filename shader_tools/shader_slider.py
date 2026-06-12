from typing import Callable

from direct.showbase.DirectObject import DirectObject
from panda3d.core import NodePath

from direct.extensions_native.extension_native_helpers import Dtool_funcToMethod

from imgui_bundle import imgui, imgui_ctx

class ShaderInputManager(DirectObject):
    def __init__(self):
        DirectObject.__init__(self)

        self.nodes: dict[NodePath, ShaderInputPanel] = {}

        # Add a way to interactively set shader inputs
        def shader_inputs(node_path: NodePath, func: Callable, params, param_types=None):
            self.nodes[node_path] = ShaderInputPanel(node_path, func, params, param_types)

        Dtool_funcToMethod(shader_inputs, NodePath)
        self.accept('imgui-new-frame', self._check_active)

    def _check_active(self):
        for node in list(self.nodes.keys()):
            placer = self.nodes[node]
            if not placer.active:
                del self.nodes[node]


class ShaderInputPanel(DirectObject):
    def __init__(
        self,
        node_path: NodePath,
        func: Callable, params: list[str] | dict[str: float],
        param_types: dict = None,
        active=True
    ):
        DirectObject.__init__(self)

        self.node_path: NodePath = node_path
        self.func: Callable = func
        self.params: list[str] = params if isinstance(params, list) else []
        self.pam = {name: 1.0 for name in self.params} if isinstance(params, list) else params
        self.param_types = param_types if isinstance(param_types, dict) else {}
        self._current_node_path: NodePath = node_path

        self.active = active

        self.window_pos = None

        self.accept('imgui-new-frame', self._draw)

    def __del__(self):
        self.ignore_all()

    def _draw(self):
        if not self.active:
            return

        if not self.node_path:
            # Must've gotten deleted.
            self.active = False
            return

        if self.window_pos and (self.node_path != self._current_node_path):
            imgui.set_next_window_pos(self.window_pos)
            self._current_node_path = self.node_path

        with imgui_ctx.begin(f"Shader Inputs \"{self.node_path.getName()}\"", True) as (_, window_open):
            if not window_open:
                # Close has been clicked.
                self.active = False
                return

            self.window_pos = imgui.get_window_pos()

            with imgui_ctx.begin_group():
                imgui.text("Inputs")

                imgui.push_item_width(50)
                values_list = []
                changed_list = []
                for param, val in self.pam.items():
                    t = self.param_types.get(param, None)
                    if t is int:
                        changed, value = imgui.drag_int(param, int(val), v_speed=1.0)
                    elif t is float or t is None:
                        changed, value = imgui.drag_float(param, val, v_speed=0.01, format='%.3f')
                    else:
                        raise TypeError(f"Invalid type {t=} for parameter {param}")
                    self.pam[param] = value
                    values_list.append(value)
                    changed_list.append(changed)

                if any(changed_list):
                    self.func(self.node_path, *values_list)

                imgui.separator()

                if imgui.button("Copy Values"):
                    imgui.open_popup("Menu")

                with imgui_ctx.begin_popup("Menu") as menu:
                    if menu:
                        for string in (
                                ", ".join((f"{round(value, 4)}" for value in self.pam.values())),
                                "",
                                ", ".join((f"{name}={round(value, 4)}" for name, value in self.pam.items())),
                        ):
                            if not string:
                                imgui.separator()
                                continue
                            clicked, _ = imgui.menu_item(string, "", False)
                            if clicked:
                                imgui.set_clipboard_text(string)
                                imgui.close_current_popup()
