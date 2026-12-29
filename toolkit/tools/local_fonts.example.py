"""Font file locations on this computer. scripts/install.py --fonts writes the real .tools/local_fonts.py."""
import os
_F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".assets", "fonts")
FONT_BOLD = os.path.join(_F, "NotoSans-Variable.ttf")        # older looks only
FONT_GEO_BOLD = os.path.join(_F, "NotoSans-Variable.ttf")    # older looks only
FONT_KN_BOLD = os.path.join(_F, "NotoSansKannada-Variable.ttf")  # bilingual look only
