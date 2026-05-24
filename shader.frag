#version 330 core
in vec3 v_normal;
in vec3 v_pos_mundo;
in vec2 v_uv;


out vec4 f_color;

uniform vec3 u_pos_camara;
uniform vec3 u_color;
uniform sampler2D u_textura;
uniform int u_tiene_material;
uniform vec3 u_color_material;
uniform int u_tiene_albedo;



void main(){

    vec3 pos_luz = vec3(0.0,4.0,3.0);
    vec3 normal = normalize(v_normal);
    vec3 direccion_luz = normalize(pos_luz - v_pos_mundo);

    float ambient = 0.15;

    float diffuse = max(dot(normal,direccion_luz),0.0);

    

    vec3 dir_vista = normalize(u_pos_camara - v_pos_mundo);
    vec3 dir_reflejo = reflect(-direccion_luz,normal);
    float factor_especular = max(dot(dir_vista,dir_reflejo),0.0);
    float specular = pow (factor_especular,32.0);

    //Calculo rim
    //float rim = 1.0 - max(dot(normal,dir_vista),0.0);
    //rim = smoothstep(0.5,1.0,rim);
    //vec3 borde_color = vec3(1.0,1.0,1.0);

    //vec3 color_final_1 = mix(u_color,borde_color,rim);
    vec3 color_luz = vec3(1.0,1.0,1.0);
    vec4 color_textura;
    if (u_tiene_albedo==1){
        color_textura = texture(u_textura,v_uv);
    }else{
        color_textura = vec4(u_color_material,1.0);
    }
    vec3 color_final;
    if (u_tiene_material==1){
        color_final = (vec3(color_textura)*(diffuse+ ambient)) + (color_luz * specular);
    }else{
        color_final = (u_color*(diffuse+ ambient)) + (color_luz * specular);
    }


    f_color=vec4(color_final,1.0);
}