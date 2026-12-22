// Rounds the corners of every terminal surface by making the pixels outside a
// rounded rectangle transparent. Used for the quick terminal (the alt-;
// scratchpad), which Ghostty draws as a square, borderless panel.
// RADIUS is in physical pixels: 24 px is 12 pt on a Retina display.
const float RADIUS = 24.0;

void mainImage(out vec4 fragColor, in vec2 fragCoord) {
    vec4 color = texture(iChannel0, fragCoord / iResolution.xy);
    vec2 halfSize = iResolution.xy * 0.5;
    vec2 q = abs(fragCoord - halfSize) - (halfSize - RADIUS);
    float dist = length(max(q, 0.0)) - RADIUS;
    float inside = 1.0 - smoothstep(-1.0, 1.0, dist);
    // Colors are premultiplied by alpha, so scale all four channels.
    fragColor = color * inside;
}
