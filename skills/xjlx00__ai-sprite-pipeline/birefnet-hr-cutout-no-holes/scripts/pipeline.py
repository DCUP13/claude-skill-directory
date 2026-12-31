"""BiRefNet-HR 变体：外侧背景照常清理，但关闭身体内部封闭区域的自动补漏。

用法与 skills/birefnet-hr-cutout/scripts/pipeline.py 完全相同，算法实现也是同一份。
"""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
shared = Path(__file__).resolve().parents[2] / 'birefnet-hr-cutout' / 'scripts'
sys.path.insert(0, str(shared))
import pipeline  # noqa: E402

if __name__ == '__main__':
    pipeline.main(default_preset='birefnet_hr', closed_region_repair=False)
