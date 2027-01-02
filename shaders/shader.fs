#version 330 core

in vec2 TexCoord;
in float Alpha;

out vec4 FragColor;

uniform sampler2D spriteTexture;
uniform vec3 tintColor;

void main()
{
    vec4 texColor = texture(spriteTexture, TexCoord);
    FragColor = vec4(texColor.rgb * tintColor, texColor.a * Alpha);
}
