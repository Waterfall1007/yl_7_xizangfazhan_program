// Shader created with Shader Forge v1.38 
// Shader Forge (c) Neat Corporation / Joachim Holmer - http://www.acegikmo.com/shaderforge/
// Note: Manually altering this data may prevent you from opening it in Shader Forge

Shader "LJShader_Dev/Effect/Fresnel_WithDissolve" {
    Properties {
        _color ("color", Color) = (0,0.7517242,1,1)
        _glow ("glow", Float ) = 5
        _wenli ("wenli", 2D) = "white" {}
        _fresnel ("fresnel", Float ) = 3
        _v_speed ("v_speed", Float ) = 0.5
        _u_speed ("u_speed", Float ) = 0.1
        _mask ("mask", 2D) = "white" {}        
        _Cutoff ("Alpha cutoff", Range(0,1)) = 0.5
    }
    SubShader {
        Tags {
            "IgnoreProjector"="True"
            "Queue"="Transparent"
            "RenderType"="Transparent"
        }
        LOD 200
        Pass {
            Name "FORWARD"
            Tags {
                "LightMode"="ForwardBase"
            }
            Blend One One
            ZWrite Off
            Cull off
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            //#define UNITY_PASS_FORWARDBASE
            #include "UnityCG.cginc"
            #pragma multi_compile_fwdbase
            #pragma multi_compile_fog
            #pragma only_renderers d3d9 d3d11 glcore gles gles3 metal d3d11_9x 
            #pragma target 3.0
            uniform float _fresnel;
            uniform sampler2D _wenli; uniform float4 _wenli_ST;
            uniform float4 _color;
            uniform float _glow;
            uniform float _v_speed;
            uniform float _u_speed;
            uniform sampler2D _mask; uniform float4 _mask_ST;            
			uniform float _Cutoff;
            struct VertexInput {
                float4 vertex : POSITION;
                float3 normal : NORMAL;
                float2 texcoord0 : TEXCOORD0;
                float4 vertexColor : COLOR;
            };
            struct VertexOutput {
                float4 pos : SV_POSITION;
                float4 uv0 : TEXCOORD0;
                float4 posWorld : TEXCOORD1;
                float3 normalDir : TEXCOORD2;
                float4 vertexColor : COLOR;
                UNITY_FOG_COORDS(3)
            };
            VertexOutput vert (VertexInput v) {
                VertexOutput o = (VertexOutput)0;
				float2 uv = v.texcoord0;
                o.uv0.xy = uv;
				float4 node_1766 = _Time;
				o.uv0.zw = (uv + float2((_u_speed*node_1766.g), (node_1766.g*_v_speed)));

                o.vertexColor = v.vertexColor;
                o.normalDir = UnityObjectToWorldNormal(v.normal);
                o.posWorld = mul(unity_ObjectToWorld, v.vertex);
                o.pos = UnityObjectToClipPos( v.vertex );
                UNITY_TRANSFER_FOG(o,o.pos);
                return o;
            }
            float4 frag(VertexOutput i, float facing : VFACE) : COLOR {
				float faceSign = (facing >= 0 ? 1 : -1);
                i.normalDir = normalize(i.normalDir) * faceSign;
                float3 viewDirection = normalize(_WorldSpaceCameraPos.xyz - i.posWorld.xyz);
                float3 normalDirection = i.normalDir;
                float4 node_5907 = tex2D(_mask,TRANSFORM_TEX(i.uv0, _mask));
                float node_2237 = (i.vertexColor.a*node_5907.r);
                clip(node_2237 - _Cutoff);
////// Lighting:
////// Emissive:
                float4 _wenli_var = tex2D(_wenli,TRANSFORM_TEX(i.uv0.xy, _wenli));
                
                float4 node_1351 = tex2D(_mask,TRANSFORM_TEX(i.uv0.zw, _mask));
                float3 emissive = ((pow(1.0-max(0,dot(i.normalDir, viewDirection)),_fresnel)*_wenli_var.rgb)*_color.rgb*_glow*i.vertexColor.rgb*node_1351.rgb);
                float3 finalColor = emissive;
                fixed4 finalRGBA = fixed4(finalColor,node_2237);
                UNITY_APPLY_FOG(i.fogCoord, finalRGBA);
                return finalRGBA;
            }
            ENDCG
        }        
    }
    FallBack "Diffuse"
    CustomEditor "ShaderForgeMaterialInspector"
}
