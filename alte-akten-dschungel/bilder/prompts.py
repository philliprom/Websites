"""Fall 06: Bildbeschreibungen für FLUX.2-klein-4B (Symbolbilder, keine echten Personen, keine Marken, keine Schrift).
Menschen nur von hinten oder als Umriss, keine Verletzungen, keine Toten. Flugzeug, Absturz, Sitzreihe und Karte kommen aus dem 3D-Modell."""
STIL = (" Photorealistic cinematic film still, dramatic low-key lighting, deep blacks, high contrast, fine detail, sharp focus,"
        " vertical composition. No text, no letters, no logos.")
P = {
 # Sturz und Himmel
 "dach": "Straight top-down aerial view from very high above of a dense wild rainforest canopy filling the whole frame, thousands of round tree crowns of many different sizes and brightness, thin mist between the trees, no river, no road, no buildings, strong side light with deep shadows between the crowns.",
 "wolken": "Inside a gigantic dark thunderstorm cloud high in the sky, towering turbulent black and white clouds glowing from inside with lightning, deep canyon between the clouds, no ground, no aircraft, no people.",
 "gewitter": "A very small old four-engine propeller airliner with straight wings seen from far away flying toward a gigantic black thunderstorm cloud tower above an endless rainforest, lightning glowing inside the cloud, immense scale, last sunlight on the plane.",
 # Heiligabend 1971
 "flughafen": "An old shiny metal four-engine propeller airliner of the nineteen sixties without any markings parked on a wet airport apron, a long line of passengers in clothes of 1971 with hats, suitcases and wrapped Christmas presents walking toward the boarding stairs, all seen from behind, hazy morning light, reflections on the wet ground.",
 "treppe": "Passengers in clothes of 1971 seen from behind climbing the steep boarding stairs into the open bright door of an old propeller airliner, a man carries a big wrapped Christmas present with a ribbon, strong backlight, a huge propeller next to them.",
 "kabine": "Inside the narrow cabin of a nineteen sixties propeller airliner, all rows full of passengers seen from behind, small windows with bright daylight, open overhead racks with hats, bags and wrapped Christmas presents, a small Christmas star hanging at the front wall.",
 "fenster": "A teenage girl with long blond hair in a simple light summer dress with short sleeves seen from behind sitting at the small window of an old airliner and looking out at dark towering storm clouds, next to her sits her mother with short dark hair, also seen from behind, cold light from the window on their hair.",
 "forscher": "A man with a hat and a woman scientist seen from behind standing on the veranda of a simple wooden research hut in the middle of the rainforest, in front of them a table with notebooks, glass jars, a microscope, bird feathers and an oil lamp, huge trees and morning mist outside.",
 "abschluss": "A festive school graduation ball in 1971, teenage girls in long white dresses and boys in dark suits seen from behind dancing in a big hall decorated with paper garlands, stars and a mirror ball, light rays through the haze.",
 "vater": "A man with a hat seen from behind sitting at night in a wooden jungle hut and speaking into the microphone of an old radio transmitter with glowing dials, one oil lamp with moths flying around it, a big map and drawings of birds on the wall, black rainforest outside the window.",
 "propeller": "Extreme low angle close-up of two huge four-blade propellers and the straight wing of an old airliner in heavy rain under a black sky, wet shiny riveted metal, threatening mood, nobody around.",
 # Gewitter
 "fluegel": "View through the small rain-covered window of an old propeller airliner onto the wing with two running propeller engines in the middle of a black thunderstorm, giant lightning bolts in the clouds behind the wing, raindrops running down the glass, dark cabin wall around the window.",
 "haende": "Extreme close-up of the hands of a mother and her daughter holding each other tightly on an airplane armrest in a dark cabin, a flash of lightning from the window lights the fingers from the side.",
 "panik": "Dark narrow airplane cabin of the nineteen sixties during extreme turbulence, tilted camera, passengers seen from behind duck and hold on to the seats in front of them, hard flashes of light through the small windows on one side, loose papers flying through the air.",
 # Der nächste Morgen
 "aufwachen": "View straight up from the floor of a dense dark rainforest to the far away tree crowns, bright sunbeams breaking through a hole in the canopy, mist, huge wet leaves and ferns at the edges of the frame, seen by someone lying on the ground.",
 "roentgen": "Medical X-ray image of a human shoulder and upper chest with a clearly broken collarbone, glowing white bones on a black background, light box, high contrast.",
 "brille": "Extreme close-up of broken old eyeglasses with a cracked lens lying on wet leaves and mud on the rainforest floor, water drops, a small beetle, one sunbeam from the side.",
 "schuh": "A single old-fashioned white leather girl's sandal of the year 1971 with thin straps and a small metal buckle, lying alone on its side in the mud between big wet leaves on the dark rainforest floor, a line of ants, water drops, one sunbeam from above.",
 "urwald": "A tiny girl in a simple light knee-length dress seen from behind standing alone between gigantic rainforest trees with huge buttress roots, long hanging lianas, mist, a few sunbeams, overwhelming scale.",
 # Suche
 "suchflug": "Aerial view from high above over an endless dense rainforest canopy reaching to the horizon without any gap, one small old propeller search plane flying low above the tree tops seen from behind and above, mist between the crowns, low evening sun.",
 "kronen": "View from the dark rainforest floor up through a dense net of black leaves, branches and lianas, only one tiny gap in the canopy with bright sky and the small dark silhouette of an old airplane flying past.",
 # Bach
 "vaterkind": "A man with a hat and a little girl with two blond braids and rubber boots seen from behind walking hand in hand along a small stream in the rainforest, he points at the flowing water, warm sunbeams, mist.",
 "bach": "A small clear stream flowing over stones and roots through a dark dense rainforest, bright reflections on the moving water, ferns and lianas on both sides, mist, low camera just above the water surface.",
 "fluss": "Aerial view of a long winding river cutting through an endless dark rainforest at dusk, the bright shining water surface forms big curves up to the horizon, mist above the trees.",
 "waten": "A teenage girl in a simple dirty light knee-length dress seen from behind wading through a shallow stream in the middle of a dark rainforest, holding a long stick, giant trees and lianas on both sides, mist, sunbeams, reflections on the water.",
 "nacht": "The rainforest at night in heavy rain, a teenage girl with long blond hair in a simple light summer dress with short sleeves, seen from behind, small in the picture, sitting huddled with her arms around her knees between the gigantic roots of a huge tree, giant wet leaves above her like a roof, cold moonlight through the rain, darkness all around.",
 "bonbons": "Close-up of the slender open palm of a teenage girl with fair skin and a little mud on the fingers, holding five small wrapped candies in shiny colorful paper, rain drops, wet dark rainforest leaves in the background.",
 # Hütte
 "boot": "An old wooden boat with a small outboard motor tied with a rope to the muddy bank of a wide river in the rainforest at dusk, mist above the water, reflections, roots on the bank, nobody around.",
 "huette": "A small simple hut with a palm leaf roof and open sides standing on a river bank at the edge of a dark rainforest at dusk, a narrow muddy path leads up to it, a wooden boat on the shore, mist, nobody around.",
 "kanister": "An old dented metal fuel canister and a rubber hose standing on the wooden floor inside a palm leaf hut, stripes of light through the leaf walls, dust in the air, ropes and an outboard motor behind it.",
 "verband": "A teenage girl with long blond hair in a simple light summer dress with short sleeves, seen from behind, sitting on the wooden floor inside a palm leaf hut and wrapping a strip of white cloth around her left upper arm, an old dented metal fuel canister stands next to her, stripes of warm evening light fall through the palm leaf wall, dust in the air.",
 "hund": "A man with a hat seen from behind kneeling on the veranda of a wooden jungle house and gently bandaging the leg of a big brown dog, an oil lamp and a small bottle on the floor, dark rainforest behind.",
 "arbeiter": "Three forest workers with straw hats, ropes and paddles seen from behind stopping in surprise on a muddy path in front of a small palm leaf hut in the rainforest, in the dark hut stands the pale silhouette of a person, strong backlight and mist.",
 "goettin": "Ancient legend: a mysterious pale female water spirit with extremely long blond hair and a long flowing white robe rising out of a dark jungle river at night, seen from behind, glowing mist and light around her, two river dolphins jumping out of the water beside her, full moon.",
 "kanu": "A long wooden canoe glides over a wide rainforest river at sunrise, seen from behind and slightly above: in the middle sits a teenage girl with long blond hair and a light blanket around her shoulders, in front of her a man with a straw hat paddles, dry wooden boat floor with ropes and baskets, golden light, mist above the water, reflections, all seen from behind.",
 # Heute
 "biologin": "A woman scientist with a hat, a backpack and a headlamp seen from behind standing at night in the rainforest and looking up at dozens of bats flying around a gigantic tree, the light beam cuts through the mist.",
 "station": "A wooden research station with several simple huts on stilts in a small clearing in the middle of the rainforest, one gigantic tree towers above everything, warm light in the windows at dusk, mist, fireflies.",
}
