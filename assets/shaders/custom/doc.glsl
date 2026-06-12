uniform mat4 p3d_ViewMatrixInverse;

void main()
{
    vec3 cam_pos = p3d_ViewMatrixInverse[3].xyz;
    vec3 cam_dir = -p3d_ViewMatrixInverse[2].xyz;
}
