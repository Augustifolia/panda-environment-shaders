
uniform float osg_FrameTime;
uniform int num_chunks;
uniform int chunk_size;
uniform sampler2D height;

void main() {
    // handle wind
    displaced_vertex = p3d_Vertex;
    displaced_vertex.x += (displaced_vertex.z)/10. * sin(osg_FrameTime);
    vec4 texcolor = texture(height, vec2(displaced_vertex.x/num_chunks/chunk_size - 0.5, displaced_vertex.y/num_chunks/chunk_size - 0.5));
    displaced_vertex.z += texcolor.r * chunk_size;

    model_view_displaced_vertex = p3d_ModelViewMatrix * displaced_vertex;
    v_position = vec3(model_view_displaced_vertex);
    for (int i = 0; i < p3d_LightSource.length(); ++i) {
        v_shadow_pos[i] = p3d_LightSource[i].shadowViewMatrix * model_view_displaced_vertex;
    }
}
