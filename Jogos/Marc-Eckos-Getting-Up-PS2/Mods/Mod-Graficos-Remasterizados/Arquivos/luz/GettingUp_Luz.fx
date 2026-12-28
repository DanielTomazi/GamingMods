// Luz, sombra e atmosfera para Marc Ecko's Getting Up (PS2) no PCSX2.
// Usa a profundidade da cena: sombra de contato, luz rebatida, relevo, reflexo no chao, nevoa, brilho e cor.
#include "ReShade.fxh"

#define DESLIZA(n,t,a,b,v,c) uniform float n < ui_type="slider"; ui_label=t; ui_min=a; ui_max=b; ui_category=c; > = v;
DESLIZA(Sombra,     "Sombra de contato",            0, 3,   1.35, "Luz")
DESLIZA(Rebatida,   "Luz rebatida",                 0, 6,   3.6,  "Luz")
DESLIZA(LuzCeu,     "Luz do ceu",                   0, 2,   0.8,  "Luz")
DESLIZA(Relevo,     "Relevo das superficies",       0, 3,   0.8,  "Luz")
DESLIZA(Raio,       "Alcance (metros)",             0.3, 6, 2.6,  "Luz")
DESLIZA(Reflexo,    "Chao molhado",                 0, 1,   0.22, "Reflexo")
DESLIZA(Nevoa,      "Nevoa ao longe",               0, 1,   0.35, "Atmosfera")
DESLIZA(Brilho,     "Brilho das luzes",             0, 2,   0.5,  "Atmosfera")
DESLIZA(Exposicao,  "Exposicao",                    0.3, 4, 1.6, "Cor")
DESLIZA(Contraste,  "Contraste",                    0.7, 1.6, 1.0, "Cor")
DESLIZA(Saturacao,  "Saturacao",                    0, 2,   0.95, "Cor")
DESLIZA(Nitidez,    "Nitidez",                      0, 2,   0.5,  "Cor")
DESLIZA(Vinheta,    "Escurecer os cantos",          0, 1,   0.22, "Cor")
uniform bool ProtegeHUD < ui_label="Proteger o HUD"; ui_category="Extras"; > = true;
uniform int Ver < ui_type="combo"; ui_items="Final\0Sombra\0Luz rebatida\0Normais\0Profundidade\0"; ui_label="Mostrar"; ui_category="Extras"; > = 0;
uniform float FOV < ui_type="slider"; ui_min=30; ui_max=90; ui_label="Campo de visao vertical"; ui_category="Extras"; > = 48;
uniform int quadro < source="framecount"; >;

#define ESC 17000.0      // profundidade do emulador -> metros
#define W2 (BUFFER_WIDTH/2)
#define H2 (BUFFER_HEIGHT/2)
texture tZ { Width=BUFFER_WIDTH; Height=BUFFER_HEIGHT; Format=R32F; MipLevels=6; };          sampler sZ { Texture=tZ; MinFilter=POINT; MagFilter=POINT; MipFilter=POINT; };
texture tN { Width=BUFFER_WIDTH; Height=BUFFER_HEIGHT; Format=RGBA16F; };                    sampler sN { Texture=tN; };
texture tC { Width=W2; Height=H2; Format=RGBA16F; MipLevels=7; };                            sampler sC { Texture=tC; };
texture tG { Width=W2; Height=H2; Format=RGBA16F; };                                         sampler sG { Texture=tG; };
texture tH { Width=W2; Height=H2; Format=RGBA16F; };                                         sampler sH { Texture=tH; };
texture tF { Width=BUFFER_WIDTH; Height=BUFFER_HEIGHT; Format=RGBA16F; };                    sampler sF { Texture=tF; };
texture tB { Width=W2; Height=H2; Format=RGBA16F; MipLevels=8; };                            sampler sB { Texture=tB; };
sampler sCru { Texture=ReShade::DepthBufferTex; MinFilter=POINT; MagFilter=POINT; MipFilter=POINT; };

#define LONGE 900.0
float3 lin(float3 c){ return c*(c*(c*0.305306011+0.682171111)+0.012522878); }
float3 gam(float3 c){ return pow(max(c,0),1/2.2); }
float lum(float3 c){ return dot(c,float3(.2126,.7152,.0722)); }
float2 tanf(){ float t=tan(radians(FOV*.5)); return float2(t*BUFFER_ASPECT_RATIO,t); }
float3 pos(float2 uv,float z){ return float3((uv*2-1)*float2(1,-1)*tanf()*z,z); }
float2 tela(float3 p){ return p.xy/(p.z*tanf())*float2(.5,-.5)+.5; }
float ruido(float2 p){ return frac(52.9829189*frac(dot(p,float2(.06711056,.00583715)))); }

// 1 onde ha HUD: cores vivas dentro das areas em que o jogo desenha barras e icones
float hud(float2 uv,float3 c)
{
    if(!ProtegeHUD) return 0;
    float a=smoothstep(.36,.34,uv.x)*smoothstep(.06,.075,uv.x)*smoothstep(.27,.25,uv.y)*smoothstep(.07,.085,uv.y);
    float mx=max(c.r,max(c.g,c.b)), mn=min(c.r,min(c.g,c.b));
    return a*saturate(max(smoothstep(.35,.6,mx)*smoothstep(.35,.6,(mx-mn)/max(mx,.01)), smoothstep(.55,.7,mn)));
}

float PZ(float4 p:SV_Position,float2 uv:TEXCOORD):SV_Target
{ float d=tex2Dlod(sCru,float4(uv,0,0)).x*ESC; return d<=1.0/LONGE?LONGE:1.0/d; }

float3 PN(float4 p:SV_Position,float2 uv:TEXCOORD):SV_Target
{
    float2 e=BUFFER_PIXEL_SIZE; float z=tex2Dlod(sZ,float4(uv,0,0)).x;
    float l=tex2Dlod(sZ,float4(uv-float2(e.x,0),0,0)).x,r=tex2Dlod(sZ,float4(uv+float2(e.x,0),0,0)).x;
    float u=tex2Dlod(sZ,float4(uv-float2(0,e.y),0,0)).x,b=tex2Dlod(sZ,float4(uv+float2(0,e.y),0,0)).x;
    float3 P=pos(uv,z);
    float3 dx=abs(l-z)<abs(r-z)?P-pos(uv-float2(e.x,0),l):pos(uv+float2(e.x,0),r)-P;
    float3 dy=abs(u-z)<abs(b-z)?P-pos(uv-float2(0,e.y),u):pos(uv+float2(0,e.y),b)-P;
    return normalize(cross(dx,dy))*float3(1,1,1);
}
float4 PC(float4 p:SV_Position,float2 uv:TEXCOORD):SV_Target
{ float3 c=tex2D(ReShade::BackBuffer,uv).rgb; return float4(lin(c)*(1-hud(uv,c)),1); }

// Sombra de contato e luz rebatida, por varredura do horizonte em 6 direcoes
float4 PG(float4 p:SV_Position,float2 uv:TEXCOORD):SV_Target
{
    float z=tex2Dlod(sZ,float4(uv,0,0)).x; if(z>=LONGE*.95) return float4(0,0,0,1);
    float3 P=pos(uv,z)*.998, N=tex2Dlod(sN,float4(uv,0,0)).xyz; if(dot(N,P)>0) N=-N;
    float3 V=normalize(-P); float rn=ruido(p.xy), rn2=ruido(p.yx+17.3);
    float raioT=min(Raio/(z*tanf().y)*.5,.45);
    float3 gi=0; float oc=0; const int D=6,S=9;
    [loop] for(int i=0;i<D;i++)
    {
        float a=(i+rn)*3.14159265*2/D; float2 dir=float2(cos(a),sin(a))*float2(1/BUFFER_ASPECT_RATIO,1);
        float hz=.06;   // horizonte minimo: evita que a parede faca sombra nela mesma
        [loop] for(int k=0;k<S;k++)
        {
            float t=(k+.25+rn2*.75)/S; t=t*t; float2 q=uv+dir*(raioT*t+2*BUFFER_RCP_HEIGHT);
            if(any(q<0)||any(q>1)) break;
            float m=clamp(log2(raioT*t*BUFFER_HEIGHT/10),0,4);
            float3 d=pos(q,tex2Dlod(sZ,float4(q,0,min(m,3))).x)-P; float r=length(d); d/=max(r,1e-4);
            float s=dot(d,N); float queda=saturate(1-r/Raio*.8); 
            if(s>hz)
            {
                float g=(s*s-hz*hz);
                oc+=g*queda*queda;
                gi+=tex2Dlod(sC,float4(q,0,m+.5)).rgb*g*saturate(1.2-r/(Raio*1.5));
                hz=lerp(hz,s,saturate(queda+.3));
            }
        }
    }
    return float4(gi/D,saturate(1-oc/D));
}
float4 filtra(sampler s,float2 uv,float2 passo)
{
    float z=tex2Dlod(sZ,float4(uv,0,0)).x; float3 N=tex2Dlod(sN,float4(uv,0,0)).xyz,P=pos(uv,z); float4 a=0; float w=0;
    for(int i=-4;i<=4;i++)
    {
        float2 q=uv+passo*i; float3 Q=pos(q,tex2Dlod(sZ,float4(q,0,0)).x);
        float k=exp(-i*i*.09)*exp(-abs(dot(Q-P,N))/(z*.012+.004))*pow(saturate(dot(N,tex2Dlod(sN,float4(q,0,0)).xyz)),8)+1e-5;
        a+=tex2Dlod(s,float4(q,0,0))*k; w+=k;
    }
    return a/w;
}
float4 PF1(float4 p:SV_Position,float2 uv:TEXCOORD):SV_Target{ return filtra(sG,uv,float2(BUFFER_RCP_WIDTH*2,0)); }
float4 PF2(float4 p:SV_Position,float2 uv:TEXCOORD):SV_Target{ return filtra(sH,uv,float2(0,BUFFER_RCP_HEIGHT*2)); }
float4 PF3(float4 p:SV_Position,float2 uv:TEXCOORD):SV_Target{ return filtra(sG,uv,float2(BUFFER_RCP_WIDTH*4,BUFFER_RCP_HEIGHT*2)); }
float4 PF4(float4 p:SV_Position,float2 uv:TEXCOORD):SV_Target{ return filtra(sH,uv,float2(-BUFFER_RCP_WIDTH*2,BUFFER_RCP_HEIGHT*4)); }

float alt(float2 uv){ return sqrt(lum(tex2Dlod(ReShade::BackBuffer,float4(uv,0,0)).rgb)+.0005); }

float4 PComp(float4 p:SV_Position,float2 uv:TEXCOORD):SV_Target
{
    float3 cru=tex2Dlod(ReShade::BackBuffer,float4(uv,0,0)).rgb, c=lin(cru); float H=hud(uv,cru);
    float z=tex2Dlod(sZ,float4(uv,0,0)).x; float3 P=pos(uv,z),N=tex2Dlod(sN,float4(uv,0,0)).xyz; if(dot(N,P)>0) N=-N;
    float4 g=tex2D(sH,uv); float3 o=c; float ceu=smoothstep(LONGE*.5,LONGE*.9,z);
    if(ceu<1)
    {
        float2 e=BUFFER_PIXEL_SIZE; float3 V=normalize(-P);
        // relevo: a propria textura vira altura, iluminada de onde a cena esta mais clara
        float zs=saturate(1-z/45);
        float hx=0,hy=0; [unroll] for(int i=1;i<=3;i++){ hx+=(alt(uv+float2(e.x*i,0))-alt(uv-float2(e.x*i,0)))/i; hy+=(alt(uv+float2(0,e.y*i))-alt(uv-float2(0,e.y*i)))/i; }
        float borda=saturate(1-abs(ddx(z))/z*60)*saturate(1-abs(ddy(z))/z*60);
        float2 gl=float2(lum(tex2Dlod(sC,float4(uv+float2(.05,0),0,5)).rgb)-lum(tex2Dlod(sC,float4(uv-float2(.05,0),0,5)).rgb),
                         lum(tex2Dlod(sC,float4(uv+float2(0,.07),0,5)).rgb)-lum(tex2Dlod(sC,float4(uv-float2(0,.07),0,5)).rgb));
        float base=lum(tex2Dlod(sC,float4(uv,0,5)).rgb)+.004; gl=gl/base; gl=gl/(1+length(gl))+float2(0,-.45);
        float rel=clamp(-dot(float2(hx,hy),gl)*2.2,-.45,.6)*Relevo*zs*borda;
        // sombra e luz rebatida
        float ao=pow(saturate(g.a),Sombra);
        float3 alb=c/(lum(tex2Dlod(sC,float4(uv,0,4)).rgb)+.035); alb=min(alb,2.2);
        o=c*ao*(1+rel)+alb*g.rgb*Rebatida*.35*(1+rel*.5);
        float3 cor_ceu=max(tex2Dlod(sC,float4(.5,.06,0,6)).rgb,tex2Dlod(sC,float4(.5,.3,0,6)).rgb);
        o+=alb*cor_ceu*LuzCeu*.16*ao*(.35+.65*saturate(N.y*.6+.4))*(1+rel);
        // chao molhado
        float cima=smoothstep(.55,.9,N.y);
        if(Reflexo>0 && cima>0 && z<60)
        {
            float2 inc=float2(hx,hy)*.10; float3 n2=normalize(N+float3(-inc.x,0,inc.y)); float3 R=reflect(-V,n2);
            float passo=.12+z*.03, t=passo*(.5+ruido(p.xy)); float3 cor=tex2Dlod(sC,float4(uv.x,.12,0,6)).rgb*.5; bool ok=false; float2 q=uv;
            [loop] for(int k=0;k<34;k++)
            {
                float3 S=P+R*t; if(S.z<=.1) break; q=tela(S); if(any(q<0)||any(q>1)) break;
                float zz=tex2Dlod(sZ,float4(q,0,0)).x, d=S.z-zz; if(d>0&&d<passo*2.2+.15){ ok=true; break; }
                passo*=1.09; t+=passo;
            }
            if(ok){ float b=smoothstep(0,.08,min(min(q.x,1-q.x),min(q.y,1-q.y))); cor=lerp(cor,tex2Dlod(sC,float4(q,0,clamp(t*.35,0,3))).rgb,b); }
            float fr=.10+.9*pow(1-saturate(dot(n2,V)),4); float poca=smoothstep(.55,.12,alt(uv))*.7+.3;
            o=lerp(o,o*.82+cor*1.6*(.4+.6*ao),saturate(fr*Reflexo*poca*2)*cima);
        }
        o*=min(1,lerp(6,1.02,saturate(lum(c)*2.2))*(lum(c)+.03)/(lum(o)+1e-4));   // o que ja e claro nao ganha mais luz
        // nevoa: puxa a cor do ceu na direcao em que se olha
        float3 ar=tex2Dlod(sC,float4(uv.x,min(uv.y,.45)*.6,0,6)).rgb; float f=(1-exp(-max(z-6,0)*.012))*Nevoa;
        o=lerp(o,ar*.9+.004,f);
    }
    if(Ver==1) o=lin(g.aaa); if(Ver==2) o=g.rgb*2; if(Ver==3) o=lin(N*.5+.5); if(Ver==4) o=z/60;
    return float4(lerp(o,c,H),H);
}
float4 PB(float4 p:SV_Position,float2 uv:TEXCOORD):SV_Target
{ float4 f=tex2D(sF,uv); float l=lum(f.rgb); return float4(f.rgb*smoothstep(.10,.7,l)*(1-f.a),1); }

float3 filme(float3 x){ return saturate((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14)); }   // curva ACES (Narkowicz)
float3 PFim(float4 p:SV_Position,float2 uv:TEXCOORD):SV_Target
{
    float2 e=BUFFER_PIXEL_SIZE; float4 f=tex2Dlod(sF,float4(uv,0,0)); float3 c=f.rgb; if(Ver>0) return gam(c);
    float3 v=(tex2Dlod(sF,float4(uv+float2(e.x,0),0,0)).rgb+tex2Dlod(sF,float4(uv-float2(e.x,0),0,0)).rgb+tex2Dlod(sF,float4(uv+float2(0,e.y),0,0)).rgb+tex2Dlod(sF,float4(uv-float2(0,e.y),0,0)).rgb)/4;
    if(abs(uv.y-.5)>.2 && f.a<=0)   // barras pretas das cenas: a linha inteira e preta
    { float t=0; [unroll] for(int h=0;h<16;h++) t=max(t,lum(tex2Dlod(sC,float4((h+.5)/16,uv.y,0,0)).rgb)); if(max(t,lum(tex2Dlod(sC,float4(uv,0,0)).rgb))<.00002) return 0; }
    c=max(c+clamp((c-v)*Nitidez,-.08*(c+.02)*4,.08*(c+.02)*4),0);
    float3 b=0; [unroll] for(int i=2;i<=7;i++) b+=tex2Dlod(sB,float4(uv,0,i)).rgb; c+=b/6*Brilho;
    float md=0; [unroll] for(int j=0;j<9;j++) md+=lum(tex2Dlod(sC,float4(.17+.33*(j%3),.17+.33*(j/3),0,6)).rgb);
    c=filme(c*lerp(Exposicao,min(Exposicao,1.05),saturate(lum(c)*1.8))*.8*clamp(pow(.045/(md/9+.002),.35),.5,1.2));   // cena clara pede menos exposicao
    float l=lum(c); c=max(lerp(l,c,Saturacao),0); c=gam(c); c=lerp(.42,c,Contraste);
    c*=float3(.985,.985,1.06); c+=float3(-.012,.0,.020)*saturate(1-l*5);   // sombras frias, luzes quentes
    float2 q=uv-.5; c*=1-Vinheta*smoothstep(.15,.75,dot(q,q)*2);
    c+=(ruido(p.xy)-.5)/255; 
    return lerp(saturate(c),gam(f.rgb),f.a);
}
technique GettingUp_Luz < ui_label="Getting Up - Luz e atmosfera"; >
{
    pass { VertexShader=PostProcessVS; PixelShader=PZ; RenderTarget=tZ; }
    pass { VertexShader=PostProcessVS; PixelShader=PN; RenderTarget=tN; }
    pass { VertexShader=PostProcessVS; PixelShader=PC; RenderTarget=tC; }
    pass { VertexShader=PostProcessVS; PixelShader=PG; RenderTarget=tG; }
    pass { VertexShader=PostProcessVS; PixelShader=PF1; RenderTarget=tH; }
    pass { VertexShader=PostProcessVS; PixelShader=PF2; RenderTarget=tG; }
    pass { VertexShader=PostProcessVS; PixelShader=PF3; RenderTarget=tH; }
    pass { VertexShader=PostProcessVS; PixelShader=PF4; RenderTarget=tG; }
    pass { VertexShader=PostProcessVS; PixelShader=PF1; RenderTarget=tH; }
    pass { VertexShader=PostProcessVS; PixelShader=PComp; RenderTarget=tF; }
    pass { VertexShader=PostProcessVS; PixelShader=PB; RenderTarget=tB; }
    pass { VertexShader=PostProcessVS; PixelShader=PFim; }
}
