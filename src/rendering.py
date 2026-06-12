import panda3d.core as p3d
import random
import os
from direct.showbase.ShowBase import ShowBase
import complexpbr
base: ShowBase


def generate_normal():
    """Generates the normal map corresponding to a completely flat surface.

    Useful as a default normal map to get complexpbr to work properly.
    """
    generate_texture_int("normal", [128, 128, 255])


def generate_texture_float(name: str, rgb: list[float]):
    """Generate a texture from the given rgb list in the size 256x256.

    param rgb: the RGB values (in the range 0 to 1) to set in the texture.
    """
    max_val = 255
    rgb = [int(v*max_val) for v in rgb]
    generate_texture_int(name, rgb)


def generate_texture_int(name: str, rgb: list[int]):
    """Generate a texture from the given rgb list in the size 256x256.

    param rgb: the RGB values (in the range 0 to 255) to set in the texture.
    """
    side = 256
    image = p3d.PNMImage(side, side, 3)

    for i in range(side):
        for j in range(side):
            image.set_pixel(i, j, p3d.pixel(*rgb))

    tex = p3d.Texture(name)
    tex.load(image)
    tex.write(f"assets/textures/{name}.png")


def generate_offset_texture():
    side = 1024
    color_res = 2**8
    image = p3d.PNMImage(side, side, 3, maxval=color_res)
    for i in range(side):
        for j in range(side):
            image.set_pixel(i, j, p3d.pixel(random.randint(0, color_res),
                                            random.randint(0, color_res),
                                            random.randint(0, color_res)))

    tex = p3d.Texture("offset")
    tex.load(image)
    tex.write("assets/textures/grass_offset.png")


def setup_complexpbr(custom_dir="assets/shaders/", do_screenspace=True, cube_mask=None):
    """Set reasonable settings for complex pbr.
    custom_dir: The directory to use for complex pbr shaders.
    do_screenspace: If true, screenspace postprocessing will be used.
    cube_mask: A bitmask to be able to hide specific nodes from the cube map.
    """
    complexpbr.apply_shader(base.render, env_res=1024, custom_dir=custom_dir, shadow_boost=0.2)

    # Add a camera mask to all cameras in the cube buffer
    if cube_mask is not None:
        camera = base.complexpbr_map.find_all_matches('**/+Camera')
        for cam in camera:
            cam.node().set_camera_mask(cube_mask)

    # base.complexpbr_map_z = 5.1
    base.complexpbr_z_tracking = True

    base.cube_buffer.set_sort(-1000)  # ensures the primary reflections don't lag a frame behind
    # complexpbr.set_cubebuff_inactive()

    if do_screenspace:
        complexpbr.screenspace_init()

        base.screen_quad.set_shader_input("bloom_intensity", 0.25)
        base.screen_quad.set_shader_input("bloom_threshold", 0.3)
        base.screen_quad.set_shader_input("bloom_blur_width", 20)
        base.screen_quad.set_shader_input("bloom_samples", 2)
        base.screen_quad.set_shader_input('ssr_intensity', 2.0)
        base.screen_quad.set_shader_input('reflection_threshold', 1.6)  # subtracts from intensity
        base.screen_quad.set_shader_input('ssr_step', 5.75)  # helps determine reflect height
        base.screen_quad.set_shader_input('screen_ray_factor', 0.06)  # detail factor
        base.screen_quad.set_shader_input('ssr_samples', 1)  # determines total steps
        base.screen_quad.set_shader_input('ssr_depth_cutoff', 0.52)
        base.screen_quad.set_shader_input('ssr_depth_min', 0.49)
        base.screen_quad.set_shader_input('ssao_samples', 2)
        base.screen_quad.set_shader_input('hsv_r', 1.0)
        base.screen_quad.set_shader_input('hsv_g', 1.1)
        base.screen_quad.set_shader_input('hsv_b', 1.0)
        base.screen_quad.set_shader_input('final_brightness', 1.3)


def setup_light(shadow_camera_mask=None):
    """Set up reasonable light and shadow caster.
    shadow_camera_mask: A bitmask to be able to hide specific nodes from the shadow caster.
    """
    # setup ambient light
    amb_light = p3d.AmbientLight('amb_light')
    amb_light.set_color(p3d.Vec4(p3d.Vec3(.2), 1))
    amb_light_node = base.render.attach_new_node(amb_light)
    base.render.set_light(amb_light_node)

    # setup shadow light
    slight_1 = p3d.Spotlight('slight_1')
    slight_1.set_color(p3d.Vec4(p3d.Vec3(10), 1))
    slight_1.set_shadow_caster(True, 8192, 8192)
    # slight_1.set_attenuation((0.5,0,0.000005))
    lens = p3d.PerspectiveLens()
    slight_1.set_lens(lens)
    slight_1.get_lens().set_fov(120)
    slight_1_node = base.render.attach_new_node(slight_1)
    slight_1_node.set_pos(50, 50, 90)
    slight_1_node.look_at(0, 0, 0.5)
    base.render.set_light(slight_1_node)
    if shadow_camera_mask is not None:
        slight_1.set_camera_mask(shadow_camera_mask)

    # setup general light
    env_light_1 = p3d.PointLight('env_light_1')
    env_light_1.set_color(p3d.Vec4(p3d.Vec3(1), 1))
    env_light_1 = base.render.attach_new_node(env_light_1)
    env_light_1.set_pos(50, 120, 90)  # light from backside does not light up the grass (even with setTwoSided=True)
    base.render.set_light(env_light_1)


def disable_vsync():
    """Disables vsync if the 'sync-video' config variable is set to '#f' (False).

    Needed since graphics drivers doesn't respect the pandas request to disable vsync.
    """
    v_sync = p3d.ConfigVariableString('sync-video')
    if v_sync == "#f":
        # disable v-sync for Intel and AMD
        os.environ["vblank_mode"] = "0"

        # disable v-sync for Nvidia
        os.environ["__GL_SYNC_TO_VBLANK"] = "0"
