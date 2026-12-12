#!/usr/bin/env python3
"""第 7 本 runs-colab 的 ComfyUI 工作流图机械校验器。

用途：对 notebook 里构建的每张 ComfyUI API 图做静态校验——
  1. 节点类在模式表内（未知类报错）；
  2. 必填输入齐全（按模式表的 required 集）；
  3. 输入名合法（不在 required/optional 内的输入名报错）；
  4. 连线引用的节点存在、槽位不越界；
  5. 连线两端类型一致（源节点输出类型 == 目标输入声明类型）；
  6. 套接字类型输入（MODEL/CLIP/VAE/CONDITIONING/LATENT/IMAGE/…）
     必须以连线形式给出，不得填字面量。

模式表来源（一手，2026-12-12 提取）：
  - ComfyUI 本体提交 35415aed11de69d5aee991790e29648e3dabfacd
    （notebook 环境准备格克隆 master 的实际提交，第三/五程归档登记；
    节点定义取自该提交的 nodes.py 与 comfy_extras/nodes_*.py 源码；
    ModelPatchLoader 与 QwenImageDiffsynthControlnet 取自该提交的
    comfy_extras/nodes_model_patch.py，2026-12-12 C03 改走 Fun
    ControlNet 原生补丁路线时补入）。
  - ComfyUI-GGUF 提交 6ea2651e7df66d7585f6ffee804b20e92fb38b8a（nodes.py）。
  - TextEncodeQwenImage21 取自 Drive 导出包 workflow/nodes_qwen.py
    （环境准备格装入 custom_nodes 的同一文件）。
  V3 模式（define_schema）口径：inputs 中未标 optional=True 的输入
  一律必填——含带 default 的（如 LTXVImgToVideo.strength，第五程
  实跑被 ComfyUI 校验以「缺必填输入」拒绝，与此口径一致）。
  人读版模式表见同目录 comfy-node-schema.md（由本表生成，勿手改）。

用法：python3 validate_graphs.py [--verbose]
退出码：0 = 全部图通过；1 = 有问题（逐条打印）。
"""
import ast
import copy
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

# ---------------------------------------------------------------- 模式表
# required / optional: {输入名: 类型}；outputs: [类型, ...]（按槽位序）。
# COMBO 表示枚举/文件名等字面量输入（不接连线）。
SCHEMA = {
    # ---- ComfyUI 本体 nodes.py（V1 INPUT_TYPES） ----
    "UNETLoader": {
        "required": {"unet_name": "COMBO", "weight_dtype": "COMBO"},
        "optional": {},
        "outputs": ["MODEL"]},
    "CLIPLoader": {
        "required": {"clip_name": "COMBO", "type": "COMBO"},
        "optional": {"device": "COMBO"},
        "outputs": ["CLIP"]},
    "VAELoader": {
        "required": {"vae_name": "COMBO"},
        "optional": {},
        "outputs": ["VAE"]},
    "KSampler": {
        "required": {"model": "MODEL", "seed": "INT", "steps": "INT",
                     "cfg": "FLOAT", "sampler_name": "COMBO",
                     "scheduler": "COMBO", "positive": "CONDITIONING",
                     "negative": "CONDITIONING", "latent_image": "LATENT",
                     "denoise": "FLOAT"},
        "optional": {},
        "outputs": ["LATENT"]},
    "VAEDecode": {
        "required": {"samples": "LATENT", "vae": "VAE"},
        "optional": {},
        "outputs": ["IMAGE"]},
    "SaveImage": {
        "required": {"images": "IMAGE", "filename_prefix": "STRING"},
        "optional": {},
        "outputs": ["IMAGE"]},
    "LoadImage": {
        "required": {"image": "COMBO"},
        "optional": {},
        "outputs": ["IMAGE", "MASK"]},
    "CLIPTextEncode": {
        "required": {"text": "STRING", "clip": "CLIP"},
        "optional": {},
        "outputs": ["CONDITIONING"]},
    "ControlNetLoader": {
        "required": {"control_net_name": "COMBO"},
        "optional": {},
        "outputs": ["CONTROL_NET"]},
    "ControlNetApplyAdvanced": {
        "required": {"positive": "CONDITIONING", "negative": "CONDITIONING",
                     "control_net": "CONTROL_NET", "image": "IMAGE",
                     "strength": "FLOAT", "start_percent": "FLOAT",
                     "end_percent": "FLOAT"},
        "optional": {"vae": "VAE"},
        "outputs": ["CONDITIONING", "CONDITIONING"]},
    "LoraLoaderModelOnly": {
        "required": {"model": "MODEL", "lora_name": "COMBO",
                     "strength_model": "FLOAT"},
        "optional": {},
        "outputs": ["MODEL"]},
    # ---- comfy_extras/nodes_model_patch.py（V1 INPUT_TYPES） ----
    "ModelPatchLoader": {
        "required": {"name": "COMBO"},
        "optional": {},
        "outputs": ["MODEL_PATCH"]},
    "QwenImageDiffsynthControlnet": {
        # strength 在 required 内（default 1.0）；start/end_percent 与
        # mask 在 optional 内（advanced），C03 图显式给 start/end。
        "required": {"model": "MODEL", "model_patch": "MODEL_PATCH",
                     "vae": "VAE", "image": "IMAGE", "strength": "FLOAT"},
        "optional": {"mask": "MASK", "start_percent": "FLOAT",
                     "end_percent": "FLOAT"},
        "outputs": ["MODEL"]},
    # ---- ComfyUI-GGUF nodes.py ----
    "UnetLoaderGGUF": {
        "required": {"unet_name": "COMBO"},
        "optional": {},
        "outputs": ["MODEL"]},
    "CLIPLoaderGGUF": {
        "required": {"clip_name": "COMBO", "type": "COMBO"},
        "optional": {},
        "outputs": ["CLIP"]},
    # ---- comfy_extras/nodes_custom_sampler.py（V3 define_schema） ----
    "SamplerCustomAdvanced": {
        "required": {"noise": "NOISE", "guider": "GUIDER",
                     "sampler": "SAMPLER", "sigmas": "SIGMAS",
                     "latent_image": "LATENT"},
        "optional": {},
        "outputs": ["LATENT", "LATENT"]},
    "CFGGuider": {
        "required": {"model": "MODEL", "positive": "CONDITIONING",
                     "negative": "CONDITIONING", "cfg": "FLOAT"},
        "optional": {},
        "outputs": ["GUIDER"]},
    "BasicGuider": {
        "required": {"model": "MODEL", "conditioning": "CONDITIONING"},
        "optional": {},
        "outputs": ["GUIDER"]},
    "BasicScheduler": {
        "required": {"model": "MODEL", "scheduler": "COMBO",
                     "steps": "INT", "denoise": "FLOAT"},
        "optional": {},
        "outputs": ["SIGMAS"]},
    "RandomNoise": {
        "required": {"noise_seed": "INT"},
        "optional": {},
        "outputs": ["NOISE"]},
    "KSamplerSelect": {
        "required": {"sampler_name": "COMBO"},
        "optional": {},
        "outputs": ["SAMPLER"]},
    # ---- comfy_extras/nodes_lt.py（V3） ----
    "LTXVConditioning": {
        "required": {"positive": "CONDITIONING", "negative": "CONDITIONING",
                     "frame_rate": "FLOAT"},
        "optional": {},
        "outputs": ["CONDITIONING", "CONDITIONING"]},
    "LTXVImgToVideo": {
        # strength 在 V3 模式里未标 optional，即必填（default 1.0）。
        "required": {"positive": "CONDITIONING", "negative": "CONDITIONING",
                     "vae": "VAE", "image": "IMAGE", "width": "INT",
                     "height": "INT", "length": "INT", "batch_size": "INT",
                     "strength": "FLOAT"},
        "optional": {},
        "outputs": ["CONDITIONING", "CONDITIONING", "LATENT"]},
    "LTXVScheduler": {
        "required": {"steps": "INT", "max_shift": "FLOAT",
                     "base_shift": "FLOAT", "stretch": "BOOLEAN",
                     "terminal": "FLOAT"},
        "optional": {"latent": "LATENT"},
        "outputs": ["SIGMAS"]},
    # ---- comfy_extras/nodes_minimax_h3.py（V3） ----
    "MiniMaxH3ImageToVideo": {
        "required": {"clip": "CLIP", "vae": "VAE", "prompt": "STRING",
                     "width": "INT", "height": "INT", "length": "INT"},
        "optional": {"first_frame": "IMAGE", "last_frame": "IMAGE"},
        "outputs": ["CONDITIONING", "LATENT"]},
    # ---- comfy_extras/nodes_video.py / nodes_audio.py（V3） ----
    "VAEDecodeAudio": {
        "required": {"samples": "LATENT", "vae": "VAE"},
        "optional": {},
        "outputs": ["AUDIO"]},
    "CreateVideo": {
        "required": {"images": "IMAGE", "fps": "FLOAT"},
        "optional": {"audio": "AUDIO", "bit_depth": "COMBO",
                     "color_space": "COMBO", "chroma_subsampling": "COMBO",
                     "codec": "COMBO"},
        "outputs": ["VIDEO"]},
    "SaveVideo": {
        "required": {"video": "VIDEO", "filename_prefix": "STRING",
                     "format": "COMBO"},
        # codec 为该节点的 hidden optional 输入（动态组合子项）。
        "optional": {"codec": "COMBO"},
        "outputs": ["VIDEO"]},
    "SaveAudioMP3": {
        "required": {"audio": "AUDIO", "filename_prefix": "STRING",
                     "quality": "COMBO"},
        "optional": {},
        "outputs": ["AUDIO"]},
    # ---- Drive 导出包 nodes_qwen.py（V3，自维护节点） ----
    "TextEncodeQwenImage21": {
        "required": {"clip": "CLIP", "prompt": "STRING",
                     "negative_prompt": "STRING", "resolution": "INT"},
        # images 为 Autogrow 输入（可缺省），不列入必填/类型校验。
        "optional": {"vae": "VAE", "width": "INT", "height": "INT"},
        "outputs": ["CONDITIONING", "CONDITIONING", "LATENT"]},
}

SOCKET_TYPES = {"MODEL", "CLIP", "VAE", "CONDITIONING", "LATENT", "IMAGE",
                "MASK", "NOISE", "GUIDER", "SAMPLER", "SIGMAS",
                "CONTROL_NET", "MODEL_PATCH", "AUDIO", "VIDEO"}


def _is_link(v):
    return (isinstance(v, (list, tuple)) and len(v) == 2
            and isinstance(v[0], str) and isinstance(v[1], int))


def validate_graph(graph, label="graph"):
    """返回问题列表（空 = 通过）。"""
    problems = []
    for nid, node in graph.items():
        ct = node.get("class_type")
        if ct not in SCHEMA:
            problems.append(f"[{label}] 节点 {nid}: 未知节点类 {ct!r}"
                            "（不在模式表内）")
            continue
        spec = SCHEMA[ct]
        declared = dict(spec["required"])
        declared.update(spec["optional"])
        inputs = node.get("inputs", {})
        for name in spec["required"]:
            if name not in inputs:
                problems.append(
                    f"[{label}] 节点 {nid} ({ct}): 缺必填输入 {name!r}")
        for name, val in inputs.items():
            if name not in declared:
                problems.append(
                    f"[{label}] 节点 {nid} ({ct}): 未知输入 {name!r}"
                    "（模式表无此输入）")
                continue
            want = declared[name]
            if _is_link(val):
                src_id, slot = val
                if src_id not in graph:
                    problems.append(
                        f"[{label}] 节点 {nid} ({ct}) 输入 {name!r}: "
                        f"连线引用不存在的节点 {src_id!r}")
                    continue
                src_ct = graph[src_id].get("class_type")
                if src_ct not in SCHEMA:
                    continue  # 源节点未知类已在上文报过
                outs = SCHEMA[src_ct]["outputs"]
                if slot >= len(outs):
                    problems.append(
                        f"[{label}] 节点 {nid} ({ct}) 输入 {name!r}: "
                        f"槽位 {slot} 越界（{src_ct} 只有 {len(outs)} 个输出）")
                    continue
                got = outs[slot]
                if got != want:
                    problems.append(
                        f"[{label}] 节点 {nid} ({ct}) 输入 {name!r}: "
                        f"类型错位——需要 {want}，连线来自节点 {src_id} "
                        f"({src_ct}) 槽位 {slot}，其类型为 {got}")
            elif want in SOCKET_TYPES:
                problems.append(
                    f"[{label}] 节点 {nid} ({ct}) 输入 {name!r}: "
                    f"套接字类型 {want} 必须用连线给出，现为字面量 {val!r}")
    return problems


# ---------------------------------------------------------------- 图收集
def collect_graphs():
    """从 gen_notebooks7.py 的源头构建五张图（与 notebook 运行时同源）。"""
    import gen_notebooks7 as G

    ns = {}
    exec(G.Q21_GRAPH_FN, ns)
    build_q21 = ns["build_q21_graph"]
    q21 = build_q21("p", "n", 42, 25, 1.0, "euler", "simple",
                    1024, 1024, "stub")

    # C03：在 q21 图上加 Fun 补丁三节点并改接 KSampler 的 model
    # （与 gen_notebooks7.py C03_MAIN 的改图代码逐行对应；补丁路线
    # 不动正负条件）。
    c03 = copy.deepcopy(q21)
    c03["9"] = {"class_type": "ModelPatchLoader",
                "inputs": {"name": "stub.safetensors"}}
    c03["11"] = {"class_type": "LoadImage",
                 "inputs": {"image": "c03_control_canny.png"}}
    c03["10"] = {"class_type": "QwenImageDiffsynthControlnet",
                 "inputs": {"model": ["1", 0], "model_patch": ["9", 0],
                            "vae": ["3", 0], "image": ["11", 0],
                            "strength": 0.7, "start_percent": 0.0,
                            "end_percent": 0.8}}
    c03["6"]["inputs"]["model"] = ["10", 0]

    # C05 评估图：q21 图加 LoraLoaderModelOnly 并改接 KSampler 的 model
    # （与 C05 评估段 render() 的改图代码对应）。
    c05 = copy.deepcopy(q21)
    c05["9"] = {"class_type": "LoraLoaderModelOnly",
                "inputs": {"model": ["1", 0], "lora_name": "stub.safetensors",
                           "strength_model": 1.0}}
    c05["6"]["inputs"]["model"] = ["9", 0]

    # C06 两张图：C06_MAIN 源码里的两个 graph = {...} 字面量，
    # 以 C06_PARAMS 为名字空间求值（与运行时构建同值）。
    tree = ast.parse(G.C06_MAIN)
    dicts = [n.value for n in ast.walk(tree)
             if isinstance(n, ast.Assign)
             and any(isinstance(t, ast.Name) and t.id == "graph"
                     for t in n.targets)
             and isinstance(n.value, ast.Dict)]
    assert len(dicts) == 2, f"C06_MAIN 应有 2 张图字面量，实得 {len(dicts)}"
    env = {"PARAMS": G.C06_PARAMS}
    ltx = eval(compile(ast.Expression(dicts[0]), "<ltx>", "eval"), env)
    h3 = eval(compile(ast.Expression(dicts[1]), "<h3>", "eval"), env)

    return {
        "q21 (ch02/ch04 共用 build_q21_graph)": q21,
        "c03 (ch05 ControlNet)": c03,
        "c05-eval (ch07 LoRA 评估)": c05,
        "ltx (ch11 LTX-2.5 主线)": ltx,
        "h3 (ch11 MiniMax H3 对照)": h3,
    }


def main():
    verbose = "--verbose" in sys.argv
    graphs = collect_graphs()
    bad = 0
    for label, g in graphs.items():
        probs = validate_graph(g, label)
        if probs:
            bad += 1
            print(f"FAIL {label}: {len(probs)} 项")
            for p in probs:
                print("   ", p)
        else:
            n_links = sum(1 for node in g.values()
                          for v in node["inputs"].values() if _is_link(v))
            print(f"OK   {label}: {len(g)} 节点 / {n_links} 条连线全过")
            if verbose:
                for nid, node in g.items():
                    print(f"     {nid}: {node['class_type']}")
    print("结论：", "全部通过" if bad == 0 else f"{bad} 张图有问题")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
