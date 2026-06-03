#version 330 core

layout(location = 0) in vec3 in_position;
out vec3 v_local_pos;
uniform mat4 u_vista;
uniform mat4 u_projection;

void main (){
    v_local_pos = in_position;
    gl_Position = u_projection * u_vista * vec4(in_position,1.0);
}

