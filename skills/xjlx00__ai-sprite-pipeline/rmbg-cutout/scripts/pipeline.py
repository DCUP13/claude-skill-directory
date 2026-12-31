"""RMBG-2.0 变体（也可在清单里用 model_preset 选 BiRefNet 的对照模型）。

算法实现与 skills/birefnet-hr-cutout/scripts/ 共用；清单不写 model_preset 时默认 rmbg。
注意：RMBG-2.0 权重是 BRIA 的 CC BY-NC 4.0 非商用许可，商用需另购授权。
"""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
shared = Path(__file__).resolve().parents[2] / 'birefnet-hr-cutout' / 'scripts'
sys.path.insert(0, str(shared))
import pipeline  # noqa: E402

if __name__ == '__main__':
    pipeline.main()
