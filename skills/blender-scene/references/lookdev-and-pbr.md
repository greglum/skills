# Look-dev, PBR materials, lighting, and rendering

Consult this reference when authoring shaders, look-dev turntables, UI-on-device renders, or photoreal Cycles/EEVEE shots in Blender 4.x/5.x.

## 1. Physically based material rules

- **Binary metallic:** keep `Metallic` at `0.0` (dielectric) or `1.0` (bare metal), using intermediate values only on rust/dust transition masks. Painted metal is dielectric.
- **Albedo and F0 ranges:** never bake shadows, highlights, or AO into `Base Color`. Dielectric albedos typically stay within sRGB `30-240` (linear `0.012-0.87`; charcoal `~50`, fresh snow `~240`). Raw metals use `Base Color` for F0 reflectance (`sRGB 180-255`).
- **Roughness variation:** uniform constant roughness looks synthetic; vary roughness by `+-0.1-0.2` via grunge, smudges, or wear maps. Leave `IOR = 1.5` and `Specular IOR Level = 0.5` for most dielectrics unless modeling known optics (water `1.33`, glass `1.5`, diamond `2.42`).
- **Color-space discipline:** set `sRGB` on `Base Color` and `Emission Color`; set `Non-Color` on `Roughness`, `Metallic`, `Normal`, `AO`, `Height`, `Alpha`, and packed ORM maps **before** baking or export.
- **Normal-map orientation & ORM packing:** Blender, glTF, Unity, and Roblox expect **OpenGL** (`Y+`) tangent-space normals; Unreal expects **DirectX** (`Y-`, flip green or enable Unreal's flip-green flag on import). glTF/Godot/Unreal pack `R=AO, G=Roughness, B=Metallic`; Unity URP packs `R=Metal, A=Smoothness (1 - Roughness)`; Roblox expects separate grayscale maps (`no packing`). Only `TEX_IMAGE -> BSDF_PRINCIPLED` chains export cleanly without baking.
- **Blender 5.x BSDF inputs:** check `Thin Wall` (5.2, foliage/paper/fabric sheets), `Diffuse Roughness`, `Thin Film Thickness`/`IOR`, `Transmission Dispersion Scale`/`Abbe Number` (5.3), and remember `material.use_nodes` is deprecated in 5.x (new materials already contain Principled BSDF + Output).

## 2. Lighting recipes and units

| Shot or asset | Setup |
| --- | --- |
| Product / asset look-dev | 3-point rig: soft key 45 deg side and 30-40 deg up (area size approx. object size), fill opposite at 1/3 power and lower, rim behind for silhouette over neutral 18%-grey cyclorama; inspect under 2-3 HDRIs with **Khronos PBR Neutral** or **AgX**. |
| Reflective surfaces (metal, glass, paint) | Shape reflections with large softboxes/strip lights and gradient environments rather than point illumination. |
| Exterior sun & sky | Sun lamp (`0.5` deg sharp, `2-5` deg soft) paired with `ShaderNodeTexSky` (`MULTIPLE_SCATTERING`, not legacy `Nishita`); in Blender 5.3+ `sun_disc` emits scene light, so set `sun_disc=False` when pairing with a Sun lamp. |
| Interior spaces | Sky/HDRI outside + window portal area lights (`light.cycles.is_portal = True`), `>= 4` diffuse bounces, plus practical emitters at realistic wattage. |
| Software / UI on a 3D device | Shade displays as **emissive** (not diffuse-lit) with subtle grazing Fresnel reflection; use **Khronos PBR Neutral** or **Standard** (never a contrasty filmic S-curve that washes out light UI); keep bloom/glare near zero on light UIs; set tilted-lid camera pitch to `atan(tan(tilt) * cos(yaw))` to keep vertical screen edges parallel. |

- **Light linking (4.0+, Cycles + EEVEE):** bind `light_obj.light_linking.receiver_collection` / `blocker_collection` to isolate rim/accent lights from backdrops.
- **Turntable rigging:** orbit camera + lights + backdrop around a stationary asset rather than rotating the hero object itself (which mutates asset transforms and animation curves).

## 3. Cameras, Cycles levers, and view transforms

- **Focal lengths:** `24-35 mm` interiors/environments (level camera or shift lens to keep verticals straight), `50 mm` natural view, `85-135 mm` products and portraits (low distortion). Match scene scale in metres when enabling DOF (`f/2.8-5.6`).
- **Cycles quality order:** (1) adaptive sampling (`0.01` final / `0.05` preview) + OIDN (`RGB_ALBEDO_NORMAL`) denoiser before brute-force sample increases; (2) bounce tuning (diffuse `>= 4` interiors, transmission `8-12` glass) + indirect clamping (`5-10`) and `blur_glossy` (`0.5-1`) to kill fireflies; (3) `use_light_tree` and `render.use_persistent_data` for turntables; (4) Blender 5.2 texture cache (`use_texture_cache`, `use_auto_generate_texture_cache`) for heavy texture scenes.
- **View transforms:** **AgX** (default photographic rolloff), **Khronos PBR Neutral** (faithful albedo and parity with `NeutralToneMapping` in Three.js), **Standard** (pixel-exact UI/2D plates), **ACES 1.3/2.0** (VFX pipelines). Adjust global brightness with `view_settings.exposure`, not by breaking physical light wattage.
- **Render output & handoff:** for animations, render PNG/EXR frames first (`media_type` set before `file_format` on 5.0+) before encoding video so crashes do not lose work. Use high-sample Cycles/EEVEE look-dev stills as locked visual reference targets when optimizing real-time WebGL/Three.js scenes (`match-visual-target`).
