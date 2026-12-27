"""Besetzung: alle Figuren als Knetfiguren (eigene Entwürfe)."""
import figur as K
from figur import aufschrift, brille, kette, krawatte, robe, rock, weste

TEX = __file__.rsplit("/", 1)[0] + "/build/tex/"
SPEC = dict(
    du=dict(haare="strubbel", haar="#3b2314", pulli="#e2a21f", kragen="#c98a14", hose="#35507a", breite=.185, tiefe=.14, auge=.066),
    oma=dict(haut="#efb795", haare="locken", haar="#d9d6d2", kopf=(.18, .175, .195), kinn=(.16, .15, .11), nase=(.03, .042), pulli="#a886c9", kragen="#f3ead7", breite=.17, tiefe=.145, hoch=.86, brauen="#c9c5c0", braue_d=.012,
             auge=.055, zusatz=(brille("#7a4fa0", .066), kette(), rock("#6d5a86")), hueft=.42),
    bernd=dict(haut="#e89c74", haare="kranz", haar="#6b4527", kopf=(.20, .19, .225), kinn=(.195, .18, .14), backen=.072, nase=(.052, .062), nase_rot=True, bart="schnurr", bartfarbe="#6b4527", pulli="#c23a2e", kragen="#f0e6d2", manschette="#f0e6d2", pullibild=TEX + "pulli.png", wieder=(4, 1),
               breite=.235, tiefe=.18, bauch=.12, hoch=1.1, arm=.062, auge=.057, hose="#5a4a3a"),
    gabi=dict(haut="#eeb089", haare="bob", haar="#b3542a", pulli="#d94b86", kragen="#d94b86", breite=.185, tiefe=.15, hoch=.97, auge=.062, lippen="#c23b4a", nase=(.028, .044), zusatz=(kette("#e8b53a", .014, 15), rock("#5a2a55"))),
    sek=dict(haut="#e3a07a", pulli="#2c333d", kragen="#2c333d", hose="#23282f", schuhe="#14161a", hand="#1b1e23", breite=.215, tiefe=.16, hoch=1.1, arm=.06, hut="helm", zusatz=(weste("#171b21"), aufschrift("SEK", "#f2f2f2", .30, .085))),
    kommissar=dict(haut="#dca079", haare="kurz", haar="#5d5a57", pulli="#8a7352", kragen="#8a7352", hose="#4b4740", bart="kinnbart", breite=.20, tiefe=.15, hoch=1.05, nase=(.036, .06), zusatz=(krawatte("#7a2430"),), strick=0),
    richterin=dict(haut="#d79a78", haare="dutt", haar="#8d8a88", pulli="#1d1b22", kragen=None, breite=.19, tiefe=.15, hoch=1.02, zusatz=(robe, brille("#c9a24a", .062, .005)), nase=(.028, .05), strick=0, auge=.056),
    knacki=dict(haut="#c98660", kopf=(.205, .195, .22), kinn=(.205, .185, .15), backen=.05, bart="voll", bartfarbe="#2a1a12", haar="#2a1a12", nase=(.05, .055), pulli="#e07a2c", kragen="#e07a2c", hose="#e07a2c", breite=.27, tiefe=.20, bauch=.05, hoch=1.22, arm=.078, braue_d=.022, auge=.052),
    du_alt=dict(haare="strubbel", haar="#5b5049", bart="voll", bartfarbe="#5b5049", pulli="#e07a2c", kragen="#e07a2c", hose="#e07a2c", breite=.175, tiefe=.135, auge=.066),
    bernd_alt=dict(haut="#e89c74", haare="kranz", haar="#b9b4ae", kopf=(.20, .19, .225), kinn=(.195, .18, .14), backen=.072, nase=(.052, .062), nase_rot=True, bart="schnurr", bartfarbe="#b9b4ae", pulli="#c23a2e", kragen="#f0e6d2", manschette="#f0e6d2",
                   pullibild=TEX + "pulli.png", wieder=(4, 1), breite=.235, tiefe=.18, bauch=.12, hoch=1.1, arm=.062, auge=.057, hose="#5a4a3a", hut=["muetze", "party"], hutfarbe="#2f5d8a"),
)


def figur(name, wer=None, **mehr):
    return K.Figur(name, {**SPEC[wer or name], **mehr})
