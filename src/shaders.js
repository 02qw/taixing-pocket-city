/** 自定义着色器：背景、江水、地面软影、图像浮卡。 */

export const BG_VERT = /* glsl */ `
  varying vec2 vUv;
  void main() {
    vUv = uv;
    gl_Position = vec4(position.xy, 0.999, 1.0);
  }
`;

export const BG_FRAG = /* glsl */ `
  precision highp float;
  varying vec2 vUv;
  uniform float uTime;
  uniform float uAspect;
  uniform vec2 uMouse;
  uniform vec3 uTop;
  uniform vec3 uBottom;
  uniform vec3 uGold;
  uniform vec3 uTeal;
  uniform vec3 uHalo;
  uniform float uMood;

  float hash(vec2 p) {
    p = fract(p * vec2(123.34, 345.45));
    p += dot(p, p + 34.345);
    return fract(p.x * p.y);
  }

  void main() {
    vec2 uv = vUv;
    vec3 col = mix(uBottom, uTop, smoothstep(0.0, 1.0, uv.y));

    // 右上角的暖金晨光
    vec2 goldPos = uv - vec2(0.80 + uMouse.x * 0.015, 0.84 - uMouse.y * 0.012);
    goldPos.x *= uAspect * 0.72;
    float goldGlow = exp(-dot(goldPos, goldPos) * 2.6);
    col = mix(col, uGold, goldGlow * (0.42 - 0.16 * uMood));

    // 左下角的青瓷水汽
    vec2 tealPos = uv - vec2(0.10, 0.14);
    tealPos.x *= uAspect * 0.8;
    float tealGlow = exp(-dot(tealPos, tealPos) * 4.2);
    col = mix(col, uTeal, tealGlow * 0.22);

    // 立体模型身后的柔光
    vec2 haloPos = uv - vec2(0.62 + uMouse.x * 0.02, 0.52 - uMouse.y * 0.018);
    haloPos.x *= uAspect * 0.82;
    float halo = exp(-dot(haloPos, haloPos) * 3.2);
    col += uHalo * halo * (0.56 - 0.24 * uMood);

    // 极细颗粒，避免大面积渐变出现色带
    float grain = (hash(uv * vec2(1440.0, 900.0) + floor(uTime * 8.0) * 0.37) - 0.5) * 0.020;
    col += grain;

    // 轻微暗角
    float vig = smoothstep(1.35, 0.38, length((uv - 0.5) * vec2(1.02, 1.12)));
    col *= mix(0.93, 1.0, vig);

    gl_FragColor = vec4(col, 1.0);
    #include <colorspace_fragment>
  }
`;

export const WATER_VERT = /* glsl */ `
  varying vec3 vWorld;
  varying vec2 vUv;
  void main() {
    vUv = uv;
    vec4 world = modelMatrix * vec4(position, 1.0);
    vWorld = world.xyz;
    gl_Position = projectionMatrix * viewMatrix * world;
  }
`;

export const WATER_FRAG = /* glsl */ `
  precision highp float;
  varying vec3 vWorld;
  varying vec2 vUv;
  uniform float uTime;
  uniform vec3 uDeep;
  uniform vec3 uShallow;
  uniform vec3 uGlint;

  void main() {
    vec2 p = vWorld.xz;
    float t = uTime;
    float w1 = sin(p.x * 2.7 + p.y * 1.4 + t * 0.55);
    float w2 = sin(p.y * 3.8 - p.x * 0.9 - t * 0.75 + 1.3);
    float w3 = sin((p.x + p.y) * 5.2 + t * 0.4);
    float wave = w1 * 0.45 + w2 * 0.35 + w3 * 0.2;
    vec3 col = mix(uDeep, uShallow, smoothstep(-0.65, 0.75, wave));

    // 细长的水光
    float ripple = sin(p.x * 1.8 - p.y * 4.6 + wave * 1.4 + t * 0.7);
    float highlight = smoothstep(0.80, 0.985, ripple * 0.5 + 0.5);
    col = mix(col, uGlint, highlight * 0.42);

    // 岸边浅色过渡
    float shallow = smoothstep(0.0, 0.07, vUv.y) * smoothstep(1.0, 0.93, vUv.y);
    col = mix(mix(uShallow, uGlint, 0.16), col, shallow * 0.82);

    gl_FragColor = vec4(col, 1.0);
    #include <colorspace_fragment>
  }
`;

export const SHADOW_VERT = /* glsl */ `
  varying vec2 vUv;
  void main() {
    vUv = uv;
    gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
  }
`;

export const SHADOW_FRAG = /* glsl */ `
  precision highp float;
  varying vec2 vUv;
  uniform float uOpacity;
  uniform vec3 uColor;
  void main() {
    vec2 p = (vUv - 0.5) * vec2(1.0, 1.12);
    float d = length(p);
    float a = smoothstep(0.50, 0.10, d) * uOpacity;
    gl_FragColor = vec4(uColor, a);
    #include <colorspace_fragment>
  }
`;

export const HOLO_VERT = /* glsl */ `
  varying vec2 vUv;
  void main() {
    vUv = uv;
    gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
  }
`;

export const HOLO_FRAG = /* glsl */ `
  precision highp float;
  varying vec2 vUv;
  uniform sampler2D map;
  uniform float uReveal;
  uniform float uTime;
  uniform float uOpacity;
  uniform vec3 uSheen;
  uniform vec3 uWarm;

  void main() {
    vec4 tex = texture2D(map, vUv);

    // 自下而上的揭示
    float t = uReveal * 1.18;
    float mask = smoothstep(t, t - 0.14, vUv.y);
    float bandPos = t - vUv.y;
    float band = smoothstep(0.0, 0.05, bandPos) * smoothstep(0.16, 0.05, bandPos);

    // 缓慢扫过的珠光
    float sweep = sin((vUv.x * 0.85 + vUv.y * 0.65) * 7.0 - uTime * 0.9) * 0.5 + 0.5;
    float sheen = smoothstep(0.82, 1.0, sweep) * 0.10;

    // 细微的悬浮扫描线
    float scan = (sin(vUv.y * 260.0 - uTime * 2.2) * 0.5 + 0.5) * 0.032;

    vec3 col = tex.rgb + uSheen * (sheen * tex.a + band * 0.70) + uWarm * scan * tex.a;
    float alpha = tex.a * mask * uOpacity;
    gl_FragColor = vec4(col, alpha);
    #include <colorspace_fragment>
  }
`;
