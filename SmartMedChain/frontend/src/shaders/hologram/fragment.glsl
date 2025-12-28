uniform vec3 uColor;
uniform float uTime;

varying vec3 vNormal;
varying vec3 vPosition;

void main() {
    // 1. 计算视线向量
    vec3 viewDirection = normalize(cameraPosition - vPosition);

    // 2. 菲涅尔效应计算
    // dot(view, normal) 在边缘处接近0，在中心处接近1
    // 我们需要反转它：(1.0 - dot) 让边缘接近1（亮），中心接近0（暗）
    float fresnel = dot(viewDirection, vNormal);
    fresnel = clamp(1.0 - fresnel, 0.0, 1.0);
    // 使用 pow 增强对比度，使边缘光更细锐
    fresnel = pow(fresnel, 3.0);

    // 3. 动态扫描线
    // 使用正弦波根据Y轴位置和时间生成条纹
    float scanline = sin(vPosition.y * 50.0 - uTime * 5.0);
    // 将正弦波范围从 [-1, 1] 映射到 [0, 1] 并锐化
    scanline = smoothstep(0.4, 0.5, scanline);

    // 4. 合成颜色
    vec3 finalColor = uColor * fresnel;

    // 添加扫描线叠加，扫描线区域更亮
    finalColor += uColor * scanline * 0.5;

    // 5. 设置透明度
    // 基础透明度 + 菲涅尔强度（边缘不透明，中心半透明）
    float alpha = fresnel * 1.5 + 0.1;

    gl_FragColor = vec4(finalColor, alpha);
}
