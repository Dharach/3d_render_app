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

uniform float u_metallic;
uniform sampler2D u_metallic_map;
uniform int u_tiene_metallic_map;
uniform float u_roughness;
uniform sampler2D u_roughness_map;
uniform int u_tiene_roughness_map;
uniform samplerCube u_cubemap_especular;
uniform sampler2D u_brdf_lut;
uniform int u_usar_ibl;
uniform float u_max_lod;
uniform float u_brillo_hdr;
uniform mat3 u_rot_hdr;

struct Luz{
    int tipo;
    vec3 posicion;
    vec3 direccion;
    vec3 color;
    float intensidad;

    float corte_interno;
    float corte_externo;
    sampler2D shadow_map;
    mat4 light_space_matrix;
};
uniform int u_num_luces;
#define MAX_LUCES 4

uniform Luz u_luces[MAX_LUCES];

vec2 poissonDisk[16] = vec2[](
    vec2(-0.94201624, -0.39906216), vec2(0.94558609, -0.76890725),
    vec2(-0.094184101, -0.92938870), vec2(0.34495938, 0.29387760),
    vec2(-0.91588581, 0.45771432), vec2(-0.81544232, -0.87922457),
    vec2(-0.38277543, 0.27676845), vec2(0.97484398, 0.75648379),
    vec2(0.44323325, -0.97511554), vec2(0.53742981, -0.47373420),
    vec2(-0.26496911, -0.41893023), vec2(0.79197514, 0.19090188),
    vec2(-0.24188840, 0.99706507), vec2(-0.81409955, 0.91437590),
    vec2(0.19984126, 0.78641367), vec2(0.14383161, -0.14100790)
);

float CalcularSombra(vec3 pos_mundo, vec3 normal, vec3 dir_luz,mat4 u_light_space_matrix,sampler2D u_shadow_map, bool es_perspectiva) {

    vec3 pos_desplazada = pos_mundo + normal * 0.005;
    vec4 pos_espacio_luz = u_light_space_matrix * vec4(pos_desplazada, 1.0);

    if (pos_espacio_luz.w <=0.0) return 0.0;
    vec3 coord_proyectadas = pos_espacio_luz.xyz / pos_espacio_luz.w;
    coord_proyectadas = coord_proyectadas * 0.5 + 0.5;

    if (coord_proyectadas.x < 0.0 || coord_proyectadas.x > 1.0 ||
        coord_proyectadas.y < 0.0 || coord_proyectadas.y > 1.0 ||
        coord_proyectadas.z > 1.0) {
        return 0.0;
    }


    float prof_mas_cercana = texture(u_shadow_map, coord_proyectadas.xy).r;
    float prof_actual = coord_proyectadas.z;
    float cosTheta = clamp(dot(normal,dir_luz),0.0,1.0);
    float bias = max(0.001 * (1.0 - cosTheta), 0.001);

    float sombra = 0.0;

    float distancia_objeto_suelo = 0.0;

    if (es_perspectiva){
        float cerca = 3.0;
        float lejos = 100.0;
        float prof_actual_lineal = (cerca * lejos) / (lejos - prof_actual * (lejos- cerca));
        float prof_cercana_lineal = (cerca * lejos) / (lejos - prof_mas_cercana * (lejos - cerca));

        distancia_objeto_suelo = max (prof_actual_lineal - prof_cercana_lineal,0.0);

    }
    else {

        distancia_objeto_suelo = max(prof_actual - prof_mas_cercana,0.0);
    }


    float radio_suavizado =( 0.001 * (1.0 +distancia_objeto_suelo * 0.2));
    float rotacion = fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453);
    float s = sin(rotacion);
    float c = cos(rotacion);
    mat2 rot = mat2(c, -s, s, c);
    for(int x = 0; x < 16; x++) {

        float pcfDepth = texture(u_shadow_map, coord_proyectadas.xy + rot* poissonDisk[x]*radio_suavizado).r;
        sombra += (prof_actual - bias > pcfDepth) ? 1.0 : 0.0;

    }

    return  sombra / 16.0;

}

vec3 fresnelSchlick(float cosTheta, vec3 F0){
    return F0 + (1.0 - F0) * pow(clamp(1.0 - cosTheta,0.0,1.0),5.0);
}

vec3 fresnelSlchlickRoughness(float cosTheta, vec3 F0, float roughness){
    return F0 + (max(vec3(1.0-roughness),F0)-F0) * pow(clamp(1.0 - cosTheta,0.0,1.0),5.0);
}

float DistributionGGX(vec3 N,vec3 H, float roughness){
    float a = roughness * roughness;
    float a2 = a * a;
    float NdotH = max(dot(N,H),0.0);
    float NdotH2 = NdotH * NdotH;

    float nom = a2;
    float denom = (NdotH2 *(a2-1.0)+1.0);
    denom = 3.14159265359 * denom * denom;

    return nom / denom;
}

float GeometrySchlickGGX(float NdotV,float roughness){

    float r = (roughness + 1.0);
    float k = (r*r) / 2.0;

    float nom = NdotV;
    float denom = NdotV * (1.0 -k) + k;
    return nom / denom;
}

float GeometrySmith(vec3 N, vec3 V, vec3 L, float roughness){
    float NdotV = max(dot(N,V),0.0);
    float NdotL = max(dot(N,L),0.0);

    float ggx2 = GeometrySchlickGGX(NdotV,roughness);
    float ggx1 = GeometrySchlickGGX(NdotL,roughness);

    return ggx1 * ggx2;
}

vec3 phong (vec3 pos_luz, vec3 normal, vec3 direccion_luz,vec4 color_textura,vec3 dir_vista){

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

    vec3 dir_vista = normalize(u_pos_camara - v_pos_mundo);
    vec3 normal_final = normal;

    float metallic_final = u_metallic;
    if(u_tiene_metallic_map == 1){
        metallic_final = texture(u_metallic_map,v_uv).r;
    }

    float roughness_final =clamp(u_roughness,0.04,0.98);
    if(u_tiene_roughness_map==1){
        roughness_final = texture(u_roughness_map,v_uv).r;
    }

    if(u_tiene_normal==1 && u_tiene_material==1){

        vec3 normal_map = texture(u_normal_map,v_uv).rgb *2.0 - 1.0;

        vec3 N = normalize(v_normal);
        vec3 T = normalize(v_tangent);
        vec3 B = cross(T,N);
        mat3 TBN = mat3(T,B,N);

        normal_final = normalize(TBN * normal_map);
    }



    vec4 color_textura;
    if (u_tiene_material==1){
        if (u_tiene_albedo==1){
            color_textura = texture(u_textura, v_uv);
        } else {
            color_textura = vec4(u_color_material, 1.0);
        }
    }
    else {
        color_textura = vec4(u_color,1.0);
    }
    //Calculos PBR

    vec3 albedo = vec3(color_textura);
    vec3 F0 = vec3(0.04);
    F0 = mix(F0,albedo,metallic_final);

    vec3 iluminacion_directa_total = vec3(0.0);


    for (int i=0; i<u_num_luces;i++){
        vec3 direccion_luz;
        float atenuacion = 1.0;
        float factor_sombra = 0.0;

        if (u_luces[i].tipo ==2){
            vec3 vector_luz = u_luces[i].posicion - v_pos_mundo;
            float distancia = length(vector_luz);
            direccion_luz = normalize(vector_luz);
            float corte_interno_final = u_luces[i].corte_interno;
            float corte_externo_final = u_luces[i].corte_externo;


            atenuacion = 1.0 / (1.0 + 0.09 * distancia + 0.032 * (distancia * distancia));

            vec3 dir_foco_normalizada = normalize(u_luces[i].direccion);
            float theta = dot(-direccion_luz,dir_foco_normalizada);
            float epsilon = corte_interno_final - u_luces[i].corte_externo;

            float intensidad_cono = clamp((theta - u_luces[i].corte_externo)/epsilon,0.0,1.0);

            atenuacion *= intensidad_cono;
            factor_sombra = CalcularSombra(v_pos_mundo,normal_final,direccion_luz,u_luces[i].light_space_matrix,u_luces[i].shadow_map,true);

        }
        else if (u_luces[i].tipo ==1) {
            float distancia = length(u_luces[i].posicion - v_pos_mundo);
            direccion_luz = normalize(u_luces[i].posicion - v_pos_mundo);
            atenuacion = 1.0 / (1.0 + 0.09 * distancia + 0.032 * (distancia * distancia));
        }
        else if (u_luces[i].tipo ==3){
            direccion_luz = normalize((-u_luces[i].direccion));
            atenuacion = 1.0;
            factor_sombra = CalcularSombra(v_pos_mundo,normal_final,direccion_luz,u_luces[i].light_space_matrix,u_luces[i].shadow_map,false);
        }

        vec3 H = normalize(direccion_luz + dir_vista);

        vec3 F = fresnelSchlick(max(dot(H, dir_vista), 0.0), F0);

        float D = DistributionGGX(normal_final, H, roughness_final);

        float G = GeometrySmith(normal_final, dir_vista, direccion_luz, roughness_final);

        vec3 numerador = D * F * G;

        float denominador = 4.0 * max(dot(normal_final, dir_vista), 0.0) * max(dot(normal_final, direccion_luz), 0.0);
        vec3 specular = numerador/ max(denominador, 0.0001);

        vec3 kS = F;
        vec3 kD = vec3(1.0) - kS;
        kD *= (1.0 - metallic_final);

        float NdotL = max(dot(normal_final, direccion_luz), 0.0);


        vec3 difuso = (kD *albedo/3.14159265359);


        iluminacion_directa_total +=(u_luces[i].intensidad*atenuacion*( (difuso + specular) * u_luces[i].color *NdotL))*(1.0- factor_sombra);

    }

    //Calculo Iluminacion Global
    vec3 iluminacion_ambiental = vec3(0.03) * albedo;

    if(u_usar_ibl == 1){
        vec3 R = reflect(-dir_vista,normal_final);

        R.y = -R.y;
        vec3 R_rotado = u_rot_hdr * R;
        vec3 N_rotada = u_rot_hdr * normal_final;

        vec3 F_ibl = fresnelSlchlickRoughness(max(dot(normal_final,dir_vista),0.0),F0,roughness_final);

        float max_lod = u_max_lod;
        vec3 color_prefiltrado = textureLod(u_cubemap_especular,R_rotado,roughness_final * max_lod*2.0).rgb;

        vec2 brdf_coordenadas = vec2(max(dot(normal_final,dir_vista),0.0),roughness_final);
        vec2 brdf_valores = texture(u_brdf_lut,brdf_coordenadas).rg;

        vec3 especular_ibl = color_prefiltrado * (F_ibl * brdf_valores.x + brdf_valores.y);

        vec3 kS_ibl = F_ibl;
        vec3 kD_ibl = vec3(1.0) - kS_ibl;
        kD_ibl *= (1.0 - metallic_final);

        vec3 irradancia_difusa = textureLod(u_cubemap_especular,N_rotada,max_lod).rgb;
        vec3 difuso_ibl = kD_ibl * irradancia_difusa * albedo;

        iluminacion_ambiental = (difuso_ibl + especular_ibl) * u_brillo_hdr;
    }

    vec3 ambient = albedo * 0.15;
    vec3 color_lineal = iluminacion_directa_total + iluminacion_ambiental;
    vec3 color_comprimido = color_lineal / (color_lineal + vec3(1.0));
    vec3 color_final = pow(color_comprimido, vec3(1.0/2.2));



    //vec3 color_phong = phong(pos_luz,normal_final,direccion_luz,color_textura,dir_vista);

    //f_color=vec4(color_phong,1.0);

    f_color = vec4(color_final,1.0);
}