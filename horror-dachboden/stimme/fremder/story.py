"""Text der Aufnahme „fremder“ für die Wortzeiten (PROJEKT=<dieser Ordner> lautzeiten.py <aufnahme.wav>)"""
import importlib.util as _u
import os as _o
_s = _u.spec_from_file_location("ganze_geschichte", _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), "..", "..", "story.py"))
G = _u.module_from_spec(_s)
_s.loader.exec_module(G)
IDS, SAY, ZEILE, VORSATZ, NACHSATZ = list(G.FREMD), G.SAY, G.ZEILE, "Hallo?", "Bitte!"
