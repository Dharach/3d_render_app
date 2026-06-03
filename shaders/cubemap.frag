#version 330 core

out vec4 f_color;
in vec3 v_local_pos;
uniform sampler2D u_mapa_equirectangular;

vec2 template_muestreo(vec3 v) {
                    float phi = atan(v.z, v.x) + 3.14159265359;
                    float theta = acos(v.y);
                    return vec2(phi / (2.0 * 3.14159265359), theta / 3.14159265359);
                }
void main() {
    vec2 uv = template_muestreo(normalize(v_local_pos));
    vec3 color = texture(u_mapa_equirectangular, uv).rgb;
    f_color = vec4(color, 1.0);
}