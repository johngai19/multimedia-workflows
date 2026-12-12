# ComfyUI 节点模式表（第 7 本跑批用）

一手提取，2026-12-12。来源提交：

- ComfyUI 本体 `35415aed11de69d5aee991790e29648e3dabfacd`（notebook 环境准备格克隆 master 的实际提交，第三/五程归档登记）
- ComfyUI-GGUF `6ea2651e7df66d7585f6ffee804b20e92fb38b8a`
- TextEncodeQwenImage21：Drive 导出包 `qwen-image-2.1/workflow/nodes_qwen.py`（环境准备格装入 custom_nodes 的同一文件）

口径：V1 节点按 INPUT_TYPES 的 required/optional 分列；V3 节点（define_schema）未标 `optional=True` 的输入一律必填——带 default 也不例外（如 LTXVImgToVideo.strength，第五程实跑被 ComfyUI 以缺必填输入拒绝）。COMBO 表示枚举/文件名等字面量输入。本表由 `validate_graphs.py` 的 SCHEMA 生成，改表先改校验器再重跑生成，勿手改。

## UNETLoader
- 来源：本体 nodes.py
- 必填输入：unet_name:COMBO、weight_dtype:COMBO
- 可选输入：—
- 输出槽位：0=MODEL

## CLIPLoader
- 来源：本体 nodes.py
- 必填输入：clip_name:COMBO、type:COMBO
- 可选输入：device:COMBO
- 输出槽位：0=CLIP

## VAELoader
- 来源：本体 nodes.py
- 必填输入：vae_name:COMBO
- 可选输入：—
- 输出槽位：0=VAE

## KSampler
- 来源：本体 nodes.py
- 必填输入：model:MODEL、seed:INT、steps:INT、cfg:FLOAT、sampler_name:COMBO、scheduler:COMBO、positive:CONDITIONING、negative:CONDITIONING、latent_image:LATENT、denoise:FLOAT
- 可选输入：—
- 输出槽位：0=LATENT

## VAEDecode
- 来源：本体 nodes.py
- 必填输入：samples:LATENT、vae:VAE
- 可选输入：—
- 输出槽位：0=IMAGE

## SaveImage
- 来源：本体 nodes.py
- 必填输入：images:IMAGE、filename_prefix:STRING
- 可选输入：—
- 输出槽位：0=IMAGE

## LoadImage
- 来源：本体 nodes.py
- 必填输入：image:COMBO
- 可选输入：—
- 输出槽位：0=IMAGE、1=MASK

## CLIPTextEncode
- 来源：本体 nodes.py
- 必填输入：text:STRING、clip:CLIP
- 可选输入：—
- 输出槽位：0=CONDITIONING

## ControlNetLoader
- 来源：本体 nodes.py
- 必填输入：control_net_name:COMBO
- 可选输入：—
- 输出槽位：0=CONTROL_NET

## ControlNetApplyAdvanced
- 来源：本体 nodes.py
- 必填输入：positive:CONDITIONING、negative:CONDITIONING、control_net:CONTROL_NET、image:IMAGE、strength:FLOAT、start_percent:FLOAT、end_percent:FLOAT
- 可选输入：vae:VAE
- 输出槽位：0=CONDITIONING、1=CONDITIONING

## LoraLoaderModelOnly
- 来源：本体 nodes.py
- 必填输入：model:MODEL、lora_name:COMBO、strength_model:FLOAT
- 可选输入：—
- 输出槽位：0=MODEL

## ModelPatchLoader
- 来源：本体 nodes_model_patch.py
- 必填输入：name:COMBO
- 可选输入：—
- 输出槽位：0=MODEL_PATCH

## QwenImageDiffsynthControlnet
- 来源：本体 nodes_model_patch.py
- 必填输入：model:MODEL、model_patch:MODEL_PATCH、vae:VAE、image:IMAGE、strength:FLOAT
- 可选输入：mask:MASK、start_percent:FLOAT、end_percent:FLOAT
- 输出槽位：0=MODEL

## UnetLoaderGGUF
- 来源：ComfyUI-GGUF nodes.py
- 必填输入：unet_name:COMBO
- 可选输入：—
- 输出槽位：0=MODEL

## CLIPLoaderGGUF
- 来源：ComfyUI-GGUF nodes.py
- 必填输入：clip_name:COMBO、type:COMBO
- 可选输入：—
- 输出槽位：0=CLIP

## SamplerCustomAdvanced
- 来源：本体 nodes_custom_sampler.py
- 必填输入：noise:NOISE、guider:GUIDER、sampler:SAMPLER、sigmas:SIGMAS、latent_image:LATENT
- 可选输入：—
- 输出槽位：0=LATENT、1=LATENT

## CFGGuider
- 来源：本体 nodes_custom_sampler.py
- 必填输入：model:MODEL、positive:CONDITIONING、negative:CONDITIONING、cfg:FLOAT
- 可选输入：—
- 输出槽位：0=GUIDER

## BasicGuider
- 来源：本体 nodes_custom_sampler.py
- 必填输入：model:MODEL、conditioning:CONDITIONING
- 可选输入：—
- 输出槽位：0=GUIDER

## BasicScheduler
- 来源：本体 nodes_custom_sampler.py
- 必填输入：model:MODEL、scheduler:COMBO、steps:INT、denoise:FLOAT
- 可选输入：—
- 输出槽位：0=SIGMAS

## RandomNoise
- 来源：本体 nodes_custom_sampler.py
- 必填输入：noise_seed:INT
- 可选输入：—
- 输出槽位：0=NOISE

## KSamplerSelect
- 来源：本体 nodes_custom_sampler.py
- 必填输入：sampler_name:COMBO
- 可选输入：—
- 输出槽位：0=SAMPLER

## LTXVConditioning
- 来源：本体 nodes_lt.py
- 必填输入：positive:CONDITIONING、negative:CONDITIONING、frame_rate:FLOAT
- 可选输入：—
- 输出槽位：0=CONDITIONING、1=CONDITIONING

## LTXVImgToVideo
- 来源：本体 nodes_lt.py
- 必填输入：positive:CONDITIONING、negative:CONDITIONING、vae:VAE、image:IMAGE、width:INT、height:INT、length:INT、batch_size:INT、strength:FLOAT
- 可选输入：—
- 输出槽位：0=CONDITIONING、1=CONDITIONING、2=LATENT

## LTXVScheduler
- 来源：本体 nodes_lt.py
- 必填输入：steps:INT、max_shift:FLOAT、base_shift:FLOAT、stretch:BOOLEAN、terminal:FLOAT
- 可选输入：latent:LATENT
- 输出槽位：0=SIGMAS

## MiniMaxH3ImageToVideo
- 来源：本体 nodes_minimax_h3.py
- 必填输入：clip:CLIP、vae:VAE、prompt:STRING、width:INT、height:INT、length:INT
- 可选输入：first_frame:IMAGE、last_frame:IMAGE
- 输出槽位：0=CONDITIONING、1=LATENT

## VAEDecodeAudio
- 来源：本体 nodes_video.py
- 必填输入：samples:LATENT、vae:VAE
- 可选输入：—
- 输出槽位：0=AUDIO

## CreateVideo
- 来源：本体 nodes_video.py
- 必填输入：images:IMAGE、fps:FLOAT
- 可选输入：audio:AUDIO、bit_depth:COMBO、color_space:COMBO、chroma_subsampling:COMBO、codec:COMBO
- 输出槽位：0=VIDEO

## SaveVideo
- 来源：本体 nodes_video.py
- 必填输入：video:VIDEO、filename_prefix:STRING、format:COMBO
- 可选输入：codec:COMBO
- 输出槽位：0=VIDEO

## SaveAudioMP3
- 来源：本体 nodes_audio.py
- 必填输入：audio:AUDIO、filename_prefix:STRING、quality:COMBO
- 可选输入：—
- 输出槽位：0=AUDIO

## TextEncodeQwenImage21
- 来源：Drive 导出包 nodes_qwen.py
- 必填输入：clip:CLIP、prompt:STRING、negative_prompt:STRING、resolution:INT
- 可选输入：vae:VAE、width:INT、height:INT
- 输出槽位：0=CONDITIONING、1=CONDITIONING、2=LATENT

## 备注

- C03 自 2026-12-12 改走 Fun ControlNet 原生补丁路线：ModelPatchLoader（name 取 models/model_patches 的文件名清单）加载 Qwen-Image-2.1-Fun-Controlnet-Union 检查点——本体按 state dict 键名 `control_img_in.weight`＋`control_blocks.0.img_mlp.out.weight` 识别该检查点并构建 QwenImage21FunControl；QwenImageDiffsynthControlnet 把补丁打到 model 上、输出打过补丁的 MODEL（槽位 0），KSampler 的 model 改接它，正负条件不经控制节点。strength 在该节点为必填（default 1.0），start_percent／end_percent／mask 为 optional（advanced）。第一代路线的 ControlNetLoader／ControlNetApplyAdvanced 两节保留在表内作存档，C03 图已不再引用。
- LTXVImgToVideo 输出：0=positive CONDITIONING、1=negative CONDITIONING、2=LATENT。第五程原图把槽位 1 误接 LTXVScheduler.latent 与 SamplerCustomAdvanced.latent_image，已修正为槽位 2；strength 补节点默认值 1.0。
- MiniMaxH3ImageToVideo 输出：0=CONDITIONING、1=LATENT；H3 图原接线经校验无误。
- SaveVideo 的 codec 是 hidden optional 输入（format 动态组合的子项），传 `codec: "h264"` 合法。
- TextEncodeQwenImage21 的 images 为 Autogrow 输入（可缺省），不在必填与类型校验内。
