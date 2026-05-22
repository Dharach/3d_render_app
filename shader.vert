#version 330 core
in vec3 in_position;
in vec3 in_normal;
in vec2 in_uv;


out vec3 v_normal;
out vec3 v_pos_mundo;
out vec2 v_uv;
uniform mat4 u_projection;
uniform mat4 u_model;
uniform mat4 u_view;


void main (){

    vec4 pos_mundo = u_model * vec4(in_position, 1.0);
    v_pos_mundo = pos_mundo.xyz;
    v_uv = vec2(in_uv.x*2,in_uv.y*4);

    v_normal = vec3(vec4(in_normal,0.0)*u_model);

    gl_Position = u_projection * u_view * pos_mundo;
}