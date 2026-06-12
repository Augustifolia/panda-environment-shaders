
// data to render correct height
uniform int num_chunks;
uniform int chunk_size;
uniform sampler2D height;


void main() {
    // Handle terrain height
    displaced_vertex.x += mod(gl_InstanceID, num_chunks-1) - num_chunks/2 + 1;
    displaced_vertex.y += int(gl_InstanceID/(num_chunks-1)) - num_chunks/2 + 1;
    vec4 world_pos = p3d_ModelMatrix * displaced_vertex;
    vec4 texcolor = texture(height, vec2(world_pos.x/num_chunks/chunk_size - 0.5, world_pos.y/num_chunks/chunk_size - 0.5));
    displaced_vertex.z += texcolor.r;

    model_view_displaced_vertex = p3d_ModelViewMatrix * displaced_vertex;
    v_position = vec3(model_view_displaced_vertex);
    for (int i = 0; i < p3d_LightSource.length(); ++i) {
        v_shadow_pos[i] = p3d_LightSource[i].shadowViewMatrix * model_view_displaced_vertex;
    }
}
