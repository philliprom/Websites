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
    jens=dict(haut="#e9b08c", haare="kurz", haar="#c08a3e", brauen="#9a6a28", pulli="#64809c", kragen=None, hose="#3f4650", breite=.175, tiefe=.135, hoch=1.04, nase=(.030, .078), auge=.064, strick=0, zusatz=(krawatte("#3f8f86"), brille("#23262c", .070, .0068))),
    chefin=dict(haut="#c98a62", haare="dutt", haar="#2a1a12", pulli="#8a2f52", kragen="#8a2f52", breite=.182, tiefe=.148, hoch=1.07, nase=(.028, .046), auge=.062, strick=0, zusatz=(kette("#f3ead7", .0125, 15), rock("#3a2a3f"))),
    koll1=dict(haut="#8a5a3c", haare="locken", haar="#1d1512", pulli="#4a9b57", kragen="#2f6b3f", breite=.18, hoch=1.0, nase=(.034, .05)),
    koll2=dict(haut="#eeb089", haare="bob", haar="#d9b25a", pulli="#e0729a", kragen="#e0729a", breite=.175, hoch=.97, nase=(.027, .045), auge=.064),
    koll3=dict(haut="#d79a78", haare="kranz", haar="#7a7672", bart="schnurr", pulli="#c98a14", kragen="#efe7d6", breite=.21, tiefe=.16, bauch=.06, hoch=1.02, nase=(.045, .06), auge=.058),
    koll4=dict(haut="#a9714c", haare="zoepfe", haar="#2a1a12", pulli="#3f8fbf", kragen="#2f6f9f", breite=.17, hoch=.95, auge=.066),
    mutter=dict(haut="#e6a47c", haare="locken", haar="#6b4527", brauen="#4a2c1a", pulli="#3f8f86", kragen="#f3ead7", breite=.18, tiefe=.148, hoch=.93, nase=(.034, .05), auge=.066, zusatz=(kette("#e8b53a", .0125, 15), rock("#7a4a86"))),
    arzt=dict(haut="#d79a78", haare="kurz", haar="#33302e", bart="schnurr", bartfarbe="#33302e", pulli="#e4572c", kragen="#f2d13a", hose="#e4572c", breite=.205, tiefe=.155, hoch=1.06, nase=(.038, .056), strick=0, zusatz=(aufschrift("NOTARZT", "#fff6df", .235, .075, None, False, .30),)),
    nachbar=dict(haut="#e3a07a", haare="kranz", haar="#8d8a88", kopf=(.195, .188, .215), pulli="#5a7fb0", kragen="#f0e6d2", manschette="#f0e6d2", breite=.215, tiefe=.165, bauch=.07, hoch=1.0, nase=(.046, .06), auge=.058, zusatz=(rock("#5a7fb0"),)),
    moderator=dict(haut="#e6a47c", haare="kurz", haar="#1d1512", pulli="#e0a51f", kragen=None, hose="#1d1b22", breite=.195, tiefe=.15, hoch=1.06, nase=(.032, .058), auge=.066, strick=0, zusatz=(krawatte("#1d1b22", "#ffffff"),)),
    anker=dict(haut="#efb795", haare="bob", haar="#7a3b1e", pulli="#2f4f8a", kragen="#e9e6df", breite=.18, tiefe=.142, hoch=1.0, nase=(.027, .046), auge=.062, strick=0, zusatz=(kette("#e8b53a", .011, 13),)),
    kind1=dict(haut="#eeb089", haare="zoepfe", haar="#b3542a", pulli="#e2a21f", kragen="#c98a14", hose="#35507a", hoch=.68, auge=.074, nase=(.026, .036), breite=.175),
    kind2=dict(haut="#a9714c", haare="strubbel", haar="#1d1512", pulli="#4a9b57", kragen="#2f6b3f", hose="#5a4a3a", hoch=.64, auge=.074, nase=(.026, .036), breite=.175),
    schaffner=dict(haut="#e39a76", haare="kranz", haar="#5d5a57", bart="schnurr", bartfarbe="#5d5a57", pulli="#23406b", kragen="#c23a2e", hose="#1c2f4e", breite=.215, tiefe=.165, bauch=.06, hoch=1.04, nase=(.046, .06), auge=.060, strick=0, hut="kappe", hutfarbe="#23406b"),
    du_pj=dict(haare="strubbel", haar="#3b2314", pulli="#8db8dd", kragen="#f3ead7", manschette="#f3ead7", hose="#8db8dd", breite=.185, tiefe=.14, auge=.066),
    abg1=dict(haut="#8a5a3c", haare="locken", haar="#1d1512", pulli="#2f6b6b", kragen="#e9e6df", breite=.185, tiefe=.15, hoch=1.0, nase=(.036, .05), auge=.060, strick=0, zusatz=(kette("#f3ead7", .012, 15),)),
    abg2=dict(haut="#e6a47c", haare="kurz", haar="#8d8a88", bart="schnurr", bartfarbe="#8d8a88", pulli="#2b3240", kragen=None, breite=.21, tiefe=.165, bauch=.05, hoch=1.06, nase=(.044, .06), auge=.058, strick=0, zusatz=(krawatte("#c23a2e", "#f2f0ea"),)),
    abg3=dict(haut="#efb795", haare="dutt", haar="#b3542a", pulli="#6a3a6a", kragen="#6a3a6a", breite=.18, tiefe=.145, hoch=.97, nase=(.028, .046), auge=.062, strick=0, zusatz=(brille("#23262c", .066, .006),)),
)


def figur(name, wer=None, **mehr):
    return K.Figur(name, {**SPEC[wer or name], **mehr})
