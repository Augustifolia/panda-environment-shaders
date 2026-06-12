"""Module with simple camera controller."""
from __future__ import annotations

from panda3d import core
from direct.showbase.DirectObject import DirectObject
from enum import Enum
from collections.abc import Callable
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from direct.showbase.ShowBase import ShowBase


class CameraController(Enum):
    OrbitingCameraController = 0
    FirstPersonCameraController = 1


class OrbitingCameraController(DirectObject):
    """Class for handling camera movement.

    Use 'w', 'a', 's', 'd' for moving the camera.
    Use mouse wheel for zooming in and out.
    Press mouse wheel and drag to rotate the camera view.
    """

    def __init__(self, base: ShowBase, **kwargs):
        super().__init__()
        self.base = base
        self.tasks = []
        self.camera = base.camera
        self.camera_node = core.NodePath("camera_node")  # used to rotate camera
        self._setup_camera()

        self.zoom_speed = 1  # adjust to change how fast to zoom

        # data for which keys are pressed
        self.key_map = {
            "up": False,
            "down": False,
            "left": False,
            "right": False,
            "free_rot": False,
            "free_move": False
        }

        # dict of what inputs are bound to the controls (feel free to change these)
        self.key_binds = {
            "up": "w",
            "down": "s",
            "left": "a",
            "right": "d",
            "zoom_in": "wheel_up",
            "zoom_out": "wheel_down",
            "free_rot": "mouse2",  # 'mouse1' should work for trackpads
            "free_move": "mouse3"
        }
        for key, arg in kwargs.items():
            if key in self.key_binds:
                self.key_binds[key] = arg

        self._setup_key_map_and_mouse_inputs()
        self.reset_camera_pos()

    def reset_camera_pos(self):
        """Set the camera position and rotation to its initial values."""
        self.camera_node.setPos(0, 0, 0)
        self.camera_node.setHpr(0, 45, 0)
        self.camera.setHpr(0, 270, 0)
        self.camera.setPos(0, 0, 0)
        self.camera.setPos(self.camera, 0, -10, 0)

    def _setup_camera(self):
        self.camera_node.reparentTo(self.base.render)
        self.camera.reparentTo(self.camera_node)
        self.tasks.append(self.add_task(self._update_camera_position, "_update_camera_position"))

    def disable_mouse(self):
        self.camera.reparentTo(self.base.render)

    def _setup_key_map_and_mouse_inputs(self):
        """Set up key binds for player inputs."""

        # setup basic interactions
        for key, value in self.key_binds.items():
            if key == "zoom" or key == "free_rot":
                break
            self.accept(value, self._update_key_map, [key, True])
            self.accept(value + "-up", self._update_key_map, [key, False])

        self.accept(self.key_binds["zoom_in"], self._update_zoom, [1])
        self.accept(self.key_binds["zoom_out"], self._update_zoom, [-1])

        self.accept(f"{self.key_binds['free_rot']}", self._update_rotation_values, [True])
        self.accept(f"{self.key_binds['free_rot']}-up", self._update_rotation_values, [False])
        self.tasks.append(self.add_task(self._update_rotate))

        self.accept(f"{self.key_binds['free_move']}", self._update_move_values, [True])
        self.accept(f"{self.key_binds['free_move']}-up", self._update_move_values, [False])
        self.tasks.append(self.add_task(self._update_move))

    def _update_rotate(self, task):
        """Update rotation depending on mouse movement."""
        if not self.key_map["free_rot"]:
            return task.cont

        if not self.base.mouseWatcherNode.hasMouse():
            return task.cont

        m_pos = self.base.mouseWatcherNode.getMouse()

        rel_pos = (self._last_mouse_pos - m_pos) * 100
        new_rot = self._last_cam_node_hpr + core.Vec3(rel_pos.x, -rel_pos.y, 0)
        self.camera_node.setHpr(new_rot)

        return task.cont

    def _update_move(self, task):
        """Update rotation depending on mouse movement."""
        if not self.key_map["free_move"]:
            return task.cont

        if not self.base.mouseWatcherNode.hasMouse():
            return task.cont

        m_pos = self.base.mouseWatcherNode.getMouse()

        dt = self.base.clock.getDt()
        move_speed = -self.camera.getPos().length()

        rel_pos = (self._last_mouse_pos - m_pos) * 40
        new_pos = core.Vec3(-rel_pos.x, 0, -rel_pos.y)*dt*move_speed
        self.camera.setPos(self.camera, new_pos)

        self._last_mouse_pos = core.Vec2(m_pos)

        return task.cont

    def _update_camera_position(self, task):
        """Update the camera position depending on keyboard input."""
        dt = self.base.clock.getDt()
        move_speed = -self.camera.getPos().length() * 0.5

        # Move left or right
        speed = move_speed * (self.key_map["left"] - self.key_map["right"]) * dt
        self.camera.setPos(self.camera, speed, 0, 0)

        # Move up or down
        speed = move_speed * (-self.key_map["up"] + self.key_map["down"]) * dt
        self.camera.setPos(self.camera, 0, 0, speed)

        return task.cont

    def _update_zoom(self, value):
        """Zoom in or out when scrolling the mouse wheel."""
        dt = self.base.clock.getDt()
        z = self.camera.getZ()
        self.camera.setPos(self.camera, 0, z * value * dt * 20 * self.zoom_speed, 0)

        # self.camera.setZ(max(1, min(self.camera.getZ(), 400)))

    def _update_rotation_values(self, value: bool):
        """Update key_map and other values needed for camera rotation."""
        self.key_map["free_rot"] = value
        if self.base.mouseWatcherNode.hasMouse():
            self._last_mouse_pos = core.Point2(self.base.mouseWatcherNode.getMouse())

        self._last_cam_node_hpr = core.Vec3(self.camera_node.getHpr())

    def _update_move_values(self, value: bool):
        """Update key_map and other values needed for camera rotation."""
        self.key_map["free_move"] = value
        if self.base.mouseWatcherNode.hasMouse():
            self._last_mouse_pos = core.Point2(self.base.mouseWatcherNode.getMouse())

    def _update_key_map(self, control_name, control_state):
        """Updates the key_map when a map_button is pressed."""
        self.key_map[control_name] = control_state


class FirstPersonCameraController(DirectObject):
    """Class for handling camera movement.

    Use 'w', 'a', 's', 'd' for moving the camera.
    Use mouse wheel for zooming in and out.
    Press mouse wheel and drag to rotate the camera view.
    """

    def __init__(self, base: ShowBase, height: Callable, move_speed: int = 1, rotate_speed: int = 1, **kwargs):
        super().__init__()
        self.base = base
        self.tasks = []
        self.camera = base.camera
        self.camera_node = core.NodePath("camera_node")  # used to rotate camera
        self._setup_camera()

        self.height = height

        self.move_speed = move_speed
        self.rotate_speed = rotate_speed

        # data for which keys are pressed
        self.key_map = {
            "forward": False,
            "backward": False,
            "left": False,
            "right": False,
        }

        # dict of what inputs are bound to the controls (feel free to change these)
        self.key_binds = {
            "forward": "w",
            "backward": "s",
            "left": "a",
            "right": "d",
        }
        for key, arg in kwargs.items():
            if key in self.key_binds:
                self.key_binds[key] = arg

        self._setup_key_map_and_mouse_inputs()
        self.reset_camera_pos()
        self.tasks.append(self.add_task(self._update_z, "update_z"))

        props = core.WindowProperties()
        props.set_mouse_mode(core.WindowProperties.M_relative)
        base.win.request_properties(props)

        self.accept("space", self.jump)
        self.jump_counter = 0.0
        self.jumping = False
        self.jump_start_height = 0.0

    def jump_func(self, count):
        self.jump_counter += self.base.clock.get_dt()

        count *= 5
        res = - count ** 2 + 4 * count
        res /= 1
        res += self.jump_start_height
        if res < self._get_height() - 0.5:
            self.jumping = False
            self.jump_counter = 0

        return res

    def jump(self):
        if self.jumping:
            return

        self.jumping = True
        self.jump_start_height = self.camera_node.get_z()
        self.jump_counter = 0.0

    def reset_camera_pos(self):
        """Set the camera position and rotation to its initial values."""
        self.camera_node.set_pos(0, -50, 10)
        self.camera_node.set_hpr(0, 0, 0)
        self.camera.setPos(0, 0, 0)
        self.camera.set_hpr(0, 0, 0)

    def _setup_camera(self):
        self.camera_node.reparent_to(self.base.render)
        self.camera.reparent_to(self.camera_node)
        self.tasks.append(self.add_task(self._update_camera_position, "_update_camera_position"))

    def disable_mouse(self):
        self.camera.reparent_to(self.base.render)

    def _setup_key_map_and_mouse_inputs(self):
        """Set up key binds for player inputs."""

        # setup basic interactions
        for key, value in self.key_binds.items():
            self.accept(value, self._update_key_map, [key, True])
            self.accept(value + "-up", self._update_key_map, [key, False])

        self.tasks.append(self.add_task(self._update_rotate))

    def _update_rotate(self, task):
        """Update rotation depending on mouse movement."""
        if not self.base.mouseWatcherNode.has_mouse():
            return task.cont

        m_pos = self.base.mouseWatcherNode.get_mouse()

        rotate_speed = self.rotate_speed * 200
        rel_pos = -m_pos * rotate_speed
        self.camera_node.set_h(rel_pos.x)
        self.camera.set_p(-rel_pos.y)

        return task.cont

    def _update_camera_position(self, task):
        """Update the camera position depending on keyboard input."""
        dt = self.base.clock.get_dt()
        move_speed = self.move_speed * 0.1

        # Move left or right
        x = (self.key_map["left"] - self.key_map["right"]) * dt

        # Move forward or backward
        y = (-self.key_map["forward"] + self.key_map["backward"]) * dt
        move = core.Vec3(x, y, 0).normalized()
        self.camera_node.set_pos(self.camera_node, -move * move_speed)

        return task.cont

    def _update_key_map(self, control_name, control_state):
        """Updates the key_map when a map_button is pressed."""
        self.key_map[control_name] = control_state

    def _get_height(self):
        try:
            height = self.height(self.camera_node.get_pos().xy) + 2
        except AssertionError:
            height = 8

        return height

    def _update_z(self, task):
        height = self._get_height()

        if self.jumping:
            height = self.jump_func(self.jump_counter)
            self.camera_node.set_z(height)

        else:
            # Use p(id)-regulator for updating camera height
            old_height = self.camera_node.get_z()
            diff = (height - old_height) / 5
            self.camera_node.set_z(self.camera_node, diff)

        return task.cont
