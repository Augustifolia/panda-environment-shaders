#extension GL_GOOGLE_include_directive : require
#include "common.glsl"

// data for instancing
#define NUMBER_OF_INSTANCES __instance_count__
uniform vec2[NUMBER_OF_INSTANCES] offset;

uniform float osg_FrameTime;
uniform int num_chunks;
uniform int chunk_size;
uniform sampler2D height;

void main() {
    vec2 pos = offset[gl_InstanceID];
    vec2 gradient;
    vec3 dg;
    float n = psrddnoise(pos + vec2(osg_FrameTime/2., 0), vec2(10., 20.), .8, gradient, dg);
    float angle = psrddnoise(pos, vec2(10., 20.), .8, gradient, dg);

    // Rotate trees
    displaced_vertex = rotate_pitch(displaced_vertex, angle*0.2);
    displaced_vertex = rotate_roll(displaced_vertex, angle*PI);

    // Make sure normals are also rotated
    normal = rotate_roll(vec4(p3d_Normal, 1.), angle*PI).xyz;
    tangent = rotate_roll(p3d_Tangent, angle*PI).xyz;
    normal = normalize(p3d_NormalMatrix * (skin_matrix * vec4(normal, 0.0)).xyz);
    tangent = normalize(p3d_NormalMatrix * (skin_matrix * vec4(tangent, 0.0)).xyz);
    bitangent = cross(normal, tangent) * p3d_Tangent.w;
    v_tbn = mat3(tangent, bitangent, normal);

    // Handle terrain height
    displaced_vertex.x += pos.x + n*displaced_vertex.z/30.;
    displaced_vertex.y += pos.y;

    vec4 world_pos = p3d_ModelMatrix * displaced_vertex;
    vec4 texcolor = texture(height, vec2(pos.x/num_chunks/chunk_size - 0.5, pos.y/num_chunks/chunk_size - 0.5));
    displaced_vertex.z += texcolor.r * chunk_size;

    // Update the trees position for the shadow lights
    model_view_displaced_vertex = p3d_ModelViewMatrix * displaced_vertex;
    v_position = vec3(model_view_displaced_vertex);
    for (int i = 0; i < p3d_LightSource.length(); ++i) {
        v_shadow_pos[i] = p3d_LightSource[i].shadowViewMatrix * model_view_displaced_vertex;
    }
}
