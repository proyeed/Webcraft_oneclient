"""Build the TEST-ONLY jar logs\\b5-polyprobe.jar: a code-free Fabric mod whose assets override vanilla's panorama
fragment shader with one that declares Polytone's PolyGlobals uniform block and reads it. Never shipped.
Before a level renders, Polytone's PolyGlobals buffer is all zero (PolytoneGlobalUniforms.update runs from
captureLevelRendererParams), so PolyViewMat[3][3] == 0.0 and the panorama is drawn with green cut to a quarter (magenta
cast). Without the port the pipeline fails to compile (PipelineBuilder: undeclared descriptor) and the panorama is gone."""
import zipfile, json
from pathlib import Path
B = Path(__file__).resolve().parent.parent
FSH = """#version 330
#extension GL_ARB_separate_shader_objects : require

uniform samplerCube Sampler0;

layout(std140) uniform PolyGlobals {
    mat4 PolyProjMat;
    mat4 PolyViewMat;
    float PolySunAngle;
    float PolyDayTime;
};

layout(location = 0) in vec3 texCoord0;

layout(location = 0) out vec4 fragColor;

void main() {
    vec4 c = texture(Sampler0, texCoord0);
    // B5 test: reads Polytone's PolyGlobals UBO (zero before a level renders)
    fragColor = PolyViewMat[3][3] == 0.0 ? vec4(c.r, c.g * 0.25, c.b, 1.0) : vec4(c.r * 0.25, c.g, c.b, 1.0);
}
"""
out = B / 'logs' / 'b5-polyprobe.jar'
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('fabric.mod.json', json.dumps({"schemaVersion": 1, "id": "b5polyprobe", "version": "1.0.0", "name": "B5 PolyGlobals probe (test only)",
                                              "environment": "client", "depends": {"polytone": "*"}}, indent=1))
    z.writestr('assets/minecraft/shaders/core/panorama.fsh', FSH)
print('wrote', out)
