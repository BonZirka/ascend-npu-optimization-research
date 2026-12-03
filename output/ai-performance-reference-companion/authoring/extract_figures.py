"""Extract attributed source figures; keep rendering intermediates outside the vault."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import os
import shutil
import subprocess
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
VAULT = Path(os.environ.get("RESEARCH_VAULT", str(Path(__file__).resolve().parents[3])))
PDFTOPPM = os.environ.get("PDFTOPPM", "pdftoppm")

# Bounding boxes are relative to the visually inspected full source page.
# They preserve the complete figure; surrounding prose/captions are omitted.
FIGURES = [
    ("workflow-ir-figure7", "Agentic-Heterogeneous-Systems-2507.19635v1.pdf", 16, (125/1160,125/1500,1030/1160,725/1500), "Figure 7", "https://arxiv.org/abs/2507.19635v1"),
    ("flowcompile-figure1", "FlowCompile-2605.13647v1.pdf", 4, (200/1160,125/1500,960/1160,445/1500), "Figure 1", "https://arxiv.org/abs/2605.13647v1"),
    ("agent-jit-figure2", "Agent-JIT-Compilation-2605.21470v2.pdf", 2, (225/1160,120/1500,970/1160,485/1500), "Figure 2", "https://arxiv.org/abs/2605.21470v2"),
    ("agentpro-figure2", "AgentPRO-2611.00628v1.pdf", 4, (120/1391,190/1800,1270/1391,830/1800), "Figure 2", "https://arxiv.org/abs/2611.00628v1"),
    ("agentpro-figure4", "AgentPRO-2611.00628v1.pdf", 6, (115/1391,190/1800,1270/1391,1005/1800), "Figure 4", "https://arxiv.org/abs/2611.00628v1"),
    ("cake-figure1", "CAKE-2608.12629v1.pdf", 2, (185/1391,1120/1800,1205/1391,1537/1800), "Figure 1", "https://arxiv.org/abs/2608.12629v1"),
    ("cake-figure3", "CAKE-2608.12629v1.pdf", 4, (160/1391,165/1800,1240/1391,700/1800), "Figure 3", "https://arxiv.org/abs/2608.12629v1"),
    ("megakernel-figure1", "Megakernel-Boundaries-2610.35336v1.pdf", 1, (704/1391,935/1800,1287/1391,1223/1800), "Figure 1", "https://arxiv.org/abs/2610.35336v1"),
    ("megakernel-figure2", "Megakernel-Boundaries-2610.35336v1.pdf", 1, (704/1391,1355/1800,1287/1391,1577/1800), "Figure 2", "https://arxiv.org/abs/2610.35336v1"),
    ("megakernel-figure3", "Megakernel-Boundaries-2610.35336v1.pdf", 3, (100/1391,105/1800,680/1391,384/1800), "Figure 3", "https://arxiv.org/abs/2610.35336v1"),
]

def main():
    assets = ROOT / "assets"
    assets.mkdir(exist_ok=True)
    manifest = []
    with TemporaryDirectory(prefix="ai-reference-figures-") as tmp:
        rendered = {}
        for name, filename, page, box, label, url in FIGURES:
            key = (filename, page)
            if key not in rendered:
                source = VAULT / "attachments/papers" / filename
                dest = Path(tmp) / f"page-{len(rendered)}"
                subprocess.run([PDFTOPPM,"-f",str(page),"-l",str(page),"-singlefile","-scale-to","3000","-png",str(source),str(dest)],check=True)
                rendered[key] = Image.open(dest.with_suffix(".png"))
            image = rendered[key]
            x1,y1,x2,y2 = box
            image.crop((round(x1*image.width),round(y1*image.height),round(x2*image.width),round(y2*image.height))).save(assets / f"{name}.png")
            manifest.append({"asset":f"{name}.png","source":f"attachments/papers/{filename}","pdf_page":page,"figure":label,"url":url,"crop_normalized":box,"change":"Surrounding page content cropped; figure content unchanged."})
    hyperloom = Path(os.environ.get("HYPERLOOM_SOURCE", "/private/tmp/hyperloom-audit-20261202"))
    shutil.copy2(hyperloom/"docs/images/Hyperloom_optimization_loop.png",assets/"hyperloom-route.png")
    manifest.append({"asset":"hyperloom-route.png","url":"https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/docs/images/Hyperloom_optimization_loop.png","change":"Original documentation image, unchanged."})
    for asset,url in [
        ("tilert-workers.png","https://www.tilert.ai/blog/figures/heterogeneous_worker_virtualization.png"),
        ("tilert-vllm.png","https://www.tilert.ai/blog/figures/tilert_vllm_pd_architecture_light.png")]:
        if not (assets/asset).exists():
            raise FileNotFoundError(f"Fetch the attributed original public image first: {url}")
        manifest.append({"asset":asset,"url":url,"reviewed":"2026-12-03","change":"Original public article image, unchanged."})
    (ROOT/"authoring/figure-sources.json").write_text(json.dumps(manifest,indent=2)+"\n")
    print(f"Prepared {len(manifest)} source figures.")

if __name__ == "__main__":
    main()
