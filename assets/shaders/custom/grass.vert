#extension GL_GOOGLE_include_directive : require
#include "common.glsl"

// offset for each instance of the mesh
layout(std430) buffer GrassBuffer {
    vec4 _GrassBuffer[];
};

uniform float osg_FrameTime;
uniform int num_chunks;
uniform int chunk_size;
uniform sampler2D height;


void main() {
    // Handle grass instancing
    vec4 data = _GrassBuffer[gl_InstanceID];
    vec2 wpos = data.xy;
    float angle = data.z;
    vec2 gradient;
    vec3 dg;
    float n = psrddnoise(wpos, vec2(10., 20.), .8, gradient, dg);

    //displaced_vertex = stretch(displaced_vertex, 0.1);
    displaced_vertex = rotate_pitch(displaced_vertex, (angle - 0.5)*PI);
    displaced_vertex = rotate_roll(displaced_vertex, angle*PI*2);
    float wind = psrddnoise(wpos + vec2(osg_FrameTime/2., 0), vec2(10., 20.), .8, gradient, dg);
    displaced_vertex.x += wpos.x + wind*displaced_vertex.z/10;
    displaced_vertex.y += wpos.y;

    vec4 world_pos = p3d_ModelMatrix * displaced_vertex;
    vec4 texcolor = texture(height, vec2(world_pos.x/num_chunks/chunk_size - 0.5, world_pos.y/num_chunks/chunk_size - 0.5));
    displaced_vertex.z += texcolor.r * chunk_size;

    model_view_displaced_vertex = p3d_ModelViewMatrix * displaced_vertex;
    v_position = vec3(model_view_displaced_vertex);
    for (int i = 0; i < p3d_LightSource.length(); ++i) {
        v_shadow_pos[i] = p3d_LightSource[i].shadowViewMatrix * model_view_displaced_vertex;
    }
}
