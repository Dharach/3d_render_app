#version 330 core
in vec3 in_position;
in vec3 in_normal;
in vec2 in_uv;
in vec3 in_tangent;


out vec3 v_normal;
out vec3 v_pos_mundo;
out vec2 v_uv;
out vec3 v_tangent;


uniform mat4 u_projection;
uniform mat4 u_model;
uniform mat4 u_view;


void main (){

    vec4 pos_mundo = u_model * vec4(in_position, 1.0);
    v_pos_mundo = pos_mundo.xyz;
    v_uv = vec2(in_uv.x*2,in_uv.y*4);

    mat3 m_normal = mat3(transpose(inverse(u_model)));
    v_normal = mat3(transpose(inverse(u_model))) * in_normal;

    vec3 T = normalize(m_normal * in_tangent);
    v_tangent = normalize(T - dot(T, v_normal) * v_normal);

    gl_Position = u_projection * u_view * pos_mundo;
}