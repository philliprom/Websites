"""Text der Aufnahme „erzaehler“ für die Wortzeiten (PROJEKT=<dieser Ordner> lautzeiten.py <aufnahme.wav>)"""
import importlib.util as _u
import os as _o
_s = _u.spec_from_file_location("ganze_geschichte", _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), "..", "..", "story.py"))
G = _u.module_from_spec(_s)
_s.loader.exec_module(G)
IDS, SAY, ZEILE, VORSATZ, NACHSATZ = [i for i in G.IDS if i not in G.FREMD], G.SAY, G.ZEILE, G.VORSATZ, G.NACHSATZ
