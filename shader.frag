#version 330 core
in vec3 v_normal;
in vec3 v_pos_mundo;
in vec2 v_uv;
in vec3 v_tangent;


out vec4 f_color;

uniform vec3 u_pos_camara;
uniform vec3 u_color;
uniform sampler2D u_textura;
uniform sampler2D u_normal_map;
uniform int u_tiene_material;
uniform vec3 u_color_material;
uniform int u_tiene_albedo;
uniform int u_tiene_normal;

vec3 phong (vec3 pos_luz, vec3 normal, vec3 direccion_luz,vec4 color_textura){
    vec3 dir_vista = normalize(u_pos_camara - v_pos_mundo);
    vec3 dir_reflejo = reflect(-direccion_luz,normal);

    float ambient = 0.15;
    float diffuse = max(dot(normal,direccion_luz),0.0);

    vec3 color_luz = vec3(1.0,1.0,1.0);
    float factor_especular = max(dot(dir_vista,dir_reflejo),0.0);
    float specular = pow (factor_especular,4.0);

    vec3 color_final;
    if (u_tiene_material==1){
        color_final = (vec3(color_textura)*(diffuse+ ambient)) + (color_luz * specular);
    }else{
        color_final = (u_color*(diffuse+ ambient)) + (color_luz * specular);
    }

    return color_final;
}

void main(){

    vec3 pos_luz = vec3(0.0,4.0,3.0);
    vec3 normal = normalize(v_normal);
    vec3 direccion_luz = normalize(pos_luz - v_pos_mundo);

    vec3 normal_final = normal;

    if(u_tiene_normal==1 && u_tiene_material==1){

        vec3 normal_map = texture(u_normal_map,v_uv).rgb *2.0 - 1.0;

        vec3 N = normalize(v_normal);
        vec3 T = normalize(v_tangent);
        vec3 B = cross(N,T);
        mat3 TBN = mat3(T,B,N);

        normal_final = normalize(TBN * normal_map);
    }



    vec4 color_textura;
    if (u_tiene_albedo==1){
        color_textura = texture(u_textura,v_uv);
    }else{
        color_textura = vec4(u_color_material,1.0);
    }
    
    vec3 color_phong = phong(pos_luz,normal_final,direccion_luz,color_textura);

    f_color=vec4(color_phong,1.0);
}