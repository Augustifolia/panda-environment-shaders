#extension GL_GOOGLE_include_directive : require
#include "common.glsl"

// data to render correct height
uniform int num_chunks;
uniform int chunk_size;
uniform sampler2D height;

uniform float osg_FrameTime;

#define num_waves 32

uniform float amplitude[num_waves];
uniform float wavelength[num_waves];
uniform float phase[num_waves];
uniform vec2 direction[num_waves];
uniform bool circular[num_waves];

in mat4x3 p3d_InstanceMatrix;

void main() {
    displaced_vertex = vec4(p3d_InstanceMatrix * p3d_Vertex, 1);
    vec2 pos = (p3d_ModelMatrix * displaced_vertex).xy;
    float dx = 0.;
    float dy = 0.;

    for (int i=0; i<num_waves; i++){
        float amp = amplitude[i];
        float wave = wavelength[i];
        float ph = phase[i];
        vec2 dir = direction[i];
        bool cir = circular[i];

        if (cir){
            dir = ((pos - dir)/length(pos - dir));
        }
        // calculate the wave height
        float offset = rand(dir) * 20;
        float w = amp * sin(dot(dir, pos) * wave +  ph * osg_FrameTime + offset);
        displaced_vertex.z += w;

        // calculate the wave normal
        dx += wave * dir.x * amp * cos(dot(dir, pos) * wave + osg_FrameTime * ph + offset);
        dy += wave * dir.y * amp * cos(dot(dir, pos) * wave + osg_FrameTime * ph + offset);
    }
    displaced_vertex.z += 0.3;

    normal = normalize(p3d_NormalMatrix * vec3(-dx, -dy, 1.));
    tangent = normalize(p3d_NormalMatrix * vec3(0., 1., dy));
    bitangent = normalize(p3d_NormalMatrix * vec3(1., 0., dx));
    v_tbn = mat3(tangent, bitangent, normal);

    model_view_displaced_vertex = p3d_ModelViewMatrix * displaced_vertex;
    v_position = vec3(model_view_displaced_vertex);
    for (int i = 0; i < p3d_LightSource.length(); ++i) {
        v_shadow_pos[i] = p3d_LightSource[i].shadowViewMatrix * model_view_displaced_vertex;
    }
}
