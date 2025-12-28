uniform float uTime;
uniform float uGlitchIntensity;

varying vec3 vNormal;
varying vec3 vPosition;
varying vec2 vUv;

// 伪随机函数
float random(vec2 st) {
    return fract(sin(dot(st.xy, vec2(12.9898,78.233))) * 43758.5453123);
}

void main() {
    vNormal = normalize(normalMatrix * normal);
    vUv = uv;
    vec3 pos = position;

    // Glitch 效果逻辑：
    // 基于时间的正弦波决定Glitch发生的频率
    float glitchTrigger = step(0.98, sin(uTime * 2.0)); // 只有2%的时间发生Glitch

    // 基于高度(position.y)的随机偏移，模拟切片错位
    float noise = random(vec2(pos.y, uTime));
    pos.x += (noise - 0.5) * 0.2 * uGlitchIntensity * glitchTrigger;
    pos.z += (noise - 0.5) * 0.2 * uGlitchIntensity * glitchTrigger;

    // 传递变换后的位置给片元着色器
    vec4 modelPosition = modelMatrix * vec4(pos, 1.0);
    vPosition = modelPosition.xyz;

    gl_Position = projectionMatrix * viewMatrix * modelPosition;
}
