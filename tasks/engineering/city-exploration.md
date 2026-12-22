# City exploration

PM 06 tracks playable locations with the CTO. Each city ticket has an entrance, a named interior and an exit that reconnects to the street. PM 10 tracks whether a first-time visitor can find and use them. The CO reviews both before updating the local game.

## Accepted in the local release

| Ticket | Owner and reviewer | Delivery | Acceptance |
|---|---|---|---|
| PLACES-SEOUL | City artist · CTO | Open a pottery studio on Kiln Street with a kiln, glazed moon jars and a potter's wheel. | Reach the display from both team spawns, pass the kiln and return through the north gate. |
| PLACES-MELBOURNE | City artist · CTO | Open Feather Press behind the painted lane, with its platen press, type case and original posters. | Walk in from the shopfront and leave through the delivery door with each team. |
| FIELD-JOURNAL | Web client · PM 10 | Give Explore visitors a clue and a stamp for entering each of five places. Save discoveries on this browser. | Walk into the interior, earn once, revisit and reload. The entrance shortcut alone must leave the stamp unearned. |
| EXPLORE-TOUCH | Web client · PM 10 | Let touchscreen players walk and turn in Explore using visible controls. | Walk into a place using touch, turn while walking and release or cancel input to stop. |

Two independent players reached the new interiors, left by the second doors and observed each other at all 17 shared stops. The five cities together passed 43 shared stops. In Explore, one visitor filled the five-place journal on foot and retained all five stamps after reloading. Touch checks used Chromium's touch emulation. [Workshop photographs](../../game/verification/arda-cities/field-journal/workshops.jpg) · [Completed journal](../../game/verification/arda-cities/field-journal/journal.jpg) · [Playtest results](../../game/verification/arda-cities/field-journal/playtest.json)

## Harbour and market workshops

| Ticket | Owner | Player experience and first check |
|---|---|---|
| PLACES-CAPE-TOWN | City artist · PM 06 | Add a sail-repair loft on the harbour. Enter from the quay, find the stitched sail, then leave by the market lane. Check that the two ramps meet the floor. |
| PLACES-MONTREAL | City artist · PM 06 | Open a winter bicycle workshop off the market. Use the repair stand as the landmark and check passage from both sides with two players. |
| PLACES-MARRAKESH | City artist · PM 06 | Build a shaded dye courtyard with drying fabric and a second exit. Check that the cloth and vats leave the intended path visible from eye height. |
| JOURNAL-RETURN | Web client · PM 10 | Help a returning visitor choose an undiscovered destination from the journal. Check keyboard and touch entry and the return to the lobby. |
| EXPLORE-POSTCARD | Web client · PM 10 | Save a local PNG of the visitor's camera view with the city name. Open the download, compare it with the canvas and check the caption again after changing cities. |

All five tickets shipped. In three invited games both clients agreed on each player's position at 32 shared stops. The Cape Town check also measured the quay ramp, loft, landing and market ramp at nine points. A returning browser kept its earlier stamps, and a new browser earned all eight on foot using the journal to travel. An invited guest visited another city, returned to the original lobby and joined the host in the correct round. A Cape Town postcard downloaded from the local player server preserved every pixel of the camera frame. [Workshop photographs](../../game/verification/arda-cities/harbour-workshops/workshops.jpg) · [Original PNG postcard](../../game/verification/arda-cities/harbour-workshops/quay-sail-loft.png) · [Playtest results](../../game/verification/arda-cities/harbour-workshops/playtest.json)

## Stations and street signs

| Ticket | Owner | Player experience and first check |
|---|---|---|
| PLACES-YEREVAN | City artist · PM 06 | Open a station clock repairer's room facing the market. Use a clock face on the bench as the journal landmark. Walk through from the station and leave by the clockmaker's side door. |
| PLACES-LISBON | City artist · PM 06 | Give the funicular lookout a shelter with a bench and a hand-painted departure board. Check access from the upper square and the downhill lane. |
| CITY-WAYFINDING | World design · PM 10 | Add painted directions at the first fork on the Cape Town and Montreal approach routes. Start at each spawn and check that the sign points to the correct entrance from eye height. |
| JOURNAL-ALBUM | Web client · PM 10 | Give each earned stamp a photograph of its landmark. Let returning visitors filter for places still to visit. Walk all ten, reload, and check the photographs and the empty remaining list. |

All four tickets shipped. In four invited rounds both players walked through the new venues and followed the newly marked approaches. The two clients agreed on each player’s position at all 38 shared stops. A fresh visitor earned all ten stamps, reloaded, opened ten photographs and had an empty remaining-places list. [Stations and street signs](../../game/verification/arda-cities/station-streets/stations-and-signs.jpg) · [Completed album](../../game/verification/arda-cities/station-streets/album.jpg) · [Playtest results](../../game/verification/arda-cities/station-streets/playtest.json)

## Guided streets

| Ticket | Owner | Player experience and first check |
|---|---|---|
| YEREVAN-STATION-WALK | World design · PM 06 | Make a short optional walking itinerary from the station platform to the clockmaker's bench and the potters' lane. Check the sequence on foot and resume after closing the itinerary. |
| LISBON-WAYFINDING | City artist · PM 10 | Mark the junction between the sewing-house stair and the funicular shelter. Read both directions at eye height on the upper square and follow each arrow to its destination. |
| EXPLORE-ARRIVAL | Web client · PM 10 | Give visitors arriving from the journal a short location clue beside the city name. Check dismissal, keyboard focus and space for the touch controls in portrait. |

All three tickets shipped. In Yerevan, both a keyboard visitor and a touch visitor followed the platform, clockmaker and pottery directions. The guide resumes at the last landmark after leaving Explore. In Lisbon, visitors read the tile sign from each side, climbed the stairs to the sewing room, and walked back to the shelter. In two invited rounds both clients agreed on each player’s position at 15 Yerevan checkpoints and 16 Lisbon checkpoints. Journal arrivals show the destination clue beside the city name and keep movement focus on the camera. On a 320 × 568 viewport the full lane clue, stamp and movement controls fit together. [City views](../../game/verification/arda-cities/station-walk/routes.jpg) · [Playtest results](../../game/verification/arda-cities/station-walk/playtest.json)

## Tokyo market and Stockholm quay

| Ticket | Owner | Player experience and first check |
|---|---|---|
| TOKYO-MARKET-WALK | World design · PM 06 | Link the fish market to Lantern Court with a morning walk. Find the market counter, pass the indigo curtains and reach the soba kitchen on foot. Reuse the guide interaction and check that Tokyo and Yerevan each resume their own walk. |
| STOCKHOLM-QUAY-LANDMARKS | City artist · PM 06 | Place a painted water gauge on the quay and a mooring number at the chartmaker’s landing. Check that visitors can spot each from the connecting path and walk past both. |
| JOURNAL-CITY-RETURN | Web client · PM 10 | Let a journal visitor return to the city they were exploring before their latest trip. Check portrait touch, keyboard, and preservation of the originally selected lobby world. |

All three tickets shipped. Both teams entered Tokyo’s fish hall, crossed the curtain and kitchen stops, and left through the side gate. A separate round crossed Stockholm’s quay and chart pavilion in opposite directions. The two clients agreed at all 25 checkpoints. The visitor returned to exactly the position and heading they had left, including on a raised quay ramp. An invited guest returned to Seoul and joined the original host. [Game photographs](../../game/verification/arda-cities/market-walk/cities.jpg) · [Return control on a phone](../../game/verification/arda-cities/market-walk/journal-return.jpg) · [Playtest results](../../game/verification/arda-cities/market-walk/playtest.json)

## Books and rehearsal music

| Ticket | Owner | Player experience and first check |
|---|---|---|
| MELBOURNE-BOOK-EXCHANGE | City artist · PM 06 | Give the tram lane a covered book exchange with a shelf of locally designed covers and a reading bench. Walk between the bookbinder’s house, the shelf and the tram stop. Check the covers at eye height and clearance around the seat. |
| RIO-REHEARSAL-WALK | World design · PM 06 | Connect the southern market to the rehearsal courtyard. Find the tiled gate, the band’s chairs and the music stand, then leave by the western lane. Check both spawns and independent progress when switching city walks. |
| POSTCARD-PLACE-CAPTION | Web client · PM 10 | Add the place name beneath the city on a postcard taken inside a featured venue. Outside, keep the city footer. Open downloads from both sides of a doorway and compare their camera frames and captions. |

All three tickets shipped. Visitors followed both walks on desktop and portrait touch, then replayed the Yerevan station, clockmaker and pottery route on the published build. Two invited players covered 18 Melbourne checkpoints and 13 Rio checkpoints, including the public exits, and both browsers agreed on their positions. In 11 venues, 70 downloaded postcards across two renderers kept the photographed frame intact and applied the expected city or place caption. [City photographs](../../game/verification/arda-cities/books-and-music/cities.jpg) · [Book exchange postcard](../../game/verification/arda-cities/books-and-music/book-exchange-postcard.png) · [Playtest results](../../game/verification/arda-cities/books-and-music/playtest.json)

## Lisbon bakery and Cape Town harbour

| Ticket | Owner | Player experience and first check |
|---|---|---|
| LISBON-NEIGHBORHOOD-BAKERY | City artist · PM 06 | Open a small bakery on the market street with a tiled bread oven, a counter and a delivery passage. Walk from the square to the counter and through the second exit. Photograph the bread from player height. Offer the market-to-delivery passage as an optional Bakery walk. |
| CAPE-HARBOUR-WALK | World design · PM 06 | Guide a visitor from the market to the stitched sail and out onto the quay. Follow the painted signs, both ramps and their landings. Check that the guide advances on the right floor and survives a journal round trip. |
| JOURNAL-FIND-WALKS | Web client · PM 10 | Help visitors find which cities offer a guided walk from the field journal. Show the walk name, start or resume by choice, and let the visitor return to their former city and viewpoint. Check keyboard and portrait touch. |

Both teams passed the bakery counter and exited through the delivery lane, then entered the Cape Town loft by the market ramp and descended the quay ramp in a separate round. The clients agreed on all 12 Lisbon and 21 Cape Town checkpoints. This release listed six city walks. Its first start button fits on a 320-pixel-wide phone. Returning from Tokyo restored the visitor to the same spot on the loft floor, with the quay stop still ahead. [Photographs](../../game/verification/arda-cities/bakery-harbour/cities.jpg) · [Journal on a phone](../../game/verification/arda-cities/bakery-harbour/walks-phone.png) · [Playtest results](../../game/verification/arda-cities/bakery-harbour/playtest.json)

## Stockholm ferry office and Marrakesh dye court

| Ticket | Owner | Player experience and first check |
|---|---|---|
| STOCKHOLM-FERRY-OFFICE | City artist · PM 06 | Open a small ticket office by the quay with a destination board, ticket window and a side waiting porch. Enter from the quay and return to the chart pavilion by the porch. Offer the trip as a Ferry walk and check both team spawns. |
| MARRAKESH-DYERS-WALK | World design · PM 06 | Walk from the market through the hanging indigo cloth to the two dye vats and out the service gate. Make the colours and the exit visible at player height. Test both entrances and follow every turn on a phone. |
| JOURNAL-POSTCARD-PREVIEW | Web client · PM 10 | Let an Explore visitor inspect the most recently saved postcard in the journal during the current visit. Keep the photographed frame and its place caption when switching cities. Check keyboard close, portrait sizing and a visit before the first photo. |

The Stockholm and Marrakesh routes were walked in opposite directions by two invited players. Their clients agreed at 16 Stockholm and 10 Marrakesh checkpoints. The dye-court route resumes at the vats with the service lane still ahead. The postcard photographed at the Stockholm counter opened from the journal in Marrakesh, with the same PNG bytes. The walk directory now lists eight cities. [City photographs](../../game/verification/arda-cities/ferry-and-indigo/cities.jpg) · [Ferry postcard on a phone](../../game/verification/arda-cities/ferry-and-indigo/preview-on-trip.png) · [Playtest](../../game/verification/arda-cities/ferry-and-indigo/playtest.json)

## Gyumri pottery workshop and apricot courtyard

| Ticket | Owner | Player experience and first check |
|---|---|---|
| GYUMRI-WORKSHOP-YARD | World design · PM 06 | Add Gyumri to the world selector with a walkable tuff-lined street, a courtyard arch and two team approaches. Enter from the lobby, meet another player in the yard and return to the street. |
| GYUMRI-POTTERY-ROOM | City artist · PM 06 | Open the courtyard potter’s workroom with a wheel, fired ceramics, a display shelf and a second door. Photograph the shelf at eye height and walk through both doors from each spawn. |
| GYUMRI-COURTYARD-WALK | Web client · PM 10 | Connect the street, potter’s yard and pottery room through Explore and the field journal. Check the route on touch, the new place stamp alongside existing saves, and a return trip to Yerevan. |

The two teams can enter the pottery workshop from either door. The exterior lane also links the street and the apricot courtyard. The field journal offers the Courtyard walk and keeps all ten earlier place stamps when a visitor earns Gyumri’s stamp. [Gyumri photographs](../../game/verification/arda-cities/gyumri-yard/city.jpg) · [Meet in the courtyard](../../game/verification/arda-cities/gyumri-yard/courtyard-meeting.jpg) · [Album on a phone](../../game/verification/arda-cities/gyumri-yard/album-phone.png) · [Playtest](../../game/verification/arda-cities/gyumri-yard/playtest.json)

## Montreal market and bicycle workshop

| Ticket | Owner | Player experience and first check |
|---|---|---|
| MONTREAL-MARKET-RIDE | World design · PM 06 | Lead visitors from the covered market to the bicycle mechanic. Make the repair stand visible from the lane, then check the return through the second door on foot. |

The Bicycle walk leads through both ends of the market, across the workshop lane and out to the delivery yard. Two invited players crossed at the workshop and confirmed each other's positions at all 14 shared checkpoints. [Workshop postcard](../../game/verification/arda-cities/montreal-bicycle-walk/atelier-postcard.png) · [Street and workshop photographs](../../game/verification/arda-cities/montreal-bicycle-walk/market-to-yard.jpg) · [Playtest](../../game/verification/arda-cities/montreal-bicycle-walk/playtest.json)

## Seoul paper hall and moon-jar studio

| Ticket | Owner | Player experience and first check |
|---|---|---|
| SEOUL-KILN-WALK | City artist · PM 06 | Connect the paper hall to the moon-jar studio. Add a drying rack that guides visitors to the courtyard exit and test both approaches at player height. |

The Kiln walk follows the paper hall to the moon-jar studio, along the drying rack and out into the courtyard. Two invited players entered from opposite ends and confirmed each other's positions at all 13 checkpoints. Visitors can resume the walk beside the rack and finish on foot. [Portrait walk](../../game/verification/arda-cities/seoul-kiln-walk/courtyard-phone.png) · [Walk photographs](../../game/verification/arda-cities/seoul-kiln-walk/paper-to-courtyard.jpg) · [Playtest](../../game/verification/arda-cities/seoul-kiln-walk/playtest.json)

## Field journal album photographs

| Ticket | Owner | Player experience and first check |
|---|---|---|
| JOURNAL-ALBUM-PHOTO | Web client · PM 10 | Open a collected venue photograph at a readable size from the stamp album. Check keyboard and touch dismissal, focus and the saved postcard when returning to the album. |

A stamped venue opens its full photograph on demand. Visitors can view it at native size and return to the same album card. [Desktop album photograph](../../game/verification/arda-cities/journal-album-photo/first-earned-photo.jpg) · [Phone view](../../game/verification/arda-cities/journal-album-photo/phone.png) · [Playtest](../../game/verification/arda-cities/journal-album-photo/playtest.json)

## Yerevan station waiting room

| Ticket | Owner | Player experience and first check |
|---|---|---|
| YEREVAN-STATION-WAITING-ROOM | World design · PM 06 | Open a waiting room off the station platform with benches, a timetable and a second door toward the clockmaker’s market. Find both doors from player height, walk through from both team spawns and repeat the original Station walk. |

The waiting room connects the north end of the platform to the clockmaker’s market. Inside, two benches and a departure board furnish the hall. A photograph taken inside carries the Station Waiting Room caption. Two invited players entered from opposite ends and saw each other at all 11 checkpoints. [Two players inside the hall](../../game/verification/arda-cities/yerevan-waiting-room/two-players.jpg) · [Player views](../../game/verification/arda-cities/yerevan-waiting-room/platform-to-market.jpg) · [Playtest](../../game/verification/arda-cities/yerevan-waiting-room/playtest.json)

## Gyumri coppersmith and carriage arch

| Ticket | Owner | Player experience and first check |
|---|---|---|
| GYUMRI-COPPERSMITH-LANE | City artist · PM 06 | Give the coppersmith’s street frontage a walkable workroom with hammered bowls and copper pans. Follow the street west from the carriage arch to the existing coal-tuff shop. Reach the workbench through its street door, leave through the side lane and repeat from the opposite team spawn. |
| GYUMRI-ARCH-SIGNS | World design · PM 10 | Mark the two workshops with a pan and a jar on the carriage arch. Read both arrows at standing eye height and follow them from the same junction to the copper workbench and the potter’s wheel. |

A hanging copper pan marks the workshop off the west side of the carriage arch. The arch plaque points west to the coppersmith and east to the pottery. The street door opens onto a bench with a bowl in progress. A second door beside the pan rack opens to the lane. Two invited players saw one another at all 11 shared stops, meeting by the workbench. [Two players in the workshop](../../game/verification/arda-cities/gyumri-coppersmith/two-players.jpg) · [Workshop photographs](../../game/verification/arda-cities/gyumri-coppersmith/arch-to-lane.jpg) · [Arch sign on a phone](../../game/verification/arda-cities/gyumri-coppersmith/workshop-directions.png) · [Playtest](../../game/verification/arda-cities/gyumri-coppersmith/playtest.json)

## Cape Town quay ice house

| Ticket | Owner | Player experience and first check |
|---|---|---|
| CAPE-TOWN-QUAY-ICE-HOUSE | City artist · PM 06 | Open the existing ice house on the harbour. From the quay, find a painted ice-block sign, pass the weighing scale and insulated ice bins, then return by the delivery lane. Walk both doors from both team spawns and repeat the sail-loft route. |
| CAPE-TOWN-ICE-SIGNS | World design · PM 10 | Lead visitors from the end of the Harbour walk to the ice house along the waterfront. Read the painted ICE arrow at the landing and follow the parapet to the public door at standing height. |

The blue ice house opens onto the quay and the delivery lane. Visitors can follow the ICE signs from the sail loft’s quay landing, pass the insulated ice chest and look at the scale before going out to the lane. Two invited players approached through opposite doors and saw each other at all ten checkpoints. [Two players by the scale](../../game/verification/arda-cities/cape-ice-house/two-players.jpg) · [Inside the ice house](../../game/verification/arda-cities/cape-ice-house/quay-to-lane.jpg) · [Waterfront sign on a phone](../../game/verification/arda-cities/cape-ice-house/waterfront-sign.png) · [Playtest](../../game/verification/arda-cities/cape-ice-house/playtest.json)

## Lisbon tile painter

| Ticket | Owner | Player experience and first check |
|---|---|---|
| LISBON-TILE-PAINTER | City artist · PM 06 | Open a tile painter’s shop near the market tile counters. Find the blue-and-white sample panel from the street, walk past the painter’s table and leave through a second door. Check both directions from both teams and repeat the bakery walk. |
| LISBON-MARKET-STUDIO-SIGNS | World design | Follow two painted OFICINA arrows from the tile counters through the east market gate toward the studio. Read each from the walking path on a phone, exit the studio by the lane and finish the original bakery walk. |

The studio opens under the original balconies. Two ceramic arrows mark the turns from the tile counters to the street entrance. A swallow motif connects the outside tile, the finished panel and the unfinished tile on the bench. The east door leads to the north lane. [Six views](../../game/verification/arda-cities/lisbon-tile-painter/market-to-lane.jpg) · [Phone view of the market sign](../../game/verification/arda-cities/lisbon-tile-painter/market-directions.png) · [Two players inside](../../game/verification/arda-cities/lisbon-tile-painter/two-players.jpg) · [Playtest](../../game/verification/arda-cities/lisbon-tile-painter/playtest.json)

## Scenic landmarks across all 24 worlds

| Ticket | Owner | Acceptance |
|---|---|---|
| WORLD-SCENIC-LANDMARKS | World art and city art · PM 06 | Model a distinct local detail in every released world and frame it at standing height. Walk from both team spawns to each viewpoint. |
| WORLD-SCENIC-EXPLORE | Frontend and Gameplay QA · PM 10 | Visit each detail from Explore, walk away, return, and save the named postcard in both renderers. Verify lobby previews, journal return and portrait touch controls. |

The city artists built eleven details, including the station’s winged wheel, the caravel tile mural and the ferry gauge. The arena artists added thirteen instruments and structures, from the tramway semaphore to the rope splice at the cableway. Both team spawns have routes to all 24 viewpoints. [City scenes](../../game/verification/arda-worlds/scenic-views/cities.jpg) · [Arena scenes](../../game/verification/arda-worlds/scenic-views/arenas.jpg) · [Release playtest](../../game/verification/arda-worlds/scenic-views/playtest.json)

## Marrakesh souk weaving room

| Ticket | Owner | Player experience and first check |
|---|---|---|
| MARRAKESH-SOUK-LOOM | City artist · PM 06 | Open the loom house between the souk and the dyers’ yard. Find dyed yarn and a partially woven carpet, walk around the loom, and leave by the opposite door. Try both directions from both spawns and revisit the dyer’s riad. |
| MARRAKESH-LOOM-SIGNS | World design · PM 10 | Walk from the last Dyers’ walk stop into the weaving room. Read the westbound shuttle plaque and the souk gateway sign, then leave by the yard door using portrait touch controls. |

Two glazed shuttle signs lead from the last dye-market stop to the workshop. A wooden loom holds a partially woven diamond carpet with exposed warp, dyed hanks and a shuttle. Both teams entered from the souk and from the yard. Two connected players met at the loom and walked out opposite doors. A portrait touch walk continued through the riad’s tea room and kitchen to its upper terrace. [Six player views](../../game/verification/arda-cities/marrakesh-souk-loom/souk-to-yard.jpg) · [Phone directions](../../game/verification/arda-cities/marrakesh-souk-loom/loom-directions.png) · [Two players](../../game/verification/arda-cities/marrakesh-souk-loom/two-players.jpg) · [Playtest](../../game/verification/arda-cities/marrakesh-souk-loom/playtest.json)

## Melbourne Colour Works

| Ticket | Owner | Player experience and first check |
|---|---|---|
| MELBOURNE-COLOUR-WORKS | City artist · PM 06 | Open the ink-mixing room beside Feather Press. Find the shop from the square, pass the pigment bench and leave through the delivery lane. Follow the lane to the press’s rear door. Preserve the painted ribbon on the west wall, test both directions from both teams and inspect the square, bench and lane at eye height. |
| MELBOURNE-INK-DELIVERY-LANE | World design · PM 10 | From either rear door, find the other workshop using the enamel PRESS / INK arrows. Read the sign at standing height on a phone, visit both workshops and return to the square. |

The square entrance opens onto an ink-mixing slab, four open tins, a brayer and a tram proof. An enamel board marks both workshops from the delivery lane. Both teams can enter from either end. [Eight player views](../../game/verification/arda-cities/melbourne-colour-works/square-to-press.jpg) · [The lane on a phone](../../game/verification/arda-cities/melbourne-colour-works/delivery-lane.png) · [Two players at the bench](../../game/verification/arda-cities/melbourne-colour-works/two-players.jpg) · [Playtest](../../game/verification/arda-cities/melbourne-colour-works/playtest.json)

## Reedline boardwalk and bird hide

| Ticket | Owner | Player experience and first check |
|---|---|---|
| REEDLINE-BOARDWALK-BIRD-HIDE | Environment art · PM 06 | Leave the north boardwalk for a timber bird hide. Sight the sedge pools across its low north screen, find the field sketch shelf and use the second door to return to the boardwalk. Check the eye-height view, both approaches from both teams and the original pressed-reed scenic view. |
| REEDLINE-HERON-TRAIL | World design · PM 10 | Follow the bronze footprints from the conservatory to the hide. Open the new Visit destination on a phone and save the correct arrival frame immediately after switching from Scenic view. |

The bronze tracks branch off the north boardwalk to a timber shelter. Open shutters frame a grey heron on a sedge islet. A field sketch and pencil rest on the shelf. Both teams can walk through the shelter in either direction. Explore offers the hide entrance and the original herbarium separately. [Six views from the walk](../../game/verification/arda-worlds/reedline-bird-hide/pool-walk.jpg) · [Portrait touch walk](../../game/verification/arda-worlds/reedline-bird-hide/phone.png) · [Two players inside](../../game/verification/arda-worlds/reedline-bird-hide/two-players.jpg) · [Playtest](../../game/verification/arda-worlds/reedline-bird-hide/playtest.json)

## Saffron salt pan footbridge and Explore compass

| Ticket | Owner | Player experience and first check |
|---|---|---|
| SAFFRON-SALT-PAN-BRIDGE | Environment art · PM 06 | Cross the drying pans west of the gauge hall on a raised footbridge. Walk up either ramp, look over the brine toward the sluice gates, descend to the opposite bank and revisit the tide tracing drum. Check both directions from both team spawns and the view on a phone. |
| EXPLORE-COMPASS | Browser UI · PM 10 | Read an eight-point heading in every Explore world. Check turning, Scenic view, Visit and journal return against the rendered camera on desktop and touch. |
| SAFFRON-SLUICE-VIEW | World design · PM 10 | Find the orientation plate on the south deck rail, read the west arrow on a phone, then turn toward the matching sluices. Save the deck view and return to the tide tracing drum. |

From either bank, the player climbs to the viewing deck and looks west across the drying pans at the five sluice gates. A rail-mounted plan points toward the gatewheel. The deck postcard caption clears on both ramps. The Explore heading was checked in all 24 worlds with keyboard and touch in both renderers. Both players met at deck height and continued to opposite banks. The release passed all 84 route checks and 350 postcard downloads. [Eight views from both banks](../../game/verification/arda-worlds/saffron-salt-pan-bridge/bridge-walk.jpg) · [Deck plan and gates on a phone](../../game/verification/arda-worlds/saffron-salt-pan-bridge/phone.png) · [Two players passing on the deck](../../game/verification/arda-worlds/saffron-salt-pan-bridge/two-players.jpg) · [Playtest](../../game/verification/arda-worlds/saffron-salt-pan-bridge/playtest.json)

## Kestrel inspection carrier

| Ticket | Owner | Player experience and first check |
|---|---|---|
| KESTREL-INSPECTION-CARRIER | Environment art · PM 06 | Board the parked inspection carrier beside the east yard, look over the west guard at the winch drum and red drive sheave, then leave by the opposite boarding plate. Check both teams in both directions, the phone sightline and the original haul-rope splice. |
| KESTREL-YARD-WAYMARKS | World design · PM 10 | Walk from the haul-rope splice through the hall’s east exit. Follow the carrier pictogram and the yard arrows to the south boarding plate on a phone, then walk through the cabin and back. |

The enamel sign beside the east exit shows a suspended carrier. Five inset yard arrows lead to the south boarding plate. Visitors can examine three rope samples and the inspector’s punched record above the folding seat, then sight the drive sheave over the opposite guard. The release passed 92 two-team route checks and 366 native postcard downloads across the venue and world suites. [Player-eye gallery](../../game/verification/arda-worlds/kestrel-inspection-carrier/carrier-walk.jpg) · [Hall to carrier on a phone](../../game/verification/arda-worlds/kestrel-inspection-carrier/phone.png) · [Meeting inside the carrier](../../game/verification/arda-worlds/kestrel-inspection-carrier/two-players.jpg) · [Route and postcard checks](../../game/verification/arda-worlds/kestrel-inspection-carrier/playtest.json)

## Cloudbell rain-chain court

| Ticket | Owner | Player experience and first check |
|---|---|---|
| CLOUDBELL-RAIN-CHAIN-COURT | Environment art · PM 06 | Walk from the east basalt court to a garden of copper rain cups, a cistern and a spill trough. Follow the water down to the bowl on a phone, walk among all three vessels and leave by the north opening. |
| CLOUDBELL-CUP-RUNOFF | World effects · PM 10 | Follow one falling bead through all three copper cups and watch the surface ring spread after it reaches the bowl. Verify the animated and reduced-motion views in both renderers, and keep the garden silent. |

Water passes through three suspended copper cups and lands in the receiving bowl. Two stone channels carry it past bronze grates to a cistern and a long spill trough. Players enter from either end of the garden and can follow the water on foot. The release checks cover 100 two-team route traversals and 380 exact-frame postcard downloads. [Walk from the east court](../../game/verification/arda-worlds/cloudbell-rain-chain-court/rain-walk.jpg) · [Water in motion](../../game/verification/arda-worlds/cloudbell-rain-chain-court/rain-cycle.webp) · [Phone walk](../../game/verification/arda-worlds/cloudbell-rain-chain-court/phone.png) · [Two players in the garden](../../game/verification/arda-worlds/cloudbell-rain-chain-court/two-players.jpg) · [Playtest](../../game/verification/arda-worlds/cloudbell-rain-chain-court/playtest.json)

## Opal camera obscura

| Ticket | Owner | Player experience and first check |
|---|---|---|
| OPAL-VIADUCT-CAMERA-OBSCURA | Environment art · PM 06 | Enter a dark optical chamber from the terrace. Compare the inverted north arcade image on its receiving table with the real arch bays outside. Walk around the two light screens from both ends, check the table on a phone and revisit the original Bridge bearing. |
| OPAL-ARCADE-FINDER | World design · PM 10 | From the north door, stand on the bronze paving marks and look through the open survey frame. Compare the upright bays and sun with the upside-down image indoors on a phone. |

From the bridge passage, walk east to the south door. Follow the two light screens around the receiving table, then stand on the bronze marks north of the chamber to compare the upright arch bays. Two players met at the table and walked out through opposite doors. [Player-eye gallery](../../game/verification/arda-worlds/opal-camera-obscura/chamber-walk.jpg) · [Touch walk](../../game/verification/arda-worlds/opal-camera-obscura/phone.png) · [Two players](../../game/verification/arda-worlds/opal-camera-obscura/two-players.jpg) · [Optical comparison](../../game/verification/arda-worlds/opal-camera-obscura/optical-orientation.json) · [Release checks](../../game/verification/arda-worlds/opal-camera-obscura/playtest.json)

## Magnifier for all 24 worlds

| Ticket | Owner | Player experience and first check |
|---|---|---|
| EXPLORE-MAGNIFIER | Browser UI · PM 10 | In any of the 24 worlds, toggle a 2× close-up from the spot where you stand. Keep the compass and camera footing, save the visible detail on a postcard, and restore the wide view after travel. Check touch and keyboard in both renderers. |

Toggle **2×** while standing at any detail in Explore. The same button restores the wide angle. Players can walk, turn and save the enlarged view with the existing postcard controls. All 48 full-size wide scenic reference frames match the previous package in the two renderers. [Wide and close-up images](../../game/verification/arda-worlds/explore-magnifier/wide-to-close.jpg) · [Checks across the catalog](../../game/verification/arda-worlds/explore-magnifier/playtest.json)

## Cinder Library marbled endpaper court

| Ticket | Owner | Player experience and first check |
|---|---|---|
| CINDER-MARBLED-ENDPAPER-COURT | Environment art · PM 06 | Exit the bindery into a paper-marbling court. Find the comb tracks in the bath and the matching pattern on a drying sheet. Walk past both racks to the north yard from either team, then return through the bindery. Check the print at eye height on a phone and revisit the original sewing frame. |

Follow the sign on the bindery’s west door to the marbling bath. The two prints on the first rack match the left and right halves of the bath. The second rack presents a printed leaf to players returning from the north. [Gallery](../../game/verification/arda-worlds/cinder-endpaper-court/court-walk.jpg) · [Portrait touch walk](../../game/verification/arda-worlds/cinder-endpaper-court/phone.png) · [Two players in the court](../../game/verification/arda-worlds/cinder-endpaper-court/two-players.jpg) · [Playtest](../../game/verification/arda-worlds/cinder-endpaper-court/playtest.json)

## Kiln Arcade glaze test yard

| Ticket | Owner | Player experience and first check |
|---|---|---|
| KILN-GLAZE-TEST-YARD | Environment art · PM 06 | Leave the cooling hall for a tile-testing yard. Follow three glaze samples from the raw clay board to matching fired tiles, then inspect the crackle in the glaze at 2×. Walk both ends from each team spawn and return to the firing cone rack. |

Leave the cooling hall by the north door and follow the tiles to the greenware board. A rosette, leaf and wave on the unfired samples reappear on the honey, celadon and cobalt tiles. From the rack, follow the paving to the open sagger crate and the north yard. [Player-eye gallery](../../game/verification/arda-worlds/kiln-glaze-test-yard/yard-walk.jpg) · [Touch walk](../../game/verification/arda-worlds/kiln-glaze-test-yard/phone.png) · [Two players](../../game/verification/arda-worlds/kiln-glaze-test-yard/two-players.jpg) · [Release checks](../../game/verification/arda-worlds/kiln-glaze-test-yard/playtest.json)

## Rain Gardens seed exchange

| Ticket | Owner | Player experience and first check |
|---|---|---|
| RAIN-GARDENS-SEED-EXCHANGE | Environment art · PM 06 | Walk from the seed hall to a covered seed exchange. Match three embossed seed packets with the plants in the adjacent trial beds and exit along the planting aisle. Check both approaches and photograph the packets on a phone. |

Take the seed hall’s north exit and follow the sprout markers to the cabinet. Find the calendula, cornflower and cosmos on the three packets. The same flower outlines and one, two or three tally marks identify their planting beds. The east crossing leads around the beds to the north exit. [Player views](../../game/verification/arda-worlds/rain-gardens-seed-exchange/exchange-walk.jpg) · [Touch walk](../../game/verification/arda-worlds/rain-gardens-seed-exchange/phone.png) · [Two-player walk](../../game/verification/arda-worlds/rain-gardens-seed-exchange/two-players.jpg) · [Release checks](../../game/verification/arda-worlds/rain-gardens-seed-exchange/playtest.json)

## Standalone links to every world

| Ticket | Owner | Player experience and first check |
|---|---|---|
| WORLD-LOBBY-LINKS | Web client · PM 10 | Open a world URL directly from a message or draft preview. Select its city or archive world in the lobby, enter the same world in Explore and retain the choice through an account round trip. Test all 24 links, catalog retry, restricted modes and room invitations. |

## Salt Archive core gallery

| Ticket | Owner | Player experience and first check |
|---|---|---|
| SALT-ARCHIVE-CORE-GALLERY | Environment art · PM 06 | Walk from the imprint hall to three cut salt cores. Match a red seam across the cores to the section drawing on the wall, then return to the halite specimen case. Check the sightline at 1× and 2× and both team approaches. |

From the imprint hall, follow the marked paving toward the three upright salt cores. Read the rust layer on the face of a numbered core and match it to the brass mark on its dashed column in the section drawing. The west aisle leads behind the cores and out to the north flats. [Player views](../../game/verification/arda-worlds/salt-core-gallery/gallery-walk.jpg) · [Touch walk](../../game/verification/arda-worlds/salt-core-gallery/phone.png) · [Two-player meeting](../../game/verification/arda-worlds/salt-core-gallery/two-players.jpg) · [Release checks](../../game/verification/arda-worlds/salt-core-gallery/playtest.json)

## Tideglass Works float gauging channel

| Ticket | Owner | Player experience and first check |
|---|---|---|
| TIDEGLASS-FLOAT-GAUGING-CHANNEL | Environment art · PM 06 | Compare the low and high floats with their staff gauges, cross the timber deck from both team approaches and return to the Prism comparator. |

From the float hall, follow the markers to the crossing. The green and amber floats mark 60 cm and 110 cm on the staffs. Compare them from the deck, then step down the south ramp and use 2× to read each gauge from the quay. [Player-eye gallery](../../game/verification/arda-worlds/tideglass-float-channel/channel-walk.jpg) · [Phone](../../game/verification/arda-worlds/tideglass-float-channel/phone.png) · [Two players](../../game/verification/arda-worlds/tideglass-float-channel/two-players.jpg) · [Release checks](../../game/verification/arda-worlds/tideglass-float-channel/playtest.json)

## Player-pinned postcards

| Ticket | Owner | Player experience and first check |
|---|---|---|
| EXPLORE-PINNED-POSTCARDS | Web client · PM 10 | Keep a favorite camera postcard from any of the 24 worlds in the field journal. Save a Rain Gardens flower at 2×, then a city scene. Reopen both exact frames and captions after a reload, remove one, and check that downloading still works when browser storage is full. |

The Postcards view in the field journal holds the player’s own pictures. The newest download can be pinned, reopened in a later visit or removed. Each pin retains the photographed city or exhibit and the exact PNG that the player downloaded. [Field journal](../../game/verification/arda-worlds/pinned-postcards/journal.jpg) · [Browser checks for all 24 worlds](../../game/verification/arda-worlds/pinned-postcards/playtest.json)

## Reedline Sedge Mounting House

| Ticket | Owner | Player experience and first check |
|---|---|---|
| REEDLINE-SEDGE-HERBARIUM | Environment art · PM 06 | Integrate the Sedge Mounting House from the garden walk. Compare two pressed sedge sheets with the living plants, walk both doorways from both spawns and retain the existing bird-hide Visit and original Scenic view. |

The garden fork leads to a vaulted room. Compare the forked and nodding sedges on their mounting sheets with the plants in the trial bed. Return to the garden through the meadow door. [Player-eye gallery](../../game/verification/arda-worlds/reedline-sedge-herbarium/mounting-walk.jpg) · [Mobile comparison](../../game/verification/arda-worlds/reedline-sedge-herbarium/phone.png) · [Two players](../../game/verification/arda-worlds/reedline-sedge-herbarium/two-players.jpg) · [Release checks](../../game/verification/arda-worlds/reedline-sedge-herbarium/playtest.json)

## Harbor net mending shed

| Ticket | Owner | Player experience and first check |
|---|---|---|
| HARBOR-NET-MENDING-SHED | Environment art · PM 06 | Add a walk-in work shed at the quay. Follow one contrasting repair cord across the torn and repaired panels of a fishing net. Keep the harbor marker visible and check the quay and lane entrances from both team spawns. |

The painted floats lead through the two doors. Find the loose fibres of the torn net, follow the replacement cord on the adjacent panel and look for the shuttle. All three original lanes and the guardrail path remain walkable. [Inside the shed](../../game/verification/arda-worlds/harbor-net-mending-shed/mending-walk.jpg) · [Phone](../../game/verification/arda-worlds/harbor-net-mending-shed/phone.png) · [Two players](../../game/verification/arda-worlds/harbor-net-mending-shed/two-players.jpg) · [Release checks](../../game/verification/arda-worlds/harbor-net-mending-shed/playtest.json)

## Alpine Observatory photographic plates

| Ticket | Owner | Acceptance |
|---|---|---|
| OBSERVATORY-PHOTOGRAPHIC-PLATES | Environment art · PM 06 | Compare two registered exposures from one standing position, identify the moving point and reach the reading aisle from both teams and both ends. Keep the Meridian dial scenic view. |

The left plate alternates between exposures I and II. Compare it to the fixed right plate at either zoom. Walking away resets the comparison. Two players passed in the aisle, saw one another at seven shared stops and left through opposite ends. The route suite passed 164 traversals. [Cabinet at eye level](../../game/verification/arda-worlds/observatory-plate-cabinet/cabinet-walk.jpg) · [Two-player views](../../game/verification/arda-worlds/observatory-plate-cabinet/two-players.jpg) · [Walk and postcard checks](../../game/verification/arda-worlds/observatory-plate-cabinet/playtest.json)

## Scenic landmarks on foot

| Ticket | Owner | Acceptance |
|---|---|---|
| WORLD-SCENIC-FIELD-NOTES | World team · Web client | Recognise each of the 24 scenic landmarks from the path. Dismiss its observation, rediscover it after turning back, and save a postcard with its name. Check keyboard and touch on both renderers. |

The station wheel in Yerevan has eight spokes. Melbourne’s type sampler shows five gold rules between A and R. Each world now has its own observation about a visible feature. [All 24 landmarks](../../game/verification/arda-worlds/scenic-field-notes/landmarks.jpg) · [First discovery on foot](../../game/verification/arda-worlds/scenic-field-notes/walk-in-phone.png) · [Discovery checks](../../game/verification/arda-worlds/scenic-field-notes/playtest.json)

## Melbourne tram destination blind

| Ticket | Owner | Acceptance |
|---|---|---|
| MELBOURNE-DESTINATION-BLIND-WORKSHOP | Environment art · PM 06 | Turn the blind from the workshop floor, read both destinations through the same window and return to the Book Exchange from each door with either team. |

From the green tram stop, take the pavement-side workshop door. Turn the crank to compare the fanlight for Glasswing Arcade with the quill for Feather Press, then walk back by the crosswalk. The original Book walk leads to the tram stop and now points out the workshop door. [First-person photographs](../../game/verification/arda-worlds/melbourne-destination-blind/workshop-walk.jpg) · [Portrait touch walk](../../game/verification/arda-worlds/melbourne-destination-blind/phone.png) · [Playtest](../../game/verification/arda-worlds/melbourne-destination-blind/playtest.json)

## Tokyo paper umbrella repair yard

| Ticket | Owner | Acceptance |
|---|---|---|
| TOKYO-PAPER-UMBRELLA-COURT | Environment art · PM 06 | Walk from Lantern Court to the repair stands. Match the exposed ribs with the paper canopy, view the indigo repair at 2×, and return by the fish-hall or loading lane with either team. |

Both umbrellas share 24 bamboo ribs. The repaired paper spans two panels. At close range the stitches trace the edge of the indigo patch. The Market walk ends at the soba counter and its final directions now point to the yard. [Yard and specimens](../../game/verification/arda-worlds/tokyo-umbrella-yard/umbrella-walk.jpg) · [Two players](../../game/verification/arda-worlds/tokyo-umbrella-yard/two-players.jpg) · [Playtest](../../game/verification/arda-worlds/tokyo-umbrella-yard/playtest.json)

## Yerevan karas pottery yard

| Ticket | Owner | Acceptance |
|---|---|---|
| YEREVAN-KARAS-POTTERY-YARD | Environment art · PM 06 | Continue from the potters’ shelf to the drying yard. Compare the exposed clay coils with the fired karas, pass both gates from either team spawn and return to the house doorway. |

At the end of Station walk, face the shelf and follow the wall to the left. The signed opening leads to the two vessels. Their first seven clay rings share the same shape. Leave by the gate at the end of the lane and return to the house opposite the shelf. [Walk through the yard](../../game/verification/arda-worlds/yerevan-karas-yard/yard-walk.jpg) · [Two-team route](../../game/verification/arda-worlds/yerevan-karas-yard/release-walk.json)

## Scenic detours in all 24 worlds

| Ticket | Owner | Player experience and acceptance |
|---|---|---|
| WORLD-SCENIC-RETURN | Exploration UI · PM 06 | From a street, workshop or raised walkway, visit the scenic landmark, then return to the same spot, heading and zoom. During a guided walk, resume at the same turn. Check desktop and portrait touch in every world and verify that changing cities clears the old return point. |


The return button keeps the original spot through repeated visits to the lookout. It restores an open guide at the same turn, including on the upper floor of Cape Town’s sail loft. [Portrait walk](../../game/verification/arda-worlds/scenic-return/cape-town.jpg) · [Player checks](../../game/verification/arda-worlds/scenic-return/playtest.json)

## Rio instrument maker’s bench

| Ticket | Owner | Acceptance |
|---|---|---|
| RIO-INSTRUMENT-MAKERS-BENCH | Environment art · PM 06 | Walk from the rehearsal courtyard along Beco to the open and finished cavaquinhos. Identify the three interior braces and four strings at 2×, then leave by either gate from both team spawns. |

From the music stand, leave by the rehearsal court’s side gate. Turn right up Beco and follow the workshop sign. At the bench, compare the open body with the strung instrument. The cross-street door leads towards the repair hall. [Workshop photographs](../../game/verification/arda-worlds/rio-instrument-makers-bench/bench-walk.jpg) · [Route and two-player checks](../../game/verification/arda-worlds/rio-instrument-makers-bench/release-walk.json)

## Touch movement in Explore

| Ticket | Owner | Player experience and acceptance |
|---|---|---|
| WORLD-TOUCH-MOVEMENT | Exploration UI | On a phone, select Walk, Run or Crouch, move and turn together, and compare the stride and crouched eye height with the keyboard. Fit the movement selector and four arrows on the 320-pixel screen. Check a key release, touch cancellation and reopening a world. |

On touch and keyboard, Explore covers 6 m/s walking, 8.4 m/s running and 3 m/s crouching. The camera drops from 1.33 m to 0.95 m when crouching. [The same bench from both heights](../../game/verification/arda-worlds/explore-touch-movement/bench.jpg) · [All 24 worlds](../../game/verification/arda-worlds/explore-touch-movement/playtest.json)

## Stockholm chart print room

| Ticket | Owner | Player experience and acceptance |
|---|---|---|
| STOCKHOLM-CHART-PRINT-ROOM | Environment art · PM 06 | From the chart pavilion, find the print room. Match islands on an uninked relief block to their mirror image on a printed sheet, and find three registration crosses at 2×. Check a route back to both the pavilion and ferry office from either team spawn. |

From the chart table, take the island arrow to the TRYCK door. The uninked block and the blue impression show six mirrored islands and three registration crosses. Inside, KAJ returns to the quay and BRO leads to the bridge lane. Both team walks continue through the ferry office and the original pilot’s house. [Workshop photographs](../../game/verification/arda-worlds/stockholm-chart-print-room/print-room-walk.jpg) · [Routes](../../game/verification/arda-worlds/stockholm-chart-print-room/release-walk.json) · [Player checks](../../game/verification/arda-worlds/stockholm-chart-print-room/playtest.json)

## Look around by dragging the world view

| Ticket | Owner | Acceptance |
|---|---|---|
| WORLD-DRAG-TO-LOOK | Exploration UI · PM 10 | Drag horizontally in Explore with a mouse or one finger to turn in place. Walk with a second finger at the same time. Check both directions, the 2× lens, release, cancellation and switching views across all 24 worlds. |

Drag the scene to turn, or keep a finger on a movement arrow while dragging with the other hand. At 2× the same drag turns through half the angle. [Stockholm bench before and after one swipe](../../game/verification/arda-worlds/explore-drag-look/print-bench.jpg) · [All 24 worlds](../../game/verification/arda-worlds/explore-drag-look/playtest.json)

## Saffron salt grading shed

| Ticket | Owner | Player experience and acceptance |
|---|---|---|
| SAFFRON-SALT-GRADING-SHED | Environment art · PM 06 | Leave the salt-pan footbridge for a grading shed. Follow coarse, medium and fine salt from two sieves into three trays. Check at 2× that the grain sizes can be distinguished on a phone, then use the other door to return towards the tide hall. Walk both approaches from each team spawn. |

The three-grain arrow at the east landing points to the SALT door. At the sorting bench, two stacked wire screens and three sample trays show how the salt is graded. Both teams can leave by the HALL door, reach the original gauge, and return to the bridge using the PANS door. [Shed photographs](../../game/verification/arda-worlds/saffron-salt-grading-shed/shed-walk.jpg) · [Two-team route checks](../../game/verification/arda-worlds/saffron-salt-grading-shed/release-walk.json)

## Saffron Salt walk

| Ticket | Owner | Player experience and acceptance |
|---|---|---|
| SAFFRON-SALT-WALK | Exploration UI · PM 10 | Follow the deck above the salt pans to the two screens, the sample trays and the tide gauge. Launch from Explore or the journal, resume on the raised deck, and retain the existing stamps. Walk it on desktop and a 320-pixel phone. |

The twelfth guided walk starts on the west side of the bridge and ends at the tide gauge. The journal offers it from all 24 worlds in lobby Explore. A saved bridge checkpoint returns to the 2 m deck, where the next clue points toward the grading shed. [Phone guide](../../game/verification/arda-worlds/saffron-salt-grading-shed/guide-phone.jpg) · [Release checks](../../game/verification/arda-worlds/saffron-salt-grading-shed/playtest.json)

## Inspect details in all 24 worlds

| Ticket | Owner | Player experience and acceptance |
|---|---|---|
| WORLD-GESTURE-MAGNIFIER | Exploration UI · PM 10 | Spread two fingers on the world view to inspect detail at 2×, then pinch back to 1×. Use the wheel over the view on desktop. Preserve the player's feet, heading, scene and postcard framing. Check all 24 worlds, cancellation and walking while turning with one finger. |

## Lisbon calçada paver’s yard

| Ticket | Owner | Player experience and acceptance |
|---|---|---|
| LISBON-CALCADA-PAVERS-YARD | Environment art · PM 06 | Follow the existing calçada lane from the tiled neighbourhood to a paver’s yard. Compare a partly laid black-and-white stone wave against a completed panel. At 2× identify the empty socket and its matching loose keystone. Check both entrances, the old lookout and a return to the street from each team spawn. |

The playable yard links the 3.6 m lookout terrace to the calçada lane. Both PEDRA gates approach the paired wave panels. The old sign can still be read from the lookout and balcony approaches. The Bakery walk guides the player past the projecting house in the delivery lane, then points uphill to the yard. [Yard photographs](../../game/verification/arda-worlds/lisbon-calcada-pavers-yard/yard-walk.jpg) · [Two-team routes](../../game/verification/arda-worlds/lisbon-calcada-pavers-yard/release-walk.json) · [Release and archive checks](../../game/verification/arda-worlds/lisbon-calcada-pavers-yard/playtest.json)

## Gyumri wheelwright’s yard

| Ticket | Owner | Player experience and acceptance |
|---|---|---|
| GYUMRI-WHEELWRIGHTS-YARD | Environment art · PM 06 | Walk from the carriage arch to a yard where a wheelwright fits a wooden carriage wheel. Match a loose tapered spoke to an empty socket in the hub, then compare the completed iron-rimmed wheel at 2×. Walk both gates from each team spawn and return past the apricot courtyard, copper shop or pottery workshop. |

The arch lane and apricot court both lead to WHEELS. The two benches show an unfinished wheel and a complete iron-rimmed wheel. From the yard the player can continue to the throwing wheel or coppersmith’s lane. [In-game gallery](../../game/verification/arda-worlds/gyumri-wheelwrights-yard/yard-walk.jpg) · [Both teams and the old routes](../../game/verification/arda-worlds/gyumri-wheelwrights-yard/release-walk.json)

## Fit a spoke at the wheelwright’s bench

| Ticket | Owner | Player experience and acceptance |
|---|---|---|
| GYUMRI-FIT-THE-SPOKE | Exploration UI · PM 10 | From the unfinished wheel in Explore, fit the loose spoke into its matching socket and remove it again. Keep the camera, magnification and completed reference wheel steady. Save a postcard in each state. Verify keyboard and touch, the two rendering paths and a fresh bench on returning to the yard. |

[Fit and remove a spoke in Explore](../../game/verification/arda-worlds/gyumri-wheelwrights-yard/fit-spoke.jpg) · [Exact frame and return checks](../../game/verification/arda-worlds/gyumri-wheelwrights-yard/playtest.json)

## Keyboard magnifier in all worlds

| Ticket | Owner | Player experience and acceptance |
|---|---|---|
| WORLD-KEYBOARD-MAGNIFIER | Exploration UI · PM 10 | While the world view has keyboard focus, press Z to inspect a detail at 2× and press it again to return to 1×. Keep the view focused, the camera steady and the movement keys available. Holding Z changes the lens once. Test each of the 24 lobby worlds and the existing wheel and touch gestures. |

## Kestrel dispatch office and carrier walk

| Ticket | Owner | Player experience and acceptance |
|---|---|---|
| KESTREL-CABLEWAY-DISPATCH-OFFICE | Environment art · PM 06 | Find the dispatch office from the north ramp of the inspection carrier. Match the brass carrier on a miniature cableway to the valley and summit station silhouettes. Enter from the carrier, return by the winch hall and walk both directions from each team spawn. Keep the existing carrier, tracks and viewing window accessible. |
| KESTREL-CARRIER-WALK | Exploration UI · PM 10 | Start at the boarding plate, look out of the inspection car, then follow the north ramp and the DISPATCH door to the model cableway. Reach the counter with keyboard or touch, resume from the car, and send the miniature up to the summit and back from the same view. |

The playable office opens off the north ramp and the winch apron. Carrier walk starts on the south boarding plate, pauses at the car window and finishes by the model valley station. The brass car travels to the summit and back from either end of the counter. Both teams walked through the two doors in both directions. [Office photographs](../../game/verification/arda-worlds/kestrel-cableway-dispatch-office/office-walk.jpg) · [Two-player routes](../../game/verification/arda-worlds/kestrel-cableway-dispatch-office/release-walk.json) · [Keyboard, phone and journal checks](../../game/verification/arda-worlds/kestrel-cableway-dispatch-office/playtest.json)

## Reedline meadow and weaving shelter

| Ticket | Owner | Player experience and acceptance |
|---|---|---|
| REEDLINE-RUSH-WEAVERS-SHELTER | Environment art · PM 06 | Follow the garden path from the sedge-pool bird hide to a rush-weaving shelter. Find where a loose strip would cross the last row of a partly woven mat; compare the finished edge at 2×. Take the second gate back toward the herbarium mounting house. Walk both directions from each team spawn and preserve the original bird hide and herbarium visits. |
| REEDLINE-WEAVER-WALK | Exploration UI · PM 10 | Start at the bird hide boarding path, pass the shutters and walk through the garden gate to the unfinished mat. Weave the loose strip, lift it again and keep the reference sample fixed. Check keyboard and touch at the same camera pose. |
| WORLD-COMPASS-NORTH | Exploration UI · PM 10 | Use the compass in any Explore world to face north without moving the player or changing the lens. Check keyboard and touch, immediate postcards, and the bearing on an open guide. |

The playable shelter now connects the bird hide to the mounting house. From the left mat use **Weave strip** to tuck the loose end through the upper row and **Lift strip** to lift the tip back out. Both versions can be photographed at the same eye position. Weaver walk begins at the hide and ends beside the working mat. [Shelter photographs](../../game/verification/arda-worlds/reedline-rush-weavers-shelter/shelter-walk.jpg) · [Team routes](../../game/verification/arda-worlds/reedline-rush-weavers-shelter/release-walk.json) · [Camera and input checks](../../game/verification/arda-worlds/reedline-rush-weavers-shelter/playtest.json)

## Harbor pilot landing and Quay walk

| Ticket | Owner | Player experience and acceptance |
|---|---|---|
| HARBOR-PILOT-LANDING | World design · PM 06 | Walk out from the net-mending shed to a timber landing overlooking the moored pilot boat. Read two old high-water marks and a fresh wet line on the tide post. Come down or up the gangway on foot, return by a second dry approach, and verify both teams can still reach the original shed and breakwater sightline. |
| HARBOR-QUAY-WALK | Exploration UI · PM 10 | Once the landing opens, lead a walker from the torn net at the mending shed to the foot of the north gangway and the raised tide staff. From the last stop the player should see the pilot boat and find the dry east return. Reach all three stops by keyboard and touch and resume the walk midway from the journal. |

The playable landing joins the north gangway to the dry east ramp. Both teams can walk up, meet at the raised staff and return to the net shed or breakwater. Quay walk begins at the torn net and resumes at the previous stop through the journal. A standing photo on the deck carries its own place name. [In-game views](../../game/verification/arda-worlds/harbor-pilot-landing/landing-walk.jpg) · [Two-team routes](../../game/verification/arda-worlds/harbor-pilot-landing/release-walk.json) · [Player checks](../../game/verification/arda-worlds/harbor-pilot-landing/playtest.json)

## Cloudbell fern nursery and Overflow walk

| Ticket | Owner | Player experience and acceptance |
|---|---|---|
| CLOUDBELL-FERN-NURSERY | World design · PM 06 | Follow the overflow from the rain-chain court to a fern nursery. At the propagation bench, compare a tightly curled fiddlehead with an open frond and find matching pairs of leaflets at 2×. Connect the bench to the court and the conservatory paths by separate gates, test both teams in both directions, and preserve the copper rain chain and fog chimes. |
| CLOUDBELL-OVERFLOW-WALK | Exploration UI · PM 10 | Connect the hanging copper cups, the trough overflow and the new propagation bench in a three-stop walk. Give the player a clue at the overflow where the path leaves the court. Finish beside the two pots with a view of the open frond, and resume from the last stop through the journal on keyboard and touch. |
| WORLD-POSTCARD-SHORTCUT | Exploration UI · PM 10 | In any Explore world, press P over the camera to save the current frame and place caption during a walk. Keep movement focus, handle a held key once, and retain the regular save button for touch players. Check ordinary frames, a magnified landmark, and an animated scene. |

Players can now reach the nursery through the overflow gate or from the conservatory. Overflow walk starts at the copper cups and follows the trough to the propagation bench. A photo from inside the gates carries the nursery name. Both teams walked the courtyard and returned to the old rain chain or fog chimes. [Nursery photographs](../../game/verification/arda-worlds/cloudbell-fern-nursery/nursery-walk.jpg) · [Team routes](../../game/verification/arda-worlds/cloudbell-fern-nursery/release-walk.json) · [World postcards and guided walk checks](../../game/verification/arda-worlds/cloudbell-fern-nursery/playtest.json)

## Kiln mosaic workshop and journal downloads

| Ticket | Owner | Player experience and acceptance |
|---|---|---|
| KILN-MOSAIC-SETTERS-WORKSHOP | World design · PM 06 | Walk from the glazed samples into a roofed mosaic workshop, then take a second door back to the kiln arcade. At a sloped worktable, compare a blue-and-honey rosette with a partly laid one. From standing eye height at 2× find the loose, shaped piece that fits its missing petal. Walk both entrances and exits from both team spawns and preserve the fired tiles and original cone display. |
| KILN-ROSETTE-BENCH | Exploration UI · PM 10 | At the partly laid rosette, let the player seat the loose petal in its matching recess and lift it back onto the rack. Keep the reference rosette, lens and camera fixed and verify the grout line and complete motif at 2× on desktop and phone. |
| JOURNAL-DOWNLOAD-POSTCARD | Exploration UI · PM 10 | From a latest or pinned postcard in any world, download the original PNG again. Check the original filename, caption and bytes after changing worlds and reopening the journal on keyboard and touch. Keep the stamp album controls available. |

The worktable is inside the west MOSAIC door. The south door opens back onto the arcade. In Explore, Seat petal and Lift petal move the loose tile between its rack and the left board. The finished rosette stays in place for comparison. The field journal also lets players download any latest or pinned postcard from its preview. [Workshop photographs](../../game/verification/arda-worlds/kiln-mosaic-setters-workshop/player-walk.jpg) · [Two-team route](../../game/verification/arda-worlds/kiln-mosaic-setters-workshop/release-walk.json) · [Release checks](../../game/verification/arda-worlds/kiln-mosaic-setters-workshop/playtest.json)

## Glaze walk and the 24-world landmark directory

| Ticket | Owner | Player experience and acceptance |
|---|---|---|
| KILN-GLAZE-WALK | Exploration UI · PM 10 | Follow a three-stop walk from the stamped greenware to the fired glaze samples and the left mosaic workboard. At the fork, point to the matching door tiles. Resume after leaving for the journal on keyboard and portrait touch. At the workboard keep the direction, magnifier and Seat petal controls reachable together. |
| JOURNAL-LANDMARK-DIRECTORY | Exploration UI · PM 10 | Show a photographed landmark for every available world in the field journal. Select a photograph to arrive facing the real landmark, keep a way back to the previous viewpoint, and verify keyboard, portrait touch and older editions. |

Glaze walk follows the low clay board, the upright glazed samples and the left mosaic workboard. At the fork, the arrow tiles match the MOSAIC sign. Two invited players walked all three stops and used both doors in each direction. The journal’s Landmarks filter lets a visitor choose any of 24 photographed landmarks, cross into that world, and return to the previous camera and lens. [Walk in the local release](../../game/verification/arda-worlds/kiln-glaze-walk/player-walk.jpg) · [Two players](../../game/verification/arda-worlds/kiln-glaze-walk/team-walk.json) · [Directory and release checks](../../game/verification/arda-worlds/kiln-glaze-walk/playtest.json)

## Montréal stained-glass studio and landmark search

| Ticket | Owner | Player experience and acceptance |
|---|---|---|
| MONTREAL-TRANSOM-STUDIO | World design · PM 06 | Open the existing north workshop as a stained-glass studio. Enter from the covered market and return toward the bicycle delivery yard by a second door. At standing eye height compare an amber and red maple-leaf transom with its full-size paper drawing. Find the same three veins and small asymmetric notch at 2×. Check both teams and doors, the original façade, Bicycle walk and the furnished home. |
| JOURNAL-FIND-LANDMARK | Exploration UI · PM 10 | In the landmark directory, find any available world or landmark by typing some of its name, including unaccented spellings. Check keyboard and portrait touch, clear a missed search and reach the actual photographed location. |

Visit Maple Transom Studio opens at the market door. The red and amber glass and the full-size drawing share three veins and a notch on the right edge. The second door leads toward the bicycle delivery yard. Two players crossed both ways in one room, then retraced the four Bicycle walk stops. In the field journal, search either a city or a landmark name among the 24 photographed destinations. [Released studio](../../game/verification/arda-cities/montreal-transom-studio/studio-walk.jpg) · [Two-player visit](../../game/verification/arda-cities/montreal-transom-studio/two-player-route.json) · [Release checks](../../game/verification/arda-cities/montreal-transom-studio/playtest.json)

## Rain Gardens seed walk and expanded camera

| Ticket | Owner | Player experience and acceptance |
|---|---|---|
| RAIN-GARDENS-SEED-WALK | Exploration UI · PM 10 | Walk from the seed-packet cabinet to the calendula, cornflower and cosmos beds. Match the one, two and three tally marks on the packets to the plant labels. Lead both teams through the crossings to the north gate. Start and resume the walk from the field journal on desktop and phone. |
| WORLD-EXPANDED-VIEW | Exploration UI · PM 10 | Enlarge the walking view in every world with a camera button or F. Keep the same footing, heading, lens and current walk when returning. Let touch players move, magnify and save the enlarged native frame. Check the control in portrait, in a room preview and on keyboard. |

Seed walk follows the four reading points from the packet cabinet through the trial beds. The two outside corners clear the cornflower bed when players turn from either approach. The walk can be resumed from Guided walks. Expand view enlarges the native camera in all 24 worlds while keeping the lens, footing and current walk. [Seed walk photographs](../../game/verification/arda-worlds/rain-gardens-seed-walk/seed-walk.jpg) · [Touch view](../../game/verification/arda-worlds/rain-gardens-seed-walk/expanded-phone.png) · [Release tests](../../game/verification/arda-worlds/rain-gardens-seed-walk/playtest.json)

## Opal arch tracing yard and postcard framing grid

| Ticket | Owner | Player experience and acceptance |
|---|---|---|
| OPAL-ARCH-TRACING-YARD | World design · PM 06 | Open a sheltered stonecutter’s yard between the camera obscura terrace and the viaduct passage. Compare a seven-stone arch and its contrasting keystone with a full-size radial drawing. Count the joints and find the centerline on desktop and phone. Both teams must reach both entrances and continue to the obscura and bridge without blocking the old paths. |
| WORLD-POSTCARD-GRID | Exploration UI · PM 10 | In all 24 worlds let players line up a postcard using thirds in the expanded camera. Keep the guides visible over light stone and dark scenery, and leave them out of the saved picture. Check keyboard and touch, including at 320 pixels. |

Visit Arch Tracing Yard leads to the west gate. Inside, the seven cut stones sit beside a full-size tracing with a suspended plumb bob. Both teams walked from the passage to the camera obscura and in the opposite direction. The expanded camera offers a framing grid across all 24 worlds. [Yard photographs](../../game/verification/arda-worlds/opal-arch-tracing-yard/yard-walk.jpg) · [Player routes](../../game/verification/arda-worlds/opal-arch-tracing-yard/two-player-route.json) · [Release checks](../../game/verification/arda-worlds/opal-arch-tracing-yard/playtest.json)

## Gauge walk and journal search

| Ticket | Owner | Player experience and acceptance |
|---|---|---|
| TIDEGLASS-GAUGE-WALK | World design · Exploration UI · PM 10 | From the south approach, read the 60 cm and 110 cm floats, cross the raised timber deck and descend the north ramp toward Float Hall. Choose distinct reading stops with room to turn. Verify the walk from both teams and the journal on keyboard and portrait touch. |
| JOURNAL-SEARCH-WALKS | Exploration UI · PM 10 | In Guided walks, search across the available cities, route names and stops. Open a matching walk, resume from a checkpoint and clear a missed search. Check keyboard and portrait touch, including unaccented spellings and independent landmark searches. |
| JOURNAL-LANDMARK-CLUES | Exploration UI · PM 10 | Search the visual clues in all 24 worlds, for example “eight spokes”. Show the matching clue on its result, travel to the landmark and return with the original camera and lens. |

The journal now finds 19 walks by city, title or stop and 24 landmarks by clue. Both teams traversed the four stops in both directions. [Images](../../game/verification/arda-worlds/tideglass-gauge-walk/gauge-walk.jpg) · [Reading checks](../../game/verification/arda-worlds/tideglass-gauge-walk/reading-proof.json) · [Route](../../game/verification/arda-worlds/tideglass-gauge-walk/two-player-route.json)

## Frontlines · 24 sectors

| Ticket | Owner | Player experience and acceptance |
|---|---|---|
| FRONTLINES | Environment · Navigation · Gameplay · QA | Rework all 24 existing sectors for the resistance and machine conflict. Preserve districts and controls, match cover and ramps to physics, verify team routes and bots, test rendering and opt-in sound, compare identical views and document limits for every sector. |

All 24 sectors have paired approach views, a human outpost, a machine installation, an elevated crossing and a ground return. The final layout has 76 new solids. Across 1,536 opposing spawn pairs, direct openings fell from 623 to 218. All 2,368 bot trips and 31 automated rooms passed. [Visual review](../../game/verification/arda-worlds/frontlines/index.html) · [Sector results and limits](../../game/verification/arda-worlds/frontlines/README.md)

## Opening tests and crossing tours

| Ticket | Owner | Player experience and acceptance |
|---|---|---|
| FRONTLINES-LOAD | Rendering · QA | Measure sustained frame times on a moving route with a full room. Compare detail settings at consistent resolution. Keep cover, movement and player visibility unchanged across tiers. |
| CROSSING-TOUR | Environment · Exploration UI · PM 10 | Give every crossing its own materials and a three-stop tour. Keep the tour local, restore the original camera and lens, and cross each deck on foot in three stances. |

All 24 sectors passed the 72 movement trials and all 72 stops on each of desktop and portrait touch. The 78 solids screen 18 more opposing pairs at spawn. The team-swapped races now split first entries 64 to 64 on Rosevault, 66 to 62 on Breakwater and 48 to 80 on Rime Ferry. These are automated first arrivals. The full-room test measured three moving routes on one GPU and reproduced a slow frame interval on Rosevault. [Comparison gallery](../../game/verification/arda-worlds/openings/index.html) · [Measurements and limits](../../game/verification/arda-worlds/openings/README.md) · [Bot races](../../game/verification/arda-worlds/openings/races.json) · [Repeat measurement](../../game/verification/arda-worlds/openings/repeat.json)

### RIME-VISIBILITY · Gameplay and QA

The moving-room sample missed exposed actors on Rime Ferry. A repeatable close encounter now checks server and bot sight while Amber moves behind the tall screen. All three settings drew the courier in the open and hid it behind cover on both tracks. This adds a regression check for the screened lane. [Walking](../../game/verification/arda-worlds/openings/ferry-walk.jpg) · [Crouching](../../game/verification/arda-worlds/openings/ferry-crouch.jpg) · [Results](../../game/verification/arda-worlds/openings/ferry.json)

## Opening routes and Rosevault rendering

| Ticket | Owner | Player experience and acceptance |
|---|---|---|
| ROSEVAULT-FRAMES | Rendering · QA | Investigate the repeated 50.1 ms p95 interval in a 16-seat room. Profile the static pass and actor draws separately, reduce avoidable work and compare the same moving inputs before and after. Keep visible actors, cover and depth occlusion unchanged across settings. |
| EXPOSED-APPROACHES | Level design · Navigation · PM 10 | Improve the seven-opponent opening at Tideglass Works and the 12 m route gap at Reedline Conservatory. Keep access to both gauges and the bird hide. Repeat the swapped-team races and check the remaining five-opponent approach on Breakwater. |

Both tickets have a verified local build. The renderer passed 480 pixel comparisons and 139,152 floor samples across 24 sectors. Static vertex submissions fell 53.4% and total draw calls fell 16.8%. Eleven sectors needed more draw calls. In the three revised sectors, exposed spawn pairs fell from 39 to four. First arrivals in the swapped-team runs were 56 / 72 on Tideglass, 62 / 66 on Reedline and 65 / 61 with two ties on Breakwater. The Tideglass time gap narrowed while the actual distance gap grew. [Gallery and sector tables](../../game/verification/arda-worlds/approaches/index.html) · [Results and scope](../../game/verification/arda-worlds/approaches/README.md) · [Same-tape measurements](../../game/verification/arda-worlds/approaches/performance.json)

## Opening sightlines and Frostwheel

| Ticket | Owner | Player experience and acceptance |
|---|---|---|
| OPENING-SIGHTLINES | Level design · Gameplay · PM 10 | Reduce exposure on Glaze Circuit and Salt Archive, now at 24 and 22 of 64 pairs. Protect the four Glaze Circuit seats facing six opponents. Compare team-swapped arrivals and first sight while retaining side routes and room access. |
| FROSTWHEEL-CROSSING | Navigation · QA | Test the 10.5 m gap to the deck centre with paired movement. Relocate the crossing only if the controlled timings improve. Preserve both ramps, bypasses, the journal route and house entrances. |
| SMALL-SCENE-COST | Rendering · QA | Profile the 11 sectors with more draw calls in the comparison table. Reuse matched camera movement on the most affected routes. Accept further batching only with stable coverage, actor masks and frame timing. |

All three sectors passed the swapped-team runs with no direct opening pairs remaining. Six new cover pieces fit the collision geometry. The Frostwheel crossing moved and the previous 128 / 0 first-arrival split became 62 / 66. Amber’s path to the exact centre remains 5.372 m longer. Direct openings across all 24 sectors fell from 165 to 119. All 16 distinct directed walks in the affected sectors retained their original movement. [Street and roof comparisons](../../game/verification/arda-worlds/sightlines/index.html) · [Paired trials](../../game/verification/arda-worlds/sightlines/races.json) · [Original paths](../../game/verification/arda-worlds/sightlines/paths.json)

All 24 sectors now submit fewer static WebGL calls on browsers supporting multi-draw. Both rendering paths matched the reference across 480 views. Parallax’s median render time fell at all three settings. The p95 of the matched timestamp medians rose at all three, with the largest increase on Low. [Rendering results](../../game/verification/arda-worlds/sightlines/README.md) · [Parallax comparisons](../../game/verification/arda-worlds/sightlines/performance.json)

## Transfer routes

| Ticket | Owner | Player experience and acceptance |
|---|---|---|
| SWITCHYARD-OPENINGS | Level design · Art · QA | Reduce the 14 exposed pairs at Switchyard. Use the stripped evacuation cab and machine press to orient the player. Check that a new arrival can reach either flank and that cover fits the server geometry. |
| KESTREL-OVERLOOK | Gameplay · Navigation | Protect the start with five opponents in sight on Kestrel Cableway. Compare first contact and paired deck arrivals from every start, including both return routes. |
| SPINDLE-ARRIVALS | Level design · Navigation · PM 10 | Measure the 10 m difference in centre routes at Spindle Quay with exact-centre timing and side-swapped runs. Keep the sail loft, market exits and quay ramps open. Check the full authored walk in each direction. |
| PARALLAX-TAIL | Rendering · QA | Isolate the Low spikes at 7.50 and 8.42 seconds on the [paired replay](../../game/verification/arda-worlds/sightlines/timestamps.json). Compare the same tape with the extension toggled and effect uploads held constant. Preserve depth, actor masks and the median improvement. |

The three revised sectors passed all gameplay and route checks. Switchyard has four open pairs along the centre track and 34 full rail return trips. Kestrel has zero open pairs, though first moving contact occurs 0.184 s earlier. The Spindle crossing moved after the baseline recorded 127 / 1 first arrivals. The new deck split was 64 / 64. The exact-centre median time gap is now one simulation tick. Across all 24 sectors, exposed starts fell from 119 to 102 of 1,536 pairs. Human match results remain unmeasured. [Gallery](../../game/verification/arda-worlds/relay/index.html) · [Races](../../game/verification/arda-worlds/relay/races.json) · [Rail returns and routes](../../game/verification/arda-worlds/relay/routes.json)

The [Parallax test](../../game/verification/arda-worlds/relay/diagnostic.json) reproduced both slow timestamps with and without multi-draw. All 101 effect uploads matched. The cause remains open. [Switchyard](../../game/verification/arda-worlds/relay/switchyard.json) retained actor visibility across all three settings. The [paired camera test](../../game/verification/arda-worlds/relay/views.json) isolates added scene cost from the new deck viewpoint. The 21 unchanged sectors retained their static counts. [Methods and limitations](../../game/verification/arda-worlds/relay/README.md)

## Signal works

| Ticket | Owner | Player experience and acceptance |
|---|---|---|
| INK-JUNCTION-LANES | Level design · Art · QA | Reduce the 12 open starting pairs at Ink Junction. Keep the letterpress floor, book exchange and the original guide walk reachable. Verify both teams’ routes and photograph the new cover against the same camera. |
| RESONANCE-SIGHT | Gameplay · Navigation | Reduce the 11 direct pairs and four-opponent peak on Resonance. Check moving contact and team-swapped deck arrivals while preserving access to the instrument maker’s bench and radio terrace. |
| LIFT-ARRIVALS | Level design · Navigation · PM 10 | Test the 9.1 m difference in centre routes at Cerulean Lift before any relocation. Compare first deck entry, exact-centre travel and access to the tile workshop and pavers’ yard. |
| QUAY-RENDERING | Rendering · QA | At fixed poses on Spindle Quay, separate visible work from hidden ranges in the new market view. Validate changes with a paired 16-seat replay, actor masks, all tiers and identical pixel checks. |

The [three new settings](../../game/verification/arda-worlds/signal/index.html) are installed. Four print cabinets eliminated twelve opening pairs. Three speaker cases left only the line along the radio footpath. A 2.08 m move at the market clinic reduced the exact-centre median time gap from 0.867 to 0.325 s. Each sector recorded 63 Cyan and 65 Amber first entries over 128 side-swapped [races](../../game/verification/arda-worlds/signal/races.json). All [18 walk directions](../../game/verification/arda-worlds/signal/paths.json) matched 15,212 prior frames. Human win rates remain unknown.

[All 24 sectors](../../game/verification/arda-worlds/signal/index.html#sector-01) have fresh comparisons with the original street views. Across 384 starts, 80 of 1,536 opposing pairs remain open. The static test now rejects empty images, resolves missing floor heights and aims four 3× boundary views at visible structures. Use the [corrected paired results](../../game/verification/arda-worlds/signal/views.json) for cost comparisons. The previous run had 192 potentially invalid frames. The new side-plane check saved 812,085 vertices at identical geometry. At Spindle Quay the [range audit](../../game/verification/arda-worlds/signal/performance.json) identified every removed triangle outside the frustum. [Limits and per-sector results](../../game/verification/arda-worlds/signal/README.md)

## Dispatch routes

| Ticket | Owner | Player experience and acceptance |
|---|---|---|
| COIL-COURIER | Level design · Art · Navigation | Give the courier vehicle a distinctive parcel rack and a depot dispatch point below the machine crane. Protect the seat exposed to four opponents and reduce ten direct pairs. Preserve the print walk, home entrances and covered market approaches. |
| PARALLAX-ARRAY | Gameplay · Art · QA | Reduce eleven direct pairs around the optical array. Make the repaired antenna recognisable from either lane. Keep sight through the dome entrances and check the two previously slow Low timestamps with the material tiles loaded. |
| OPAL-PIER | Art · Level design · QA | Distinguish the survey van with levelling gear and a field survey rack. Break the eleven opening sightlines without obstructing the tracing yard, arch walk or the two pier routes. |
| SAFFRON-CENTRE | Navigation · PM 10 | Compare all 16 centre arrivals and 128 side-swapped races before moving the deck. Test the 8 m grid gap, five remaining sightlines and both ways through the salt works. |

[Four sectors released](../../game/verification/arda-worlds/dispatch/index.html). The courier truck and survey vehicle now carry distinct cargo. The array has a repaired antenna, a receiver and a working sightline through each dome approach. The tideworks deck moved after 16 centre trials found a 2.517 s median gap. The gap is now 0.050 s, with a 0.867 s gap at first flat entry. [Three approach trials](../../game/verification/arda-worlds/dispatch/races.json) · [Tideworks races](../../game/verification/arda-worlds/dispatch/saffron.json)

The four layouts reduced exposed starting pairs from 37 to five. There are 48 across [all 24 sectors](../../game/verification/arda-worlds/dispatch/index.html#sector-01). All 512 swapped races, [96 access trips and 35 original dome views](../../game/verification/arda-worlds/dispatch/access.json) and [48 directed walks with 40,284 matching frames](../../game/verification/arda-worlds/dispatch/paths.json) passed. The [previous recording](../../game/verification/arda-worlds/dispatch/diagnostic.json) still shows a delay at 8.42 s, even with the material tiles loaded. The [new replay](../../game/verification/arda-worlds/dispatch/performance.json) has matching visibility across settings. The new sights add geometry at identical poses. [Measured costs and limitations](../../game/verification/arda-worlds/dispatch/README.md)

## Canopy routes

| Ticket | Owner | Player experience and acceptance |
|---|---|---|
| RAIN-SEEDBANK | Art · Gameplay · Navigation | Shelter the start exposed to four opponents. Show where the resistance moved the seed stock when the survey head took the gardens. Keep the nursery, seed walk and both damp paths open. |
| KILN-FOUNDRY | Level design · Art · QA | Give the furnace and the improvised first-aid post distinct silhouettes. Reduce the nine opening pairs while preserving the mosaic workshop, guide walk and equal median deck lengths. |
| CLOUDBELL-CROWN | Art · Gameplay · QA | Make the occupied glass crown readable from each approach. Protect the water crew from the three-opponent peak without blocking the fern nursery. Retest the eight exposed pairs. |
| DYE-CENTRE | Navigation · PM 10 | Check the 6 m grid gap with all 16 centre arrivals and 128 side-swapped races. Keep the dye yard and residential walks intact and measure first entry separately from the centre. |
| ARRAY-FRAME | Rendering · QA | Retest the old 8.42 s delay using the same tape. Isolate the submitting thread and GPU wait before changing batching. Measure the extra detail at Coil Market and Parallax at fixed viewpoints. Preserve actor masks and cover silhouettes across all settings. |

[Four sectors released](../../game/verification/arda-worlds/canopy/index.html). The seed exchange, casting hall, glass crown and dye court now have distinct skylines and interior fittings. Eight additional solids reduced direct starting pairs from 31 to two on these maps. Both remaining pairs look along Kiln Arcade's central walk. [All 24 sectors](../../game/verification/arda-worlds/canopy/index.html#sector-01) together retain 19 direct starting pairs. The comparison now shows the district, street and crossing for each one.

[512 races](../../game/verification/arda-worlds/canopy/races.json), [128 entrance trips](../../game/verification/arda-worlds/canopy/access.json) and [132 walks](../../game/verification/arda-worlds/canopy/paths.json) passed. Cloudbell and Dyer’s Cut reached 63 / 65 and 65 / 63 first entries. Dyer’s centre time gap fell to 0.067 s, with Amber covering 9.605 m more. [Longer bot rooms](../../game/verification/arda-worlds/canopy/encounters.json) confirmed contact after the short tests ended. Human balance remains open.

The Parallax effect now samples an offscreen wrist without building its mesh. The [original 8.42 s sample](../../game/verification/arda-worlds/canopy/frames.json) fell from 2.80 to 0.35 ms over six repetitions. [Release geometry](../../game/verification/arda-worlds/canopy/parity.json) matched in all 21,210 cases. [Fixed views](../../game/verification/arda-worlds/dispatch/views.json) put the previous additions at 183,528 vertices in Coil Market and 116,010 in Parallax. Both costs were unchanged in Canopy. [Measured costs and limits](../../game/verification/arda-worlds/canopy/README.md)

## Folio · December 18

[CINDER-BINDERY, BREAKWATER-PILOT and SWITCHYARD-RAILS](../../game/verification/arda-worlds/folio/README.md) passed. Cinder’s second stack screens the three shots from Cyan 7. Moving the deck 4.27 m shifted first arrivals from 111 / 17 to 65 / 62 with one tie, with a 0.041 s median centre gap. Breakwater's three posts keep both approaches open. The remaining shot lies on the north gangway. Switchyard’s four exposed seat pairs lie on the straight centre rail. [34 rail trips and 176 entrance round trips](../../game/verification/arda-worlds/folio/access.json) explain which routes to protect. [42 directed walks](../../game/verification/arda-worlds/folio/paths.json) retained all 19,547 movement frames.

[District view](../../game/verification/arda-worlds/folio/district-hall-1120.png) is available from all three front-line stops. [Keyboard](../../game/verification/arda-worlds/folio/tour-1120.json) and [touch](../../game/verification/arda-worlds/folio/tour-320.json) each returned from all 72 stops across 24 sectors. DISTRICT-RETURN passed in Cinder Library, covering a nested scenic visit, postcard, movement before return and direct progression from stops two and three. GARDEN-DETAIL removed [424 hidden triangles](../../game/verification/arda-worlds/folio/garden.json), saving 16,620 vertices over 20 frames.

The [long-room check](../../game/verification/arda-worlds/folio/encounters.json) now records first sight and impact coordinates in Cinder Library and Dyer’s Cut. Dyer’s opening sight was at a separation of 37.19 metres. First impacts came at 2.85 metres after 19.529 s in both samples. [Reproduce on another machine](../../context/TECHNICAL.md#folio-checks).

## Loom · December 18

[DYE-APPROACH](../../game/verification/arda-worlds/loom/dye.json) moved the western deck 0.280 m, reducing Amber’s median centre distance by 0.504 m and the timing gap to 0.008 s. Both absolute medians rose slightly. We verified the new grounding and a complete return at the wall, all 30 signed walks and the hanging cloth from two angles. [TUG-DETAIL](../../game/verification/arda-worlds/loom/tug.json) removed 426 concealed triangles and retained the actor masks. [RAIL-APPROACH](../../game/verification/arda-worlds/loom/rail.json) retained both original starts because the off-axis tests changed accepted movement.

[Other side](../../game/verification/arda-worlds/loom/index.html#17) now faces along the return ramp on every map. The two approaches in Dyer’s Cut point toward the heron tilework and the water meter. [All 144 traversals](../../game/verification/arda-worlds/loom/crossings.json) passed, including the shorter approaches by walls. [Keyboard](../../game/verification/arda-worlds/loom/tour-1120.json) and [touch](../../game/verification/arda-worlds/loom/tour-320.json) preserve the side through a district visit. [Reproduction](../../context/TECHNICAL.md#loom-checks).

## Transfer · December 18

CO accepted the [24-sector review](../../game/verification/arda-worlds/transfer/README.md). The [atlas](../../game/verification/arda-worlds/transfer/index.html#24) opens at Rosevault. Use **Latest changes** on either station approach to see where the luggage moved. [Reproduction](../../context/TECHNICAL.md#transfer-checks).

| Ticket | Owner and review | Result |
|---|---|---|
| ROSE-COST | Rendering · Art | [Station geometry](../../game/verification/arda-worlds/transfer/rose.json) saved 86,370 submitted vertices in isolation. With the relocated benches, cases and cart the net saving is 86,178. The crossing lane has zero furniture faces in its clearance volume. |
| DYE-CONTACT | Navigation · Gameplay | [Six rooms](../../game/verification/arda-worlds/transfer/contact.json) had active patrols but no visible opponent in range through 14 s. Retain the 22 m rule and the existing layout. |
| COIL-SUBMISSIONS | Rendering · QA | [Grouped paving finishes](../../game/verification/arda-worlds/transfer/coil.json) took 907 calls down to 779 over 20 views. Rail pier occlusion, shadows and storefront pixels matched. |
| OUTER-WORKS | Art · Level design | [Eleven landmarks](../../game/verification/arda-worlds/transfer/perimeter.json) remain at least 6.218 m beyond ten play areas. The 48 crossing clues describe the view in each direction. All 286 recorded walks and 144 crossing tests passed. |

## Sill · December 18

CO accepted the [release review](../../game/verification/arda-worlds/sill/README.md). See the [crossing](../../game/verification/arda-worlds/sill/index.html#1) and [reproduction steps](../../context/TECHNICAL.md#sill-checks).

| Ticket | Owner and review | Result |
|---|---|---|
| ROSE-IMPORT | Rendering · QA | [Six fresh contexts per build](../../game/verification/arda-worlds/sill/startup.json) gave median mesh preparation of 93.90 → 25.15 ms. The [35 ordered meshes, shadows and 16-seat actor samples](../../game/verification/arda-worlds/sill/rose.json) match. First-frame timing is sensitive to other GPU work. |
| SALT-DISTANCE | Art · Rendering | [Southern elevator](../../game/verification/arda-worlds/sill/salt.json) saved 3,102 vertices at the same 129 calls across 20 views. Preserve collector order. A rejected ordering changed eight pixels. Without multi-draw the selected version saves 16 calls and submits 16,098 more vertices. |
| SIGNAL-READ | Level design · QA | A 2.4 m cabinet shields the ramp without blocking the centre rail. [Screen tests](../../game/verification/arda-worlds/sill/cabinet.json) cover three levels of detail. [Opening trials](../../game/verification/arda-worlds/sill/nav.json) showed 37 later contacts and none earlier, with 64 first entries per side. Four spawn pairs still see one another. |

## Capstan · December 18

CO accepted [Capstan](../../game/verification/arda-worlds/capstan/README.md). [Cover view](../../game/verification/arda-worlds/capstan/index.html#11) opens a different defensive position in each sector. [Reproduction](../../context/TECHNICAL.md#capstan-checks).

| Ticket | Owner and review | Result |
|---|---|---|
| SAFFRON-SIGHT | Level design · Navigation | [Clinic winch](../../game/verification/arda-worlds/capstan/latest-11.jpg) blocks both starting rays in both directions. First entries changed from 61/67 to 60/68. The centre gap held at 0.050 s. [Five of 128 moving contacts](../../game/verification/arda-worlds/capstan/nav.json) occurred earlier. |
| KILN-RETURN | Art · Gameplay | [Casting trolley](../../game/verification/arda-worlds/capstan/latest-04.jpg) delays ten of 128 contacts. It leaves the centre route and both exposed spawn pairs intact. The 10 cm correction brings minimum starting clearance to 1.486 m. |
| SALT-FALLBACK | Rendering · QA | [Collector grouping](../../game/verification/arda-worlds/capstan/salt.json) saves 23,808 vertices without multi-draw and 960 with it over the 20 standard views. Keep measuring boundary views separately. |
| COVER-VIEW | Client · QA | [All 24 views](../../game/verification/arda-worlds/capstan/cover.json) give at least one metre of forward movement. Each viewport verified 48 side returns with zoom. |

## Enamel · 18 December 2026

CO accepted the CTO team’s [field review](../../game/verification/arda-worlds/enamel/README.md) for all 24 maps. The crew plates identify the human side of each outpost. The automation and navigation checks retain the Capstan layout.

| Ticket | Owner | Outcome |
|---|---|---|
| KILN-CONTRAST | Art · QA | [Both sides](../../game/verification/arda-worlds/enamel/contrast.json) gained contrast for both teams and stances at three detail levels. The tile treatment retains 1,072 triangles, the same shadow under the trolley and the same actor masks. |
| SAFFRON-ENTRY | Navigation · Gameplay | Retained the existing winch. Of [15,058 sampled footprints](../../game/verification/arda-worlds/enamel/entry.json), all 498 that improved entry with the required sight and timing brought at least one contact forward by 2.333 s or more. |
| QUAY-RETURN | Level design · Art | [Eight configurations](../../game/verification/arda-worlds/enamel/quay.json) showed why a centre housing would stop the landing walk. Keep the tug, hose and single visible starting pair. A flat hatch could mark the ladder locker in a later art pass. |
| CREW-MARKS | Web client · Art · QA | Added [24 two-sided plates](../../game/verification/arda-worlds/enamel/crew.json). A visitor can zoom, save a postcard and return to the previous view. [Keyboard](../../game/verification/arda-worlds/enamel/tour-1120.json) and [touch](../../game/verification/arda-worlds/enamel/tour-320.json) exercised both outpost orders. |

## Brass · 18 December 2026

The CTO team and CO reviewed the [Brass comparisons](../../game/verification/arda-worlds/brass/README.md). Machine log is available opposite Crew mark at every outpost. The service screens are part of the scene, with no extra effects or audio in a match.

| Ticket | Owner | Accepted evidence |
|---|---|---|
| COIL-RACK | Rendering · Art | [67 buried faces removed](../../game/verification/arda-worlds/brass/coil-rack.json). Both truck sides, the survey van, shadow, 72 actor masks and controls and 130 frames matched. One 3× reverse view submitted 450 more vertices. All 20 views together saved 17,496 with multi-draw. |
| SWITCHYARD-SIGHT | Navigation · Gameplay | [Two continuous faces](../../game/verification/arda-worlds/brass/switch.json) widened 20 cm toward the rail. Eight approaches spent 380 ticks in the initial line of sight, down from 462. The four starting pairs remain visible. Retain both offsets, 34 rail trips, all 128 first-contact times and the 64/64 entry split. |
| QUAY-HATCH | Environment art · QA | [46 isolated views](../../game/verification/arda-worlds/brass/quay.json) localised the change to the hatch. Access beside the tug and 22 pier walks remained clear. |
| MACHINE-LOG | Web client · Environment art | [24 two-sided diagrams](../../game/verification/arda-worlds/brass/machine.json) in the existing machine bodies. Both tour orders, camera height, zoom, saved postcards and route returns passed on [keyboard](../../game/verification/arda-worlds/brass/tour-1120.json) and [touch](../../game/verification/arda-worlds/brass/tour-320.json). |

## December 18 · Porter

| Ticket | Owner | Outcome |
|---|---|---|
| ROSEVAULT-PLATFORM | Environment art · QA | Seven distinct fittings share the existing footprints. The [two sides of the relay](../../game/verification/arda-worlds/porter/index.html#5) are visible at the platform. All 42 sampled outlines and 78 actor masks match Brass. |
| COIL-REVERSE | Rendering · QA | [Truck and undercarriage](../../game/verification/arda-worlds/porter/coil-summary.json) saved 222 vertices on the reverse 3× view on each path. The 20 views saved 8,472 multi-draw vertices and 6,360 ordinary ones. Multi-draw uses one extra range. |
| OPAL-APPROACH | Navigation · Gameplay | An offset [survey cabinet](../../game/verification/arda-worlds/porter/opal-cabinet.jpg) shortens the first mutual sight window from 137 to 28 ticks on both deck assignments. The starting pair remains visible. All 32 seat/mark trips and 128 first contacts match. The [moving check](../../game/verification/arda-worlds/porter/sight-opal-viaduct.json) follows both directions over six seconds. |

## December 18 · Marquee

| Ticket | Owner | Outcome |
|---|---|---|
| ROSEVAULT-SIGN | Environment art · QA | [Two-sided lettering](../../game/verification/arda-worlds/marquee/sign.json) passes the equal-distance, angle and depth checks in WebGL and Canvas. The station keeps its original mounts. |
| PLATFORM-VISITS | Web client · QA | [Eight stops](../../game/verification/arda-worlds/marquee/panels.json) from each approach. The near ticket slot and reverse timetable cameras moved sideways to clear the first metre. Pointer, keyboard, return, zoom, scenic detour and postcard checks passed on the tested layouts. |
| PLATFORM-COST | Rendering · QA | [Barrier isolation](../../game/verification/arda-worlds/marquee/platform-cost.json) saved 42 triangles, 6,354 multi-draw vertices and 7,698 ordinary vertices over 20 views. With the new two-sided lettering the full station saves 3,066 vertices and one range versus Porter. |
| OPAL-RETURN | Gameplay · Navigation | [Eight signed returns and 16 lateral legs](../../game/verification/arda-worlds/marquee/opal-return.json) preserved sight on both clear lanes and screened each stopped player. The negative controls with a removed, lowered or centred cabinet all failed as expected. |
| RIME-FERRY-SIGNAL | Environment art · Narrative | [Lantern](../../game/verification/arda-worlds/lantern/README.md) connects the two seed trays to the signal, locked gate and waiting ship. The receiver, gate and quay form an optional loop from either ramp. |
| FERRY-READABILITY | Web client · QA | [Signal](../../game/verification/arda-worlds/lantern/ferry-signal.json) and [canal](../../game/verification/arda-worlds/lantern/ferry-lock.json) passed at both zooms. The deck sees the receiver. The shelter screens the nursery. Both teams completed the signed dock walk and two lines of one ground return in each stance. |
| PLATFORM-RETURN | Rendering · QA | [Rosevault](../../game/verification/arda-worlds/lantern/platform-cost.json) saves 2,064 submitted vertices over 20 multi-draw views, with one additional range. Both 3× forward paths save 72 vertices. The full station remains 6,975 vertices over Brass. |
| FERRY-BANKS | Navigation · Web client | [Both banks](../../game/verification/arda-worlds/ember/ferry-banks.json) restores a magnified or moved crew view. Four [server circuits](../../game/verification/arda-worlds/ember/ferry-return.json) reached the bend. The receiver is visible across the canal. The canal still blocks a pulse. |
| COALCLAY-CHARGE | Environment art · Narrative | [Ember](../../game/verification/arda-worlds/ember/README.md) connects two repaired jars, three locked kilns and five live cells. The optional bridge view moved 1.22 m to keep all three locks inside the 2× frame. [Four circuits](../../game/verification/arda-worlds/ember/coalclay-return.json) covered both ramps, seven gates, three rooms and both archived walks. |
| FERRY-COST | Rendering · QA | [Hull and gate](../../game/verification/arda-worlds/ember/ferry-cost.json) saved 144 triangles and 4,152 multi-draw vertices across 20 views. The close images and shadow stayed identical. Retain the outer granite seam. |
| COALCLAY-TURN | Navigation · QA | [Twelve steering runs](../../game/verification/arda-worlds/carbon/coalclay-turn.json) completed through the wheelwright arch. Two forced stops led to two successful replans. A 6 mm clearance for the exact-stop QA driver resolved its original stall. Both teams still reached all seven doors in both stances. |
| INK-PRESS | Environment art · Narrative | [Carbon](../../game/verification/arda-worlds/carbon/README.md) links the van’s final impression, three posted sheets, the AI relay and two clock horns. [Delivery lane](../../game/verification/arda-worlds/carbon/delivery-lane.json) and [On air](../../game/verification/arda-worlds/carbon/on-air.json) restore their own cameras. All 72 actor masks matched. |
| COALCLAY-COST | Rendering · QA | [Kiln comparison](../../game/verification/arda-worlds/carbon/kiln-cost.json) removes 884 duplicate relief positions and five buried faces. Both draw paths saved 366 submitted vertices over 20 views with unchanged calls. All 96 close frames, 40 static frames and 144 actor masks matched Ember. |
| FROSTWHEEL-PRESS | Environment art · Narrative | [Spindle](../../game/verification/arda-worlds/spindle/README.md) connects the roof wheel to the medical clasp and the jammed die to four empty moulds. The market and the closed loading bay mark opposite ends of the deck. [Market stoops](../../game/verification/arda-worlds/spindle/market-stoops.json) and [Rescue steps](../../game/verification/arda-worlds/spindle/rescue-steps.json) restore their own cameras. |
| FROSTWHEEL-EGRESS | Navigation · QA | [Four circuits](../../game/verification/arda-worlds/spindle/frostwheel-return.json) include the 59 m rescue walk, all eight doors, five rooms, ten archived walk directions and both crossing lanes. All 22 bot legs finished with one plan each. Shortening one strap restored an obscured actor pixel. All 72 depth masks matched. |
| INK-COST | Rendering · QA | [Studio comparison](../../game/verification/arda-worlds/spindle/ink-cost.json) removed 66 hidden triangles. The shared panel utility saves 444 source positions on the press, relay and clock. Across 20 views the two draw paths saved 7,506 and 3,858 submitted vertices. All 144 rain images, 40 fixed frames and 144 masks matched. |
| RESONANCE-BEATS | Environment art · Narrative | [Cadence](../../game/verification/arda-worlds/cadence/README.md) connects the five amber radio keys, horn tower and marked trawler. The four-pulse relay feeds the centre channel. [Radio lane](../../game/verification/arda-worlds/cadence/radio-lane.json) and [Centre strip](../../game/verification/arda-worlds/cadence/centre-strip.json) work on touch and keyboard. Both rendering paths passed 144 feature checks in total. |
| RESONANCE-RETURN | Navigation · QA | [Four player circuits](../../game/verification/arda-worlds/cadence/resonance-return.json) cover five rooms, four doors, both crossing lanes and six inspection points. All eight seawall pushes stopped at x = 9.6. Both bots completed all 22 legs with one plan per leg. All 108 actor depth masks matched. |
| FROSTWHEEL-COST | Rendering · QA | [Four hidden faces](../../game/verification/arda-worlds/cadence/snow-cost.json) saved 360 multi-draw and 168 fallback vertices with no single-view increase. Removing all 24 candidate faces had raised the submission count. The accepted version retained all 144 native images, 40 fixed frames, 144 masks and baked shadow. |
| CERULEAN-LIFT | Environment art · Narrative | [Hoist](../../game/verification/arda-worlds/hoist/README.md) shows the seized cable and the porters’ route to the clinic. Brake drum and Clinic pulleys return to their own stops on phone and desktop. [Compare both sides](../../game/verification/arda-worlds/hoist/index.html) at two magnifications. |
| DYERS-CONTACT | Navigation · QA | [Controlled trials](../../game/verification/arda-worlds/hoist/dyers-contact.json) matched Cadence under four schedules. One close target crossed the aim line before firing was allowed. No replay of the original clock is available. |
| CERULEAN-RETURN | Navigation · QA | [Four circuits](../../game/verification/arda-worlds/hoist/cerulean-return.json) covered both stances and teams, both ramps, the bypass, seven rooms and the market doors. Two bots completed 26 legs on their first plans. |
| GLAZE-BOWL | Environment art · Narrative | [Sprout](../../game/verification/arda-worlds/sprout/index.html) links the red reject clamp to the gold repair and a gable full of seedlings. Both sides of each bowl keep the old backing after exposed silhouettes in the first pilot. [52 comparisons and 72 actor checks](../../game/verification/arda-worlds/sprout/glaze.json). |
| CERULEAN-COST | Rendering · QA | [Eight wall faces and submission order](../../game/verification/arda-worlds/sprout/clinic-cost.json) saved 10,680 multi-draw vertices and 12,600 fallback vertices in 20 fixed views. All 156 close views, 66 depth comparisons, actor masks and shadow matched. |
| GLAZE-RETURN | Navigation · QA | [Four circuits](../../game/verification/arda-worlds/sprout/glaze-return.json) retained the 43.28 m trip from Reject lane to the growers via Kiln vents. Both bots finished 36 legs in total without replanning. Follow up on two scripted recoveries at one doorway. |
| COIL-SEAL | Environment art · Narrative | [Postmark](../../game/verification/arda-worlds/postmark/index.html) traces a letter from the sorting clamp to the courier’s wax seal. Gate 07 reads correctly from both directions. Two drawers now carry envelopes. [56 comparisons and 108 actor checks](../../game/verification/arda-worlds/postmark/coil.json). |
| GLAZE-COST | Rendering · QA | [Grouped rack finishes and hidden faces](../../game/verification/arda-worlds/postmark/glaze-cost.json) saved 18 calls and 6,684 vertices over 20 views. The fallback also saved 6,684 vertices. All 156 close frames, 66 depth checks, actor masks and shadow matched. |
| STUDIO-TURN | Navigation · QA | [North jamb measurements](../../game/verification/arda-worlds/postmark/glaze-return.json) explain both recoveries. The scripted crouch reached the corner 0.37 μm inside the expanded wall. A split turn cleared it by 5.99 mm. Both live bots cleared it by 23.98 mm without replanning. Keep production steering. |
| COIL-RETURN | Navigation · QA | [Four circuits](../../game/verification/arda-worlds/postmark/coil-return.json) cover 60 directed walks each, 13 doors, eight interiors, the raised deck, bypass and 51.28 m delivery route. Both bots finished 26 legs in total on their first plans. |
| BREAKWATER-PUMP | Environment art · Narrative | [Drawdown](../../game/verification/arda-worlds/drawdown/README.md) connects the stern wheel and gold stack to the roof gauge. Replaced detached grass with a stone coping and mooring line. [Transfer hose](../../game/verification/arda-worlds/drawdown/transfer-hose.json) and [Battery feed](../../game/verification/arda-worlds/drawdown/battery-feed.json) preserve the route and zoom at both widths. The identically named district stop stays independent. |
| COIL-COST | Rendering · QA | [Mail carriers and sorter](../../game/verification/arda-worlds/drawdown/coil-cost.json) save 2,304 submitted vertices and 18 calls with multi-draw, 1,728 vertices and 11 calls without. All 168 raw frames, 108 actor trials, depth and shadow checks match. |
| BREAKWATER-RETURN | Navigation · QA | [Four circuits](../../game/verification/arda-worlds/drawdown/breakwater-return.json) include 30 directed routes each, the 0.54 m landing, 0.8 m crossing, flat bypass, water boundary and both shed doors. All 42 bot legs used the first plan. [92,160 directional samples](../../game/verification/arda-worlds/drawdown/sight.json) preserve moving sight. |
| SWITCHYARD-TRAM | Environment art · Narrative | [Semaphore](../../game/verification/arda-worlds/semaphore/README.md) repeats the gold rail board on the stopped clock, adds the raised arm and an amber lock. [Taped lens](../../game/verification/arda-worlds/semaphore/taped-lens.json) and [Raised signal](../../game/verification/arda-worlds/semaphore/raised-signal.json) return at both widths. |
| BREAKWATER-COST | Rendering · QA | [Enclosed faces](../../game/verification/arda-worlds/semaphore/breakwater-cost.json) saved 5,400 vertices over 20 multi-draw views, 29,784 and six calls without multi-draw. All 168 raw frames, 108 actor trials, depth and shadow checks match. |
| SWITCHYARD-RETURN | Navigation · QA | [Native checks](../../game/verification/arda-worlds/semaphore/switchyard-return.json) retained both 20 cm offsets, 34 rail round trips per stance, all 128 contacts and 64/64 first entries. Four circuits include both directions of the 137.4 m route and two bots completed 26 legs on their first plans. |
| CINDER-BOOKMARK | Environment art · Narrative | [Bookmark](../../game/verification/arda-worlds/bookmark/README.md) adds a paved forecourt and a radio schedule on the field case. Count the four labelled books at [Empty shelf](../../game/verification/arda-worlds/bookmark/empty-shelf.json). Match the gold ribbon to the missing copy at [Patched window](../../game/verification/arda-worlds/bookmark/patched-window.json). |
| SWITCHYARD-COST | Rendering · QA | [Two hidden faces and reordered fittings](../../game/verification/arda-worlds/bookmark/switchyard-cost.json) saved 1,200 vertices and five ranges with multi-draw, 6,384 vertices without. All 168 raw views, 108 actor trials, depth and baked shadow matched. |
| CINDER-RETURN | Navigation · QA | [Both teams and stances](../../game/verification/arda-worlds/bookmark/cinder-return.json) passed 128 directed routes, 128 additional door round trips and 24 crossing trips. All 256 directed spawn comparisons remained protected. Both bots cleared 34 legs without replanning. |
| KESTREL-LAMP | Environment art · Narrative | [Rescue watch](../../game/verification/arda-worlds/lamplight/rescue-watch.json) and [Return flash](../../game/verification/arda-worlds/lamplight/return-flash.json) give both teams a view of the cabin lamp against the snow. Trace its three marks to the radio, powered case and paired machine counters. |
| CINDER-COST | Rendering · QA | [Trimmed the concealed tray and regrouped the paving and index](../../game/verification/arda-worlds/lamplight/cinder-cost.json). Across 20 matched views the savings were 2,706 vertices with multi-draw and 2,322 without. All 168 raw frames, 68 depth comparisons, 108 actor trials and the shadow matched. |
| KESTREL-RETURN | Navigation · QA | [Both teams and stances](../../game/verification/arda-worlds/lamplight/kestrel-return.json) cleared 128 directed routes, 32 crossing trips and 192 door returns. Bots reached 50 goals with one plan each. [All 128 opening races](../../game/verification/arda-worlds/lamplight/relay-races.json) kept the same contact ticks and entry order. |
| SPINDLE-SAILS | Environment art · Narrative | Follow the pair of cream triangles on [three stitched water sacks](../../game/verification/arda-worlds/selvedge/sail-patches.json) to the [suspended load](../../game/verification/arda-worlds/selvedge/crane-sling.json). The scanner shows the pair beside the hoist trace. The loading lanes preserve the timber crossing. |
| KESTREL-COST | Rendering · QA | [Shared ridge positions and enclosed runner faces](../../game/verification/arda-worlds/selvedge/kestrel-cost.json) reduced 624 positions to 162 and saved 420 submitted vertices on each path. All 168 raw frames, 68 depth comparisons, 108 actor trials and the baked shadow matched. |
| SPINDLE-RETURN | Navigation · QA | [Both teams and stances](../../game/verification/arda-worlds/selvedge/spindle-return.json) passed 136 routes, 40 crossing trips and 224 door returns. Bots completed 70 legs without replanning. [First entry](../../game/verification/arda-worlds/selvedge/relay-races.json) remained 64 per team. |
| PARALLAX-SWEEP | Environment art · Narrative | Match the radio needle to [Star dial](../../game/verification/arda-worlds/aperture/star-dial.json) and the gap on the survey lens. Follow [Mirror lane](../../game/verification/arda-worlds/aperture/mirror-lane.json) toward the dome. [Both exposures](../../game/verification/arda-worlds/aperture/plates.json) preserve the single moving star and restore the original plate at both zooms. |
| SPINDLE-COST | Rendering · QA | [Six enclosed gantry faces](../../game/verification/arda-worlds/aperture/spindle-cost.json) saved 1,776 submitted vertices with multi-draw and 1,200 without. All 168 raw frames, 68 depth images, 108 actor trials and the baked shadow matched. |
| PARALLAX-RETURN | Navigation · QA | [Both teams and stances](../../game/verification/arda-worlds/aperture/parallax-return.json) passed 48 directed routes, 24 crossing traversals and 128 returns from the dome doors and cabinet aisles. Bots completed 62 legs without replanning. [First entry](../../game/verification/arda-worlds/aperture/dispatch-races.json) stayed at 63 for cyan and 65 for amber. |
| KILN-SPLINT | Environment art · Narrative | [Two gold ties](../../game/verification/arda-worlds/foundry/index.html) connect the aid packs, fourth mould and trolley beneath the shift signal. Both detours passed touch and keyboard at 1× and 2×. |
| KILN-OPENINGS | Navigation · QA | [First cyan seat moved 2.25 m east](../../game/verification/arda-worlds/foundry/README.md). Both initial pairs cleared, all seven straight walking points remain, and all 82 bot legs used one plan. [Deck arrivals](../../game/verification/arda-worlds/foundry/canopy-races.json) went from 65–63 to 62–66. |
| PARALLAX-COST | Rendering · QA | [Shared brass endpoints](../../game/verification/arda-worlds/foundry/parallax-cost.json) and lane marker order remove 210 source positions and 768 multi-draw vertices across 20 views. Both plate exposures and the restored plate passed. |
| RAIN-TRAY | Environment art · Narrative | [The rainwater seal](../../game/verification/arda-worlds/rill/index.html) identifies the covered ninth tray. Both panels show eight surveyed beds and one amber gap. Hidden tray and Rain gauge passed touch and keyboard at both zooms. |
| RAIN-RETURN | Navigation · QA | [Both teams and stances](../../game/verification/arda-worlds/rill/rain-return.json) passed all 112 directed walks, 160 gate and doorway returns, 96 shelter returns and 78 bot legs. No changes in 92,160 directional samples. First deck entries stayed 64–64. |
| KILN-COST | Rendering · QA | [Two hidden brace caps](../../game/verification/arda-worlds/rill/kiln-cost.json) removed and the mould faces regrouped. Across 20 views this saved 1,956 multi-draw vertices and 36 fallback vertices. All three joints, both ties, 56 pictures, depths and actor masks matched. |
| CLOUDBELL-PRESSURE | Environment art · Narrative | [Twin gauges and Roof vent](../../game/verification/arda-worlds/vent/README.md) connect two pump checks to the red peaks above the gold limit and the growers’ roof stay. Both visits work with touch and keyboard. |
| CLOUDBELL-RETURN | Navigation · QA | [Both stances and both sides](../../game/verification/arda-worlds/vent/cloudbell-return.json) returned through the fern bend. The closest standing pass left 3 cm. All 82 bot legs used one plan each. [Long rooms](../../game/verification/arda-worlds/vent/glass-rooms.json) captured impacts beyond the short test window. The split stayed 63–65. |
| RAIN-COST | Rendering · QA | [The basin](../../game/verification/arda-worlds/vent/rain-cost.json) now shares positions and omits two enclosed faces. Both paths submitted 72 fewer vertices over 20 views. The image, depth, actor and shadow checks matched. |
| DYER-JUGS | Environment art · Narrative | [Hidden jars and Census lens](../../game/verification/arda-worlds/cistern/README.md) connect three painted seals with two machine returns and one amber outline. All nine diamonds remain intact on the street side. The new lens position supports a metre of travel. |
| DYER-RETURN | Navigation · QA | [Both stances and teams](../../game/verification/arda-worlds/cistern/dyer-return.json) passed 168 directed walks, 40 crossings and stair runs, 288 door returns, 96 shelter returns and 86 bot legs. All starts stayed screened. [The longer tests](../../game/verification/arda-worlds/cistern/dyer-rooms.json) confirmed hits in Classic and Gun Game. |
| CLOUDBELL-COST | Rendering · QA | [Eleven enclosed triangles](../../game/verification/arda-worlds/cistern/cloudbell-cost.json) removed from the stay and locking wheel saved 99 submitted vertices on each rendering path across 20 views. All depth, shadow, feature and actor comparisons matched. The narrowest standing pass still clears the bench by 3.03 cm. |
| SALT-REGISTER | Environment art · Narrative | [Paper drawer and Dish reader](../../game/verification/arda-worlds/ledger/README.md) show the same missing register as the charge bank. All 108 actor comparisons matched after splitting the display. Both visits return on desktop and touch. |
| SALT-RETURN | Navigation · QA | [Both teams and stances](../../game/verification/arda-worlds/ledger/salt-return.json) matched Cistern on 104 walks, 24 crossing routes, 160 door returns, 96 shelter returns and 98 bot legs. All starts remained screened. [All four rooms](../../game/verification/arda-worlds/ledger/salt-rooms.json) recorded bot hits. See SALT-BOT below. |
| DYER-COST | Rendering · QA | [Removing enclosed shelf and brace faces](../../game/verification/arda-worlds/ledger/dyer-cost.json) saved 432 submitted vertices on each path across 20 views. Three jugs reuse 22 pairs of trigonometric values. Photos, shadows, depth and silhouettes matched. |
| OPAL-SPAN | Environment art · Narrative | [The chart and the carriage](../../game/verification/arda-worlds/trestle/README.md) show the red footpath and the incorrect forecast. The wider position keeps the cable and five windows clear in both renderers and on the phone. All 108 silhouette comparisons match. |
| OPAL-RETURN | Navigation · QA | [Both teams and stances](../../game/verification/arda-worlds/trestle/opal-return.json) completed 112 routes, 24 ramp and bypass trips, 192 door and 96 shelter returns, 40 zone samples and 90 bot legs. The one open pair and original cabinet timings remain unchanged. |
| SALT-COST | Rendering · QA | [Regrouped fixtures and two hidden copper faces](../../game/verification/arda-worlds/trestle/salt-cost.json) saved 3,984 multi-draw vertices and 3,216 single-draw vertices across 20 views. The crouched silhouette retains 104 pixels. |
| SALT-BOT | Gameplay QA | [Ledger](../../game/verification/arda-worlds/trestle/salt-earlier.json) showed two short Classic rounds where the selected target was blocked on both action ticks. The same seat fired in [all four new rooms](../../game/verification/arda-worlds/trestle/salt-rooms.json). Keep the observer and record the round end separately from the sampling deadline. |
| TIDEGLASS-FLASKS | Environment art · Narrative | [Pump and gate](../../game/verification/arda-worlds/flask/README.md) show the same drop on three stationary flasks and one tethered float. The robot and leaf share a lock signal. The 4.55 m lens clears the flag. All 108 actor tests match after painting the original caps. |
| TIDEGLASS-RETURN | Navigation · QA | [Both teams and stances](../../game/verification/arda-worlds/flask/tideglass-return.json) passed 88 directed routes, 32 crossing and bypass trips, 96 door returns, 96 shelter returns, 96 camera sight checks and 82 bot legs. All starts stayed screened. [Second amber seat](../../game/verification/arda-worlds/flask/README.md#amber-seat) traces now include both Tideglass Works and Salt Archive. |
| OPAL-COST | Rendering · QA | [Spatial sorting along the arcade](../../game/verification/arda-worlds/flask/opal-cost.json) and changed fixture order saved 4,224 vertices with multi-draw and 1,920 with individual draws in 20 views. Every original polygon set, photo, depth, shadow and actor check matched. |
| REEDLINE-POWER | Environment art · Narrative | [Bed and glasshouses](../../game/verification/arda-worlds/reed/README.md) share one working amber signal. The cable ends sit above the hub to make the gap visible on a narrow screen. Both zoom levels passed on touch and keyboard. All 108 actor masks matched. |
| REEDLINE-RETURN | Navigation · QA | [Both teams and stances](../../game/verification/arda-worlds/reed/reedline-return.json) completed 168 directed walks, 288 door returns, 96 shelter returns and 106 bot legs. [Opening sightlines](../../game/verification/arda-worlds/reed/sight.json) matched in 92,160 samples. The [amber seat](../../game/verification/arda-worlds/reed/README.md#amber-seat) went one round without firing in each version. Its aim was off during the sampled action ticks with a target. |
| TIDEGLASS-COST | Rendering · QA | [Fixture order and spatial grouping](../../game/verification/arda-worlds/reed/tideglass-cost.json) saved 13,824 multi-draw and 27,456 single-draw vertices over 20 views. All 56 pairs and 24 additional staff views matched. |
| SAFFRON-HOIST | Environment art · Narrative | [Clinic and wheel](../../game/verification/arda-worlds/vane/README.md) share two ivory stripes on four fixtures. Nineteen scoops surround the empty top mount. Separate fittings restored all 143 and 226 standing player pixels and all 47 and 88 crouched pixels at the case. Both visits passed on touch and keyboard. |
| SAFFRON-RETURN | Navigation · QA | [The two teams](../../game/verification/arda-worlds/vane/saffron-return.json) completed 88 directed walks, 32 crossing trials, 128 doorway returns, 96 shelter returns and 82 bot legs. The winch keeps both previously exposed pairs screened. [All 128 races](../../game/verification/arda-worlds/vane/saffron-races.json) matched. |
| REEDLINE-COST | Rendering · QA | [Grouping the glasshouse and nursery fixtures](../../game/verification/arda-worlds/vane/reedline-cost.json) saved 13,056 multi-draw and 33,792 single-draw vertices. No sampled pose increased. All 56 photos, 168 raw frames and 216 actor masks matched. |
| ROSEVAULT-SIGNAL | Environment art · Narrative | [The sender and the sorter](../../game/verification/arda-worlds/chime/index.html) share four o’clock tokens. The splice, missing pulse and platform relay passed 168 feature tests. The two visits bring the total to 46 across all 24 worlds. |
| ROSEVAULT-RETURN | Navigation · QA | [The station circuit](../../game/verification/arda-worlds/chime/rosevault-return.json) passed 192 walks, 40 crossing trials, 416 door returns, 96 shelter returns and 106 bot legs. Both teams won 64 of 128 races. [Canvas](../../game/verification/arda-worlds/chime/raster.json) preserved all 266 paired colour and depth buffers while reducing work on turns. |
| SAFFRON-COST | Rendering · QA | [Wheel and water ordering](../../game/verification/arda-worlds/chime/saffron-cost.json) saved 7,488 multi-draw vertices and 16 ranges across 20 views. Single draws saved 16,704 vertices and eight calls. All 19 scoops and all four partial player silhouettes matched. |
| COALCLAY-EDGE | Environment art · Narrative | [Drying yard](../../game/verification/arda-worlds/frost/index.html) shows eight repaired pots, two empty pads and a continuous snow rail. The [west](../../game/verification/arda-worlds/frost/webgl-west-2.jpg) and [north](../../game/verification/arda-worlds/frost/webgl-north-2.jpg) turns now show the shelf and switched feeder beyond the playable square. The new detour is the 47th across 24 maps. |
| COALCLAY-RETURN | Navigation · QA | [All 16 starts](../../game/verification/arda-worlds/frost/coalclay-return.json) passed in both stances with 224 door returns and 60 bot legs. The former camera stopped 0.552 m short. The new one returns within 2 mm. [128 races](../../game/verification/arda-worlds/frost/coalclay-races.json) retained 49 cyan wins, 78 amber wins and one tie. |
| ROSEVAULT-COST | Rendering · QA | [Separating the dial rims](../../game/verification/arda-worlds/frost/rosevault-cost.json) saved 18,048 vertices and ten ranges on multi-draw across 20 views. Single draws saved 26,880 vertices and four calls. All 244 polygons, 56 picture pairs, 168 raw frames, 68 depth comparisons and 216 actor masks matched. |
| COALCLAY-OPENINGS | Gameplay QA | [Seat-by-seat results](../../game/verification/arda-worlds/frost/README.md#first-arrival-by-seat) reproduce all 128 arrivals. Amber travels a median 3.063 m less. Cyan 3 still arrives 138 ticks ahead of cyan 1 despite taking a longer route. |
| FERRY-LOCK | Environment art · Narrative | [Hand release](../../game/verification/arda-worlds/thaw/webgl-release-2.jpg) links the two shutters to the nursery’s [empty clips](../../game/verification/arda-worlds/thaw/webgl-clips-2.jpg). The angled view keeps both funnel caps clear of the phone button. |
| FERRY-RETURN | Navigation · QA | [Four native returns](../../game/verification/arda-worlds/thaw/rime-return.json) passed with zero wall contact. Both old routes, [72 actor masks](../../game/verification/arda-worlds/thaw/rime.json), the ferry and 76 bot legs passed. [All 48 optional stops](../../game/verification/arda-worlds/thaw/README.md) passed on both layouts. |
| COALCLAY-COST | Rendering · QA | [Street grouping](../../game/verification/arda-worlds/thaw/coalclay-cost.json) saved 11,238 multi-draw vertices and 28 ranges across 20 views. All 3,720 polygons, 168 raw frames and three edge depth counts matched. [Decoded timings](../../game/verification/arda-worlds/thaw/coalclay-repeat.json) varied. |
| COALCLAY-TURNS | Gameplay QA | [32 replays](../../game/verification/arda-worlds/thaw/coalclay-turns.json) matched the two arrival marks. No stopped steps or wall contacts. Cyan 3 took 138 fewer ticks than cyan 1 despite travelling 1.059 m farther to A. |
| SWITCHYARD-SIGHT | Gameplay QA | The [previous four open pairs](../../game/verification/arda-worlds/rail/earlier-sight.json) have [zero initial pulse contact](../../game/verification/arda-worlds/rail/switchyard-sight.json). All [96 actor views](../../game/verification/arda-worlds/rail/boarding.json) are screened. |
| SWITCHYARD-SHELTER | Environment art · Level design | [Two window shields](../../game/verification/arda-worlds/rail/index.html) and mirrored boarding marks preserve both 20 cm rail corrections. [68 rail returns](../../game/verification/arda-worlds/rail/switchyard-return.json), 72 unchanged-seat first contacts and 64/64 deck entries passed. The move changed 50 other first-contact timings. |
| COALCLAY-BENDS | Navigation · QA | [Each marked trip](../../game/verification/arda-worlds/rail/coalclay-turns.json) planned once. Cyan 1 crossed cells 5493, 5366 and 5382, turning twice. Two slow ticks followed the second full-forward request. All 32 arrivals matched Thaw. |
| FERRY-COST | Rendering · QA | [32,760 ordering trials](../../game/verification/arda-worlds/rail/ferry-cost.json) yielded no reduction. The isolated regrouping matched the published 1.5 ms median and 2.5 ms p95 with multi-draw. Keep the published controls and both close views. |
| COIL-STREET | Gameplay QA | [Both directions and four stance pairs](../../game/verification/arda-worlds/parcel/starts.json) show zero visible masks on the two formerly open lines. The courier has a clear first second in both mark assignments. [Four contacts moved earlier](../../game/verification/arda-worlds/parcel/coil-timing.json) and twelve later. The deck split stays 64/64. |
| COIL-SHELTER | Environment art · Level design | [A winged seal](../../game/verification/arda-worlds/parcel/index.html) links the sheltered start to a return slot. The reverse shows the torn stub inside a machine reader. [All 240 directed walks](../../game/verification/arda-worlds/parcel/coil-return.json) match Rail, including the 51.277 m delivery. |
| SWITCHYARD-TIMING | Navigation · QA | [Six pairs in both assignments](../../game/verification/arda-worlds/parcel/switchyard-timing.json) account for twelve earlier contacts. All 48 branches reached shelter. None of the twelve separate seat-matched duels produced shots in the first six seconds. |
| SWITCHYARD-COST | Technical art | [Reordered tools and clipped plates](../../game/verification/arda-worlds/parcel/switchyard-cost.json) save 768 submitted vertices with multi-draw and 5,184 without it across 20 views. The 168 feature frames and 96 boarding masks matched. A second fallback timing test matched Rail. |
| BREAKWATER-LINE | Gameplay QA | [All 24 directed lead masks](../../game/verification/arda-worlds/dock/starts.json) are hidden. [The standing leads](../../game/verification/arda-worlds/dock/dock-timing.json) first meet at tick 101 on both marks. Deck control stays 63/63 with two ties. Three other first meetings moved earlier by at most two ticks. |
| BREAKWATER-SHELTER | Environment art · Level design | [The water coupling](../../game/verification/arda-worlds/dock/index.html) links a cloth repair to a powered cell. Both ends of the extra centre plate hide the player behind the solid. The [120 directed walks](../../game/verification/arda-worlds/dock/breakwater-return.json) match Parcel, including both directions of the 16 m centre lane. [The net locker](../../game/verification/arda-worlds/dock/dock-edges.json) stops eight pulses across a new partial silhouette. |
| COIL-EDGES | Gameplay QA | [Seat 3 on each side](../../game/verification/arda-worlds/dock/coil-edges.json) showed 40 and 31 standing pixels across three tiers. The crew cover intercepted all eight reciprocal shots without damage. |
| COIL-COST | Rendering | Removing [four faces enclosed by the foot and lid](../../game/verification/arda-worlds/dock/coil-cost.json) saved 1,560 submitted vertices on each path. All 336 frames and 180 actor trials matched. The timing repeat showed slightly higher p95. |
| RESONANCE-LINE | Gameplay QA | [All 24 lead views](../../game/verification/arda-worlds/tuner/starts.json) are screened. Moving cyan 1 alone preserved 32 arrival ticks and 63/65 deck control. Two contacts with amber 5 moved one tick earlier. |
| RESONANCE-SHELTER | Environment art · Level design | The [two spools and automatic clamp](../../game/verification/arda-worlds/tuner/index.html) show the same splice. All 72 body masks match and the [return walks](../../game/verification/arda-worlds/tuner/resonance-return.json) remain passable. |
| DOCK-ROOMS | Gameplay QA | In [12 matched pairs](../../game/verification/arda-worlds/tuner/dock-hosts.json), cyan 2 always dealt the first bot hit. The victim and timing varied with host side. Seven impact totals rose and five fell. |
| DOCK-COST | Technical art | [Remove 47 enclosed housing faces](../../game/verification/arda-worlds/tuner/dock-cost.json). All 112 photo pairs, depth and shadow match. The 20 fixed views use 3,810 fewer vertices with multi-draw and 4,770 fewer without it. |
| OPAL-LINE | Gameplay QA | [No hits in 512 shots](../../game/verification/arda-worlds/winch/winch-edges.json), 24 hidden lead masks, 1,344 fixed mask matches and 64/64 deck control. Only amber crouching increased lead visibility from 76 to 101 ticks in six seconds. |
| OPAL-SHELTER | Environment art · Level design | [The striped cradle](../../game/verification/arda-worlds/winch/index.html) links the station chart to the stranded car. Both gate times, 16 cabinet legs, 32 seat returns, 108 depth masks and earlier chart cues pass. |
| TUNER-ROOMS | Gameplay QA | In [12 matched comparisons](../../game/verification/arda-worlds/winch/tuner-hosts.json), three bot hit totals rose, eight held and one fell. In the six Tuner rooms hosted on amber, cyan 1 hit the stationary host first. |
| TUNER-COST | Technical art | [Group shore fixtures before the boat](../../game/verification/arda-worlds/winch/tuner-cost.json) to recover 2,112 submitted vertices and five ranges across 20 views. Both paths match the old photos, depth and shadow. |
| RIME-CANAL | Environment art · Gameplay QA | [The pontoon](../../game/verification/arda-worlds/boom/index.html) hides all 1,536 opening views. [512 shots](../../game/verification/arda-worlds/boom/boom-edges.json) caused zero hits. [All 864 clear moving views](../../game/verification/arda-worlds/boom/moving.json) match the two-seat trial. |
| RIME-BANKS | Level design · Gameplay QA | [Cyan 7 and amber 5](../../game/verification/arda-worlds/boom/boom-timing.json) split first entries 64–64 across the teams. Preserve the two starts and [the original returns](../../game/verification/arda-worlds/boom/rime-return.json). Track cyan 7’s retreat separately. |
| WINCH-ROOMS | Gameplay QA | [18 matched comparisons](../../game/verification/arda-worlds/boom/winch-hosts.json) covered both hosts and an additional crouching amber host. The six standing cyan runs kept their first bot impact times. On both marks the moving standing cyan first saw crouching amber at tick 152. |
| WINCH-COST | Technical art | [Group scanner and optics](../../game/verification/arda-worlds/boom/winch-cost.json) to save eight ranges and 5,376 submitted vertices across 20 views. Depth, actor masks, shadows and both sets of survey photos agree. |
| PARALLAX-RECEIVER | Environment art | [A copper bypass and three live contacts](../../game/verification/arda-worlds/baffle/index.html) sit inside the old receiver. The original lens view and both ends of the new cap passed [60 photo pairs and 204 feature views](../../game/verification/arda-worlds/baffle/baffle.json). |
| PARALLAX-SIGHT | Gameplay QA · Level design | [512 shots missed](../../game/verification/arda-worlds/baffle/edges.json). At both resolutions the casing matches [solid cover with and without antialiasing](../../game/verification/arda-worlds/baffle/receiver-diagnostic.json). All 35 dome rays and the 63–65 deck split hold. [Kestrel offset shots](../../game/verification/arda-worlds/baffle/kestrel.json) confirmed a separate opening issue. |
| BOOM-RETREAT | Gameplay QA | [Wounded cyan 7](../../game/verification/arda-worlds/baffle/retreat.json) selected cover after 63 ticks, stayed mobile after impact and held cover on one mark. [24 matched room pairs](../../game/verification/arda-worlds/baffle/boom-rooms.json) separate normal and assigned starts. |
| BOOM-COST | Technical art | [Remove only three enclosed faces](../../game/verification/arda-worlds/baffle/boom-cost.json). Both paths save 288 submitted vertices across 20 views. 112 pairs, shadows, depth, 1,536 opening views and 864 moving views match. |
| KESTREL-LINE | Gameplay QA | [Full-room damage](../../game/verification/arda-worlds/windbreak/damage.json) drops from 768 to 168 of 55,808 samples. The lead test falls from 12 to zero. No new victims or damaging samples. The [opening masks](../../game/verification/arda-worlds/windbreak/edges.json) retain one visible pair. |
| KESTREL-COVER | Level design · Environment art | [Two hoist plates and one reader](../../game/verification/arda-worlds/windbreak/index.html) keep 192 returns, 50 bot turns and all 128 arrival times. [17 isolated trials](../../game/verification/arda-worlds/windbreak/placements.json) on Baffle changed the paths. |
| BAFFLE-ROOMS | Gameplay QA | [Matched room schedules](../../game/verification/arda-worlds/windbreak/baffle-rooms.json) produced identical sampled movement and events for either host. Different clocks produced different counts within each build. |
| BAFFLE-COST | Technical art | [Omit the enclosed underside](../../game/verification/arda-worlds/windbreak/baffle-cost.json) for 228 fewer submitted vertices and one fewer range across 20 views. Both receiver faces and the original crop still pass. |
| SAFFRON-CENTRE | Gameplay QA | [Three models in occupied rooms](../../game/verification/arda-worlds/telltale/damage.json) reproduce 16 damaging focal shots before the change and zero afterward. All 26,112 uniform-roster shots check the actual victim. |
| SAFFRON-SHELTER | Level design · Environment art | The [tide gauge](../../game/verification/arda-worlds/telltale/index.html) screens both directions. All 128 arrivals, 128 door returns, 96 shelter checks and the two scenic controls passed. [One bot leg](../../game/verification/arda-worlds/telltale/saffron-return.json) on each team is quicker. |
| SWITCHYARD-EDGE | Gameplay QA | [Sixteen directions](../../game/verification/arda-worlds/telltale/switchyard.json) are vulnerable at an offset. In the denser test, both sides’ seats 4 and 5 can hit across a corner with 1 cm of offset. All 34 rail round trips passed. |
| KESTREL-COST | Technical art | [Three buried rail feet](../../game/verification/arda-worlds/telltale/windbreak-cost.json) save 576 submitted vertices across 20 views on each path. Raw frames, shadows, detail and actor masks match. |
| TELLTALE-PATH | Bot navigation | [Both teams reach the western pans](../../game/verification/arda-worlds/telltale/path.json) via the existing footbridge. Both plans remain legal on both meshes. The new plan reaches the same goal 152 ticks sooner. |
| SWITCHYARD-CORNER | Gameplay QA | [143,008 native shots per build](../../game/verification/arda-worlds/lockplate/damage.json) include both complete model rosters and all nine corner pairings. Mixed corner hits fell from 7,776 to 1,872 with no new victim. |
| SWITCHYARD-RAIL | Level design · Environment art | [The switch and reader](../../game/verification/arda-worlds/lockplate/index.html) keep all 32 tracks, 68 rail returns, both bot circuits and the 64/64 split. [Both workshop shields](../../game/verification/arda-worlds/lockplate/shields.json) still pass. |
| SWITCHYARD-INTERCEPT | Gameplay QA | [The fuse post](../../game/verification/arda-worlds/lockplate/combined.json) removes the 24 cyan 1 interceptions and direct grazes from amber 6. Only that pair meets three ticks later on each mark. |
| TELLTALE-COST | Technical art | [Two hidden faces](../../game/verification/arda-worlds/lockplate/telltale-cost.json) saved 108 vertices across 20 views with and without multi-draw. The 72 paired photos, both scales and the four gauge views match. |
| ROSEVAULT-WITNESS | Gameplay QA | [All three models](../../game/verification/arda-worlds/lockplate/rosevault.json) reproduce the eight centre interceptions on amber 3. Removing that seat stops the damage. The [24-map survey](../../game/verification/arda-worlds/lockplate/survey.json) now counts actual recipients. |
| ROSEVAULT-INTERCEPT | Gameplay QA | [Native recipient tests](../../game/verification/arda-worlds/conductor/damage.json) cover 32,976 shots and separate standing, crouched, absent and moved bystanders. The eight centre interceptions remain open. [Mixed models](../../game/verification/arda-worlds/conductor/mixed-recipients.json) distinguish visible and invisible victims. |
| ROSEVAULT-WEST | Level design · Environment art | The [station punch and gate](../../game/verification/arda-worlds/conductor/index.html) removed all 228 west-approach hits. The clockmaker, residential route, pottery lane, both ramps, 416 door returns and 106 patrol goals passed. Seven patrol times changed. |
| SWITCHYARD-YAW | Gameplay QA | [Measured shots at actual yaw](../../game/verification/arda-worlds/conductor/switchyard.json) confirm the outer grazes in both builds. The two directions remain hidden at both image sizes. |
| LOCKPLATE-COST | Technical art | [Three enclosed undersides](../../game/verification/arda-worlds/conductor/lockplate-cost.json) saved 4,542 vertices and two ranges across 20 poses with multi-draw and 5,886 vertices in individual draws. Side and lid edits failed the pixel comparison and were discarded. |

## Bellcrank · west siding

[Comparison and photographs](../../game/verification/arda-worlds/bellcrank/README.md) against Conductor on 19 December.

| Ticket | Owner | Result |
|---|---|---|
| SWITCHYARD-OUTER | Level design · Gameplay QA | West complete. The crew’s manual crank and unplugged machine receiver close A4↔C4. Each direction fell from 144 hits in 252 mixed-model trials to zero. The east side remains open. |
| SWITCHYARD-TURN | Bot navigation | [32 tracks, 68 rail returns, four walks, 26 bot turns and 128 encounters](../../game/verification/arda-worlds/bellcrank/placement.json) preserved. The original short return delayed both bots by 122 ticks. |
| CONDUCTOR-COST | Technical art | Removed seven enclosed faces from the station cabinet. [Both paths](../../game/verification/arda-worlds/bellcrank/conductor-cost.json) submitted 1,056 fewer vertices in 20 views. No changes in the extra end views, depth or shadow controls. |
| GLAZE-RECIPIENT | Gameplay QA | [Twelve hidden interceptions](../../game/verification/arda-worlds/bellcrank/glaze.json) between cyan five and amber six. The other eight have a visible recipient. |
| ROSEVAULT-CORRIDOR | Gameplay QA | [Removing cyan one](../../game/verification/arda-worlds/bellcrank/rosevault.json) reveals amber three to cyan five. The shot still hits amber three. Keep testing the corridor. |

## Shuttle · Paper Hall

[Before and after](../../game/verification/arda-worlds/shuttle/README.md) against Bellcrank, 19 December.

| Ticket | Owner | Result |
|---|---|---|
| GLAZE-SHELTER | Level design · Gameplay QA | The [striped upright](../../game/verification/arda-worlds/shuttle/webgl-upright-1.jpg) stopped all 20 interceptions in the 8,704-shot set. In the tighter [occupied-room sweep](../../game/verification/arda-worlds/shuttle/damage.json) all three focal directions also passed with the intervening player removed. |
| GLAZE-ROUTES | Navigation | [32 deck approaches](../../game/verification/arda-worlds/shuttle/placement.json), four player trips, two 18-leg patrols and the studio door traces held. The full-depth version touched a returning player. |
| GLAZE-FACES | Environment art | [A folded courier](../../game/verification/arda-worlds/shuttle/webgl-courier-1.jpg) and a [reject scanner](../../game/verification/arda-worlds/shuttle/webgl-sorter-1.jpg) distinguish the two approaches. The leaf and bird checks exclude the stems and white studs. |
| BELLCRANK-COST | Technical art | [Eight trials](../../game/verification/arda-worlds/shuttle/bellcrank-cost.json) left the shipped mesh in place. Removing the underside exposed narrow lips. Preserving both lips in the alternative added vertices. |

## Slipcase · Seed vault

[Before and after](../../game/verification/arda-worlds/slipcase/README.md) against Shuttle, 19 December.

| Ticket | Owner | Result |
|---|---|---|
| GLAZE-WEST | Level design · Gameplay QA | [Three returns](../../game/verification/arda-worlds/slipcase/placement.json) closed all four remaining directions. [129,056 shots](../../game/verification/arda-worlds/slipcase/west.json) tested both stances, model pairs and isolated players. No damage remained. |
| GLAZE-VAULT | Environment art | A [sealed drawer](../../game/verification/arda-worlds/slipcase/webgl-vault-2.jpg) faces the growers. A [red inventory reader](../../game/verification/arda-worlds/slipcase/webgl-reader-2.jpg) monitors the other side. [Feature masks](../../game/verification/arda-worlds/slipcase/slipcase.json) check both faces, both kiln edges and the gate from both approaches. |
| SHUTTLE-COST | Technical art | [Kept the post caps](../../game/verification/arda-worlds/slipcase/shuttle-cost.json). All 18 internal faces were already removed. Dropping either exterior cap changed both renderers. |
| BREAKWATER-EDGES | Gameplay QA | [Eight shots](../../game/verification/arda-worlds/slipcase/breakwater.json) still reached the intended victim in two-player trials. The proposed dimensions cleared those hits with both bot circuits intact. |

## Fenders · Breakwater

[Before and after](../../game/verification/arda-worlds/fenders/README.md) against Slipcase, 19 December.

| Ticket | Owner | Result |
|---|---|---|
| BREAKWATER-CAPS | Level design · Gameplay QA | [Two guards](../../game/verification/arda-worlds/fenders/fenders.json) removed all eight previously hidden hits in the coarse survey. [The 109-angle replay](../../game/verification/arda-worlds/fenders/damage.json) also closed C1→A5. No transfers or route changes. |
| BREAKWATER-ART | Environment art | Added the [tide chart](../../game/verification/arda-worlds/fenders/webgl-cutter-2.jpg) and [locker camera](../../game/verification/arda-worlds/fenders/webgl-lens-2.jpg). Both teams can identify the fittings at both zooms. |
| SLIPCASE-COST | Technical art | [Kept the existing gate](../../game/verification/arda-worlds/fenders/slipcase-cost.json). Removing the inset sides changed close views. The barcode bars each contributed visible pixels. |
| SWITCHYARD-EAST | Navigation | [Extending both ends of the east panel](../../game/verification/arda-worlds/fenders/east.json) removed 88 of 143,008 sampled shots with all 32 tracks and 68 rail returns intact. A two-piece trial closed the opening but shortened both patrols. Switchyard remains unchanged. |

## Waybill · Rosevault

[Station album and test results](../../game/verification/arda-worlds/waybill/README.md) against Fenders, 19 December.

| Ticket | Owner | Result |
|---|---|---|
| ROSEVAULT-CENTRE | Level design · Gameplay QA | [Split the intercepts by recipient](../../game/verification/arda-worlds/waybill/summary.json). The 23 mm board binding closes eight +54 mm shots. At exact centre C5 sees a teammate and still damages A3. C1 also damages A3. Remains open. |
| ROSEVAULT-GATE | Level design | Added a [35 mm gate binding](../../game/verification/arda-worlds/waybill/gate-trial.json) to close all 56 C8 to A3 angles that survived the first pass. Kept all 32 deck tracks and both house entrances. |
| ROSEVAULT-LUGGAGE | Environment art | [The porters’ ridge stamp](../../game/verification/arda-worlds/waybill/webgl-porter-2.jpg) faces away from the [scanner](../../game/verification/arda-worlds/waybill/webgl-reader-2.jpg). Both bindings have paired amber bars. |
| BREAKWATER-PHONE | Gameplay QA | The [5 mm and 20 mm trials](../../game/verification/arda-worlds/waybill/breakwater.json) hid surviving recipients. A 35 mm return left four phone cases. No change shipped there. |
| FENDERS-COST | Technical art | [Retained the backing](../../game/verification/arda-worlds/waybill/fenders-cost.json). Looking lengthwise through the upright exposed removed faces on both renderers. |

## Dripline · Rain Gardens

[Before and after](../../game/verification/arda-worlds/dripline/README.md) against Waybill, 19 December.

| Ticket | Owner | Result |
|---|---|---|
| GARDENS-RECEIVER | Gameplay QA · Level design | [C4 aiming at A6 no longer hits A3](../../game/verification/arda-worlds/dripline/damage.json). The south extension stops the same angles in a duel and after removing only A3. Four walkthroughs, 32 door returns and 78 bot legs passed. |
| GARDENS-IRRIGATION | Environment art | Added the [handwheel and copper tap](../../game/verification/arda-worlds/dripline/webgl-pipe-1.jpg) and the [eight live outlets](../../game/verification/arda-worlds/dripline/webgl-panel-2.jpg) to opposite faces. Verified both renderers at three detail settings and two zooms. |
| WAYBILL-COST | Technical art | [Retained the station bindings](../../game/verification/arda-worlds/dripline/waybill-cost.json). Removing the roof and sill ends changed 46 shallow views. The base trial changed seven. All 81 orderings tied. |
| BREAKWATER-RETURN | Environment art · Gameplay QA | [A painted 35 mm trial](../../game/verification/arda-worlds/dripline/breakwater.json) matched the solid reference. Sixteen closed cases formerly showed one phone pixel. Four C4 phone cases remain. The trial stays outside this release. |

## Newsprint · Ink Junction

[View the two faces of the street press](../../game/verification/arda-worlds/newsprint/index.html) and [compare the placements](../../game/verification/arda-worlds/newsprint/placement.json).

| Ticket | Owner | Result |
|---|---|---|
| INK-SIGHT | Level design · Gameplay QA | The striped reader closes A6 to C6 with no recipient changes elsewhere. Both 55-leg patrols and four visitor circuits match. The 56 mm cabinet extension delayed the return and stayed out. |
| INK-PRESS | Environment art · QA | Three hand-set letters and two columns face the delivery entrance. A lens with two clamps and a seven-bar code faces the arcade. [Both renderers](../../game/verification/arda-worlds/newsprint/newsprint.json) show the marks at both zooms and three tiers. |
| DRIPLINE-COST | Technical art | [Keep the backing and trim](../../game/verification/arda-worlds/newsprint/dripline-cost.json). Removing the backing changed rear depth. Regrouping intact parts increased submitted vertices in the 15-bot replay. |

## Selvage · Dyer’s Cut

[Compare the cloth and the terrace](../../game/verification/arda-worlds/selvage/index.html) or [inspect the shooting controls](../../game/verification/arda-worlds/selvage/README.md).

| Ticket | Owner | Result |
|---|---|---|
| DYE-SIGHT | Level design · Gameplay QA | All three terrace surfaces block shots below the masonry. The four visitor circuits and both 43-leg patrols matched. The 109-angle test removed 300 hidden hits from each uniform roster. All 712 remaining recipients were visible at both widths. |
| DYE-WEAVE | Environment art | The Heron seal repeats across the street tapestry and the three jar marks. The landing counts two working contacts and one broken line. Both renderers show the pattern and the two live rings. |
| INK-CANVAS | Rendering | [Phase measurements](../../game/verification/arda-worlds/selvage/ink-cost.json) attribute 381.7 ms of one 425.1 ms QA frame to pixel readback. Direct numeric writes reduced median first draw in the cold test. The original readback spike did not recur in the controlled sample. |
| NEWSPRINT-COST | Technical art | Shared corner positions reduce the delivery reader from 232 authored vertices to 60. All 116 submitted triangles and their materials match. |

## Counterfoil · Salt Archive

[Compare the cabinet, folded slip and machine reader](../../game/verification/arda-worlds/counterfoil/index.html). [Results and limits](../../game/verification/arda-worlds/counterfoil/README.md).

| Ticket | Owner | Result |
|---|---|---|
| SALT-SIGHT | Level design · Gameplay QA | Two east extensions close C8 to A8, C5 to A8 and the reverse A8 to C8 shot. Both patrols and all 32 deck tracks match. Each long tour adds up to 169 ticks. |
| SALT-SEAL | Environment art | A clerk leaves a sealed duplicate. On the reverse, the reader rejects the third punch. Both end bindings align with solid cover. |
| DRIPLINE-DIAL | Camera QA | A wider inspection footing keeps the wheel, taps and all 13 marks in view at both zooms. The old standing view remains as a control. Public routes keep their camera positions. |

## Errata · Cinder Library

[Inspect the shelves and the two faces of the index](../../game/verification/arda-worlds/errata/index.html). [Results and remaining cases](../../game/verification/arda-worlds/errata/README.md).

| Ticket | Owner | Result |
|---|---|---|
| CINDER-SIGHT | Level design · Gameplay QA | Two south guards close all 30 hidden hits in the 17-heading test and 180 damaging angles in the dense test. All 380 surviving masks match on both widths and all tiers. The phone exception remains below. |
| CINDER-MOTH | Environment art | A folded paper moth, linen ties, wax seals and an optical reader trace the missing fifth book. The four earlier book spines and machine entries are readable from both sides. |
| BREAKWATER-RETURN | Level design · Gameplay QA | [Rejected the seated fin](../../game/verification/arda-worlds/errata/breakwater.json). Seven A2 to C4 shots become invisible at 360 px. Both teams stop 0.66 m short on the loft approach. Production retains its old cover. |
| SALT-RECORD | QA | Completed the [Counterfoil index](../../game/verification/arda-worlds/counterfoil/summary.json) with the earlier geometry trial and the rejected 81 mm artwork evidence. |

## Dewpoint · Reedline Conservatory

[Compare the two faces of the nursery screen and the gallery corner](../../game/verification/arda-worlds/dewpoint/index.html) or [read the results](../../game/verification/arda-worlds/dewpoint/README.md).

| Ticket | Owner | Result |
|---|---|---|
| REEDLINE-SIGHT | Level design · Gameplay QA | Closed the C4 and A8 angle in both directions and the A7 to C6 angle. No redirected hits. Kept the narrow freight pocket, 32 deck approaches and both 53-leg patrols. |
| REEDLINE-DEW | Environment art | A sunrise and a paper-cut lily connect the gallery to the drop painted on the crew’s shutter. The machine has four working cells and a fault at the fifth. Both renderers passed 96 paired views. |
| CINDER-PHONE study | Rendering | [Tested the lost target](../../game/verification/arda-worlds/dewpoint/cinder-phone.json) with extra samples on a scratch renderer. Keep the player renderer unchanged while assessing legibility and cost. |

## Brinefall · Saffron Tideworks

[Compare the two faces of the locker](../../game/verification/arda-worlds/brinefall/index.html) or [read the release tests](../../game/verification/arda-worlds/brinefall/README.md).

| Ticket | Owner | Result |
|---|---|---|
| SAFFRON-LOCKER | Level design · Gameplay QA | Rejected the 240 mm trial after six crouched targets disappeared at 360 px. The final 265 mm collector blocks all 44 hidden A4 to C3 shots while preserving those six targets. Both patrols, 32 deck tracks and the close passage still work. |
| SAFFRON-SAIL | Environment art | Three rescue lights face the clinic approach. The scanning panel shows two contacts and a missing reading. Tested both faces and the glass collector with WebGL and Canvas at both zooms. |
| REEDLINE-CONTACT | Combat design | [Replayed both turns](../../game/verification/arda-worlds/brinefall/reedline-contact.json). The old 20-tick contact needed a deliberate camera turn. Keep the connected drain. The 63 mm control recovered only two ticks, still outside the steering views. |

## Winder · Coil Market

| Ticket | Owner and review | Outcome |
|---|---|---|
| COIL-LOCKERS | Level design · CTO | The [44 mm guard](../../game/verification/arda-worlds/winder/placement.json) protects crouching C2 from twelve unseen shots per model. The [close approach](../../game/verification/arda-worlds/winder/close.json) preserves the west grid crossing and all tested reversals. A8 geometry remains open after [33 rejected placements](../../game/verification/arda-worlds/winder/pilot.json). |
| COIL-PRINT | Environment art · Gameplay QA | The [paper crane](../../game/verification/arda-worlds/winder/index.html) and automatic sorter share the return locker. All 56 paired equipment frames reproduced. The old door, scanner, slip and seals remain readable. |
| COIL-REPLAY | Gameplay QA · CTO | [All 724 retained Wayfinder targets](../../game/verification/arda-worlds/winder/edge-index.json) kept identical pixel masks at both sizes and three detail tiers. [Two patrols and four circuits](../../game/verification/arda-worlds/winder/coil-return.json) include the yard returns. All 3,456 paired races kept their outcomes. CO accepted this local release and queued small-screen work. |

## Loomlight · Small screens

Rendering and Gameplay QA checked SAFFRON-PHONE and CINDER-PHONE on the [sealed build](../../game/verification/arda-worlds/loomlight/README.md). Small-screen smoothing is optional in Settings. The [24 views](../../game/verification/arda-worlds/loomlight/index.html) compare Winder with the option enabled. In the separate [1,821-hit survey](../../game/verification/arda-worlds/loomlight/saffron-survey.json) ten targets gained pixels. No previously visible target disappeared completely, although total opacity fell in 856 samples. The 286 archived walks matched through 196,788 frames. All 3,456 race comparisons matched. Settings, bot rooms and both tour widths passed. Actual handset testing remains open.

## Carbonleaf · Ink Junction

Rendering and Gameplay QA closed INK-SCREEN on the [25-angle check](../../game/verification/arda-worlds/carbonleaf/ink-sightlines.json). The first square trial recovered all ten crouched angles from Loomlight but lost index 95. The final 828 × 408 render at 360 × 204 retains that witness and the extra index 104. The [press album](../../game/verification/arda-worlds/carbonleaf/index.html) shows the route the printers hide and the part seized by the scanner. Keep the reader, original cover and portrait exception. The browser can measure a colour difference of one part in 255 even when a player cannot recognize the target. Handset recognition and cost remain open.

## Pinwheel · Coil Market

Level design and Rendering traced the 33 COIL-C8 duel obstructions to the rear locker. A1 alone hid the other 23. The [folded corner](../../game/verification/arda-worlds/pinwheel/locker-fit.json) stops +350 mm shots from A8 and A1 against crouched C8 in both shooter stances. The [new circuit](../../game/verification/arda-worlds/pinwheel/index.html) follows a courier’s letter around four faces of that locker. Both directions preserve the player’s saved crossing. The shallow envelope retains the [two grazing views](../../game/verification/arda-worlds/pinwheel/coil-index.json) lost in the first trial. The two other circuits, defaults for sound and the 24 crossing routes passed regression checks.

## Keel · Breakwater

Level design and Rendering moved the pilots’ tug and the paper decoy to opposite ends of the loft so the life ring locker leaves the full image visible. The [four-stop tour](../../game/verification/arda-worlds/keel/index.html) visits the tern and the patrol eye beside the pressure gauge. Gameplay QA checked both approaches and both camera heights. BREAKWATER-LOFT kept the original cover. The [rear fin](../../game/verification/arda-worlds/keel/fin-trials.json) changed two approaches and five Amber patrol legs. All seven [grazing views](../../game/verification/arda-worlds/keel/quay-pixels.json) survived with the original geometry.

COIL-REMAINDER reached the [limit of the current lip](../../game/verification/arda-worlds/keel/coil-trials.json). Extending it within the safe walking envelope gained no protection. Reaching the next crouched heading changed four approaches. The [31 locker and 23 teammate cases](../../game/verification/arda-worlds/pinwheel/remaining.json) remain open.

## Switchback · Cerulean Lift

LIFT-STAIRS is complete. Art and Level design added [two market pictures and a marked stair route](../../game/verification/arda-worlds/switchback/index.html). The circuit includes the actual brake, the stair foot and a view back from the 3.6 m square. Gameplay QA retained the three open lanes and the [upper lamp bypass](../../game/verification/arda-worlds/switchback/stairs.json). Both teams’ 50-leg circuits, both patrols, all 12 paired rooms and the [nearby visibility cases](../../game/verification/arda-worlds/switchback/cerulean-sight.json) matched the previous build. The checks used desktop Chrome and emulated touch.

## Indigo · Dyer’s Cut

DYERS-JARS is complete. [Follow the nine diamonds](../../game/verification/arda-worlds/indigo/index.html) from the street to the cloth hiding the third seal. The circuit continues to the wash line, terrace and tank gauge. The [two-sided art checks](../../game/verification/arda-worlds/indigo/indigo.json) count the woven marks, jar seals and reader contacts. Both teams retained all door returns, both bot patrols and the existing alley cover. The [opening tests](../../game/verification/arda-worlds/indigo/damage.json) still contain the same 1,424 damaging samples. Preserve the previous approaches if revisiting those angles. Device coverage includes desktop Chrome and emulated touch.

## Snowline · Frostwheel

FROSTWHEEL-PRESS is complete. The gold wheel disappears when the player turns toward the market. [Three crosses, two enamel signs and ten marked steps](../../game/verification/arda-worlds/snowline/index.html) guide the player to the jammed press. [Twenty-four continuous walks](../../game/verification/arda-worlds/snowline/trail.json) retained the street, both sides of the market and workshop and all three lanes up the first flight. Both teams’ circuits, the two patrols and the [12 paired rooms](../../game/verification/arda-worlds/snowline/frostwheel-bot-rooms.json) matched Indigo. Cover and movement stayed unchanged. Device checks used desktop Chrome and emulated touch.

## Backbeat · Resonance

RESONANCE-FIFTH is complete. The [six optional stops](../../game/verification/arda-worlds/backbeat/index.html) lead from the field radio to the trawler. Follow the copper cord under the clamp to learn how the musicians get the fifth beat past the four lights. [Both cabinet faces](../../game/verification/arda-worlds/backbeat/cabinets.json) keep the five tubes and wheelhouse marks legible. The 128 opening contact times and both teams’ routes match Snowline. The [stationary sweep](../../game/verification/arda-worlds/backbeat/resonance-opening-damage.json) retains the same 1,068 hits across four directions. Device checks used desktop Chrome and emulated touch.

## Seedling · Glaze Circuit

GLAZE-SEED is complete. [Six stops](../../game/verification/arda-worlds/seedling/index.html) take the player from the sorting arm to the rack. The blue diamond and forked crack identify the same bowl on both sides of the kilns. Both teams [walked the route](../../game/verification/arda-worlds/seedling/glaze-return.json) standing and crouched in both directions. The existing studio corner retry is unchanged. [All 4,032 target comparisons](../../game/verification/arda-worlds/seedling/glaze-sight.json) match Backbeat. All 167,424 sampled shots from occupied starts missed in both builds. The [desktop tests](../../game/verification/arda-worlds/seedling/README.md) include emulated touch. A physical device remains untested.

## Catkin · Rime Ferry

RIME-NURSERY is complete. In the [album](../../game/verification/arda-worlds/catkin/index.html) follow the one and two marks from the trays to the brass lever and the empty frames. Tall foliage hid players at the rack, so the final seals sit on wood. [All 3,648 target comparisons](../../game/verification/arda-worlds/catkin/rime-sight.json) matched Seedling. [The two teams](../../game/verification/arda-worlds/catkin/rime-return.json) kept their routes, [all 128 contact times](../../game/verification/arda-worlds/catkin/timing.json) matched and the original pontoon still screens the receiver at deck centre. See [checks and limits](../../game/verification/arda-worlds/catkin/README.md).

## Sightglass · Coil Market

COIL-CORNER isolated [31 locker cases and 23 teammate cases](../../game/verification/arda-worlds/sightglass/README.md). The [brass key and scanner](../../game/verification/arda-worlds/sightglass/index.html) identify opposite ends of the locker. The west rail trial hid four faint pixels at +410 mm. The shallower rail [restores them](../../game/verification/arda-worlds/sightglass/coil-three-way.json). All 54 occupied shots can still damage C8. Removing lettering did not recover a single hidden duel. Preserve the foot until a change passes both collision and visibility checks.

## Bobbin · Rosevault

ROSEVAULT-CENTRE reproduced all eight hits. [Remove one player at a time](../../game/verification/arda-worlds/bobbin/centre.html) to see where C1 hides A3. The [measured clearances](../../game/verification/arda-worlds/bobbin/after-grounded-shielding.json) leave no space for another grounded screen. Keep both existing bindings. The [departure board](../../game/verification/arda-worlds/bobbin/index.html) shows the porters’ recording and the sorter’s erased fourth pulse. [All 32 approaches and both patrols](../../game/verification/arda-worlds/bobbin/README.md) stayed intact. Recheck the moving view in ROSEVAULT-STEP.

## Turnback · Switchyard

SWITCHYARD-EAST closed the 360 mm line in both directions between the two fifth seats. The [reader](../../game/verification/arda-worlds/turnback/index.html) extends 5 cm past each end of the gantry. The [two-piece trial](../../game/verification/arda-worlds/turnback/switchyard-alternatives.json) changed both tenth legs to 467 ticks. The shipped plate retains [both 494-tick legs, both seventh seats and every return](../../game/verification/arda-worlds/turnback/switchyard-native.json). The wider shots remain open under SWITCHYARD-VISIBILITY.

## Sidelight · Rosevault

ROSEVAULT-STEP measured A3 as C1 stepped left and right. [Compare body masks and natural colour](../../game/verification/arda-worlds/sidelight/step.html) with the actual player who took the hit. Every moving sample hit A3. The client poses use a regular stream of 20 snapshots per second. Timing on a poor connection remains unmeasured. The [ticket and gate](../../game/verification/arda-worlds/sidelight/index.html) link the porters’ ridge stamp to the erased fourth pulse. Both bindings and all station walks remain intact.

## Flagman · Switchyard

[Follow the crew pennant](../../game/verification/arda-worlds/flagman/index.html) from the manual switch to the scanner. The optional four stops start at the tram interlock and reverse with the crossing. Both approaches passed keyboard, touch emulation, magnification, postcards and return checks. No collider or audio setting changed.

SWITCHYARD-VISIBILITY measured [both shooters](../../game/verification/arda-worlds/flagman/step.html) over 16 ticks. All 576 paired measurements and 4,424 shots agreed. Amber sees Cyan immediately. In the reverse direction the 378 and 432 mm hits precede sustained colour by 2–3 ticks. The 360 mm shot closes at spawn and on return, then opens on the first eastward tick. The 32 tracks, 68 rail returns, four reverse walks and both 494-tick patrol legs matched. [Checks and remaining limits](../../game/verification/arda-worlds/flagman/README.md).

## Lastpost · Rosevault

Follow [the last letter](../../game/verification/arda-worlds/lastpost/index.html) from the twin peaks on the points levers to the same seal at Platform 02. On the other face the sorter locks the handles and reads the letter. Both existing station walks, all eight camera stops, the clock, the gate and the fitted west edges remain in place.

ROSEVAULT-DELAY compared a two-tick delay and one missing C1 update with the ideal client. [All 1,488 paired samples](../../game/verification/arda-worlds/lastpost/step.html) agreed across releases. The longest sustained delay was two ticks when standing C5 watched C1 move right. The first glimpse varied by five ticks when C5 crouched and C1 moved right. A3 received all 248 occupied centre shots. Keep the damage and movement rules. [Scope and checks](../../game/verification/arda-worlds/lastpost/README.md).

## Foldline · Coil Market

[Follow the kite](../../game/verification/arda-worlds/foldline/index.html) from six locker doors to a hand-pulled ribbon and a clamped letter. The four additional camera stops sit between Pinwheel and Wing scan. The opposite approach visits the same places in reverse order. Both directions retain the earlier crane and pinwheel stops.

COIL-FOOT compared [31 moving angles and the +410 mm control](../../game/verification/arda-worlds/foldline/step.html). All 10,572 native commands and 4,672 paired render observations matched. C8 appeared at least briefly on every westward path, and on none of the 31 eastern paths by tick 15. The additional two eastern +432 mm checks stayed dark to x = 3.9 m. The [solid profile](../../game/verification/arda-worlds/foldline/README.md) blocked the same pixels in both builds. Keep the shell, foot and narrow edge guards. A full cuboid obscures legitimate views at the recessed edge.

## Twinfare · Switchyard

[One ticket for two](../../game/verification/arda-worlds/twinfare/index.html) adds a conductor’s punch and an automated fare reader to the west benches. Both walks retain the east flag, switches, interlock and saved camera. The crew kept the two passengers together. The reader separates their fares.

SWITCHYARD-FLICKER passed on both 360 × 204 settings. The [standing comparison](../../game/verification/arda-worlds/twinfare/step.html) shows the original +432 mm flash and the sealed joint. Removing just the joining strip reproduced every one of the 1,152 earlier samples. In the shipped scene, only the 16 small-screen samples at ±432 mm on tick zero changed. The reverse view still shows the opponent. The earlier 360 mm control, both patrols, 32 deck tracks and 68 rail returns match. The [clock check](../../game/verification/arda-worlds/twinfare/switchyard-clock.json) explains the correction to the native fixture. COIL-EDGE is next because its one-frame glimpse can be checked with the same camera and edge tests.

## Hemside · Coil Market

[The shelter and scanner](../../game/verification/arda-worlds/hemside/index.html) show why the umbrella makers kept mail under the red canopy. The reader holds the letter and stores one gold fold in a separate drawer. Both low views sit between Pinwheel and Kite doors in the original circuit. Both directions return to the same view and zoom.

COIL-EDGE compared [46 ticks at the return locker](../../game/verification/arda-worlds/hemside/step.html). At +380 mm on the small display, tick 14 has four faint pixels with smoothing enabled and none with it disabled. The independent solid shapes and denser grids place this glimpse at the recessed edge. Both small views hold colour from tick 16 through 39. The shot reaches the middle locker at tick 36. Keep the original foot, straps, guard and sampling. [All 10,554 distinct native cases](../../game/verification/arda-worlds/hemside/after-comparison.json) retained recipients and damage.

ROSEVAULT-SNAPSHOT is next. Use the distinction between first colour and sustained colour to check how a delayed room update affects a second moving player.

## Postbell · Rosevault

Completed ROSEVAULT-SNAPSHOT. At [Left luggage](../../game/verification/arda-worlds/postbell/index.html) trace the porters’ copper wire to their radio. On the return, the machine has seized the bell and severed the lead. The walk still reaches Platform 02 in one step. All eight stops, the two board bindings, the west cover checks and both patrols passed.

[Two movers](../../game/verification/arda-worlds/postbell/step.html) shows the difference between disturbing a single teammate and a complete room update. A whole update arriving two display ticks late shifted Cyan 3 by up to 20 cm. Dropping it shifted Cyan 3 by up to 30 cm. Both shifts lasted five ticks. The timings for Amber 3 matched the corresponding single-player controls. The first hit still predates visible colour. [Results and limits](../../game/verification/arda-worlds/postbell/README.md).

## Signalcord · Switchyard

Completed SWITCHYARD-FIRST-HIT. Compare the two loops above the [family ticket](../../game/verification/arda-worlds/signalcord/index.html) with the severed cord on the machine’s side. All seven tour stops work in both directions. Both team patrols and all 68 rail returns matched.

[The first shot](../../game/verification/arda-worlds/signalcord/step.html) isolates the guard, the 450 mm horizontal hit radius and the visible character. All 64 wider test lines reached the disk outside the equipped model’s triangles. The 360 mm control remains blocked at spawn. No dimensions, damage rules or smoothing defaults changed. [Full results](../../game/verification/arda-worlds/signalcord/README.md).

The [24-map opening comparison](../../game/verification/arda-worlds/signalcord/first-arrivals.json) counts repeated sectors once. Coalclay’s median time to the deck was 13.442 s for Cyan and 12.742 s for Amber. With Cyan on mark A, Amber reached it first in 44 of 64 races. With Cyan on mark B, Amber reached it first in 34. Start there and account for the difference before inferring a balance problem.

## Kilnthread · Coalclay

COALCLAY-ARRIVALS completed. [Paired views](../../game/verification/arda-worlds/kilnthread/index.html) follow a copper repair from the evacuation van to the machine reel. The [native runs](../../game/verification/arda-worlds/kilnthread/README.md) reproduce the 49 Cyan, 78 Amber and one tied entry split. In the middle pair per team, the 1.000 s approach gap falls to 0.700 s on arrival. Each walk used one plan without a wall stop. All 16 starts, workshop routes and patrols stayed intact. A [moving comparison](../../game/verification/arda-worlds/kilnthread/contrast.json) isolates two single-pixel changes in smoothed desktop views. Physical phone testing remains open.

## Eastwind · Coalclay

COALCLAY-EAST-RAMP completed by Navigation, Environment and QA. [Every start](../../game/verification/arda-worlds/eastwind/step.html) can use the east ramp and return. The automatic entry is cheaper on 25 walks and tied on seven. The test planner found five earlier deck entries through the east, four earlier arrivals at the mark and zero wall contacts. Retain the current planner. The [new tile and severed feed](../../game/verification/arda-worlds/eastwind/index.html) leave the [2,484 moving and fixed comparisons](../../game/verification/arda-worlds/eastwind/eastwind-motion.json) unchanged. Phone sizes were emulated.

## Flaskline · Tideglass Works

TIDEGLASS-ARRIVALS completed by Navigation, Environment and QA. The [crew sling and seized tag](../../game/verification/arda-worlds/flaskline/index.html) link four existing views. [All 32 walks](../../game/verification/arda-worlds/flaskline/step.html) use the north ramp. Slowing near successive waypoints accounts for 1.496 s of the 1.625 s median gap. The centred line opens on tick 14. Insetting the rope restored the 137 affected pump views. All 5,712 final comparisons retain the player outline. Twelve have a contrast difference below 0.92%. Phone checks used desktop emulation.

## Lampline · Kestrel Cableway

KESTREL-FIRST-SIGHT completed by Navigation, Environment and QA. [The rescue signal](../../game/verification/arda-worlds/lampline/index.html) links the hand lamp, radio, powered case and survey lens. The [interactive replay](../../game/verification/arda-worlds/lampline/step.html) follows 32 approaches and both views of Cyan 7 and Amber 6. The centred cameras see body colour from ticks 3 and 0, respectively. The server line opens at tick 7. All 5,244 paired observations preserve player outlines. Four have small contrast changes. [Door and patrol checks](../../game/verification/arda-worlds/lampline/kestrel-return.json) and both team starts passed. Mobile layouts ran in desktop emulation.

## Broadsheet · Ink Junction

INK-FIRST-SIGHT completed by Environment, Navigation and QA. [Follow the split quill](../../game/verification/arda-worlds/broadsheet/index.html) from the hand press and wall sheets to the AI receiver and the clock house. The album now compares the first clear line for every starting pair on all 24 maps. [Replay the gallery corner](../../game/verification/arda-worlds/broadsheet/step.html#sight) to see why the first shot lands on tick 2 while both centred views show part of the opponent from spawn. The two releases match on all 17,468 route samples and 488 shot outcomes. All 6,792 player silhouettes match. One smooth-phone view gains one coloured body pixel. The [report](../../game/verification/arda-worlds/broadsheet/README.md) covers timing, contact with the receiver, four return circuits and two patrols. Small screens were emulated.

## Fourfold · Rosevault

ROSEVAULT-FIRST-SIGHT completed by Environment, Navigation and QA. At [Station clock](../../game/verification/arda-worlds/fourfold/index.html), follow the four-petal key to the radio relay and the sorter. The [interactive room comparison](../../game/verification/arda-worlds/fourfold/step.html#sight) follows both Cyan 1 and Cyan 5 against Amber 7. Both duels open on tick 1. In occupied rooms each forward shot reaches Amber 3 on ticks 0–20, then Amber 7. All 1,952 accepted commands agree between releases. The [strict centre condition](../../game/verification/arda-worlds/fourfold/damage.json) remains open on 456 existing hits. The west approach has zero hits. No new damage or transfers appeared. The [report](../../game/verification/arda-worlds/fourfold/README.md) includes the station routes and mobile emulation limits.

OPAL-FIRST-SIGHT completed by Environment, Navigation and QA. [The van, survey panels and scanner](../../game/verification/arda-worlds/splice/index.html) contrast the inspectors’ footpath with the machine’s projected rail. [Replay both edges](../../game/verification/arda-worlds/splice/step.html#sight) at ticks 3–4 and 45–46. All 31,640 movement positions, 3,904 shots, 32 seat and stance returns, two 45-leg patrols and the 64–64 split match Fourfold. [Camera checks](../../game/verification/arda-worlds/splice/splice-sight.json) preserve all outlines. Seven smoothed equipment views lose one or two contrast pixels. A real handset is still outstanding.

SALT-FIRST-SIGHT completed by Environment, Navigation and QA. [Register walk](../../game/verification/arda-worlds/watermark/README.md) links the paper copy to Core Gallery. The five checkpoint starts passed 1,800 heading checks. Keyboard and touch both resume and restart. [Replay the interception](../../game/verification/arda-worlds/watermark/step.html#sight) at tick 11. Cyan 4 screens Amber 2 from Cyan 7 and intercepts the return shot. All 16,181 positions, 7,808 shots, both 49-leg patrols and 12,042 paired silhouettes match Splice. Physical handset testing remains open.

## Watchglass · Breakwater

BREAKWATER-FIRST-SIGHT completed by Environment, Navigation and QA. PM 06 tracks the [five connected views](../../game/verification/arda-worlds/watchglass/index.html) and the [keyboard and touch checks](../../game/verification/arda-worlds/watchglass/story/sand.json) cover the first and last returns. The pilot crew use sandglasses to time the pump. An AI pickup drains the falling sand into the battery bank. The new final close-up shows the tank on narrow screens. Quay walk retains all three stops. [All 32 approaches](../../game/verification/arda-worlds/watchglass/comparison.json) and both 21-leg patrols match Watermark. The deck results remain 63 wins each and two ties. [First second](../../game/verification/arda-worlds/watchglass/step.html#sight) compares both opening pairs and both marks. [Performance and remaining limits](../../game/verification/arda-worlds/watchglass/README.md).

## Quill · Dyer’s Cut

DYER-FIRST-SIGHT completed by Environment, Navigation and QA. PM 06 tracks the [seven camera comparisons](../../game/verification/arda-worlds/quill/index.html). [PM 10’s acceptance checks](../../game/verification/arda-worlds/quill/story/quill.json) exercise both answers, a retry, review, comparison, camera return and zoom on keyboard and touch. Find the forgery links the carved feather to the AI’s copy. The separate four-stop Dyers’ walk and the [Breakwater story](../../game/verification/arda-worlds/quill/breakwater/sand.json) remain playable. [Native replay](../../game/verification/arda-worlds/quill/comparison.json) matched all 28,402 positions, 32 door returns and two 43-leg patrols. Seat 6 clears the screen at tick 11. Swapping marks moves seat 5’s first hit from tick 23 to tick 47. The [replay](../../game/verification/arda-worlds/quill/step.html#sight) separates visible colour, clearance and actual hits. See [performance and limits](../../game/verification/arda-worlds/quill/README.md).

## Downbeat · Resonance

RESONANCE-FIRST-SIGHT completed by Environment, Navigation and QA. PM 06 can compare [five cameras at two zooms](../../game/verification/arda-worlds/downbeat/index.html). PM 10 can replay [every retry, review, solution and camera return](../../game/verification/arda-worlds/downbeat/story/downbeat.json). Beat the loop turns the field radio’s five pins into a silent call. Four machine teeth leave the last socket empty. Keep the rehearsal walk independent.

[First second](../../game/verification/arda-worlds/downbeat/step.html) shows C6 and C2 clearing the same screen against A1 on ticks 13 and 14. All 7,808 focused shots per release produced the same recipients. All 15,594 positions and both 11-leg patrols matched. All 1,140 occupied damaging samples showed their recipients. Fifteen smoothed samples varied by one or two natural-colour pixels with no change in first visibility. [Costs and scope](../../game/verification/arda-worlds/downbeat/README.md).

## Goldleaf · Glaze Circuit

GLAZE-FIRST-SIGHT completed by Environment, Navigation and QA. PM 06 can compare [the inlays and the kiln stamp](../../game/verification/arda-worlds/goldleaf/index.html). PM 10 has [both collection orders](../../game/verification/arda-worlds/goldleaf/story/goldleaf.json), the repair, planting, comparison, restart and independent camera return. The four-stop Kiln walk remains separate. [32 approaches](../../game/verification/arda-worlds/goldleaf/comparison.json) and both 18-leg patrols matched across releases.

[Replay](../../game/verification/arda-worlds/goldleaf/step.html#sight) shows an existing edge case. For ten ticks C1’s shot toward A6 hits A2. A2 has no visible pixels at tick 29. Exact box substitutions preserve this result. The next map should track both the target and the recipient. [Seven-map visibility audit](../../game/verification/arda-worlds/goldleaf/README.md#recipient-visibility-across-maps) excludes trials with missing seats.

## Handline · Cerulean Lift

LIFT-FIRST-SIGHT completed by Environment, Navigation and QA. Follow the sling from [Aid chest](../../game/verification/arda-worlds/handline/index.html) to Clinic pulleys, by way of the brake or straight up the stairs. [Both delivery paths](../../game/verification/arda-worlds/handline/story/handline.json) support lowering the parcel, handing it over and returning to the original camera. All five stories and 20 walks passed. Both sides kept their [32 approaches and 63/65 split](../../game/verification/arda-worlds/handline/comparison.json). Both 13-leg patrols and all seven rooms remain reachable.

The [one-tick openings](../../game/verification/arda-worlds/handline/step.html#sight) occur at 27 and 28 for C8 against A3 and A6 respectively. Parked A3 takes four shots aimed at A6. From the other side A3 hides C8 for ticks 36–39. All 11,178 comparisons matched. At Breakwater, the [eight-map audit](../../game/verification/arda-worlds/handline/visibility.html) flags 96 of 260 sampled hits per display. [Team circuits](../../game/verification/arda-worlds/handline/breakwater-return.json) and [eight shelter walks](../../game/verification/arda-worlds/handline/breakwater-sight.json) passed on this build. Inspect the cabinet and the teammate separately next.

## Sounding · Breakwater

BREAKWATER-INTERCEPT completed by Gameplay QA and Rendering. The [cabinet comparison](../../game/verification/arda-worlds/sounding/step.html) separates the C1 disk at tick 5 from the reverse teammate obstruction. C1 takes a shot aimed at C2 while a direct shot at C1 hits the cabinet. At ticks 30–32 the results reverse. Of 96 selected hidden hits per display, two involve the cabinet and 94 involve teammate overlap. The same 7,930 accepted native shots, four circuits and two patrols matched across both releases. The original combat and camera rules remain. Physical handset checks are pending.

Environment and Explore added a [pennant puzzle](../../game/verification/arda-worlds/sounding/index.html) to the first and last timer stops. Both entrances, two retries, raising and lowering the flag, saved zoom and [camera returns](../../game/verification/arda-worlds/sounding/story/sounding.json) passed on keyboard and touch emulation. Existing story paths and all 20 walks passed. The next map uses the largest first-arrival gap as a reason to inspect the routes before placing details.

## Rekindle · Coalclay

**COALCLAY-KILNS complete.** [Light a kiln](../../game/verification/arda-worlds/rekindle/index.html#burn) follows the hoopoe’s stitches from the jar to the drying rack and the stolen power. The visitor can retry either wrong choice, light the feather kiln, inspect the three doors together and close the vents. The [cold and hot views](../../game/verification/arda-worlds/rekindle/fire/fire.json) cover WebGL and Canvas at two zoom levels. An auxiliary Canvas shot loses one thin shaft at 1×. All three remain legible at the regular kiln stop.

[Both ramps](../../game/verification/arda-worlds/rekindle/step.html) now show first sight from both players’ cameras for selected examples. The same 128 starts yielded 49 Cyan wins, 78 Amber wins and one tie using the automatic route. All 512 pairings matched the previous build. The live planner still chooses west. [Checks](../../game/verification/arda-worlds/rekindle/README.md) cover 32 approaches, 12 turns, four rooms, both patrols, 92,160 sightlines, 11,928 actor mask pairs and all 24 maps. The 20 walks and five earlier story maps still work.

## Ferryman · Tideglass Works

**TIDEGLASS-FLASKS complete.** Environment added the three drops and severed lead. [Send water](../../game/verification/arda-worlds/ferryman/index.html) follows the sling to the pointer and offers a choice of tow line and gate. Two carriers move to the far bank in Explore. Both retries, rewind, reduced motion, manual zoom and return passed with keyboard and emulated touch. The Gauge walk and six earlier story maps still work.

Navigation matched 27,054 positions and [128 outcomes](../../game/verification/arda-worlds/ferryman/ramps.html#53) with both 41-leg patrols intact. QA compared [8,112 observations](../../game/verification/arda-worlds/ferryman/motion/ferryman-sight.json), 92,160 sightlines, four live rooms and both approaches on each of the 24 maps. The [hand-off](../../game/verification/arda-worlds/ferryman/README.md) includes the four wheel frames, launch controls and timings.

## Highbeam · Kestrel Cableway

**KESTREL-RESCUE complete.** Environment put two peaks and a star on the crew’s radio, rescue case and car. The sensor shows three equal cyan beats. [Signal car](../../game/verification/arda-worlds/highbeam/index.html#transmit) lets the visitor answer the passenger with any three short or long notes. QA tested all eight replies with keyboard and emulated touch, both sides of the car, reduced motion, retry, manual zoom, return and the separate Carrier walk.

Navigation retained [18,472 positions and 128 races](../../game/verification/arda-worlds/highbeam/comparison.json), four live rooms, both 25-leg patrols and 92,160 sightlines. [C4/A5](../../game/verification/arda-worlds/highbeam/ramps.html#45) and [C2/A3](../../game/verification/arda-worlds/highbeam/ramps.html#23) still exchange the lead when their targets swap. [6,708 comparisons](../../game/verification/arda-worlds/highbeam/motion/highbeam-sight.json) preserved every actor mask. [Tests and limits](../../game/verification/arda-worlds/highbeam/README.md).

### PARALLAX-SIGNAL · Sunletter

Delivered the [hill crew’s letter](../../game/verification/arda-worlds/sunletter/index.html#transmit) from Listening dish through Mirror lane and Mirror crates to Blind interval and the Star dial. The centre mirror carries the wax seal. All twelve positions, blocked sends, the receipt, reduced motion and return passed on keyboard and touch emulation. The photographic plates remain a separate visit.

[21,687 positions](../../game/verification/arda-worlds/sunletter/comparison.json) and [17,340 visibility samples](../../game/verification/arda-worlds/sunletter/motion/sunletter-sight.json) retain the earlier movement and body coverage. [C7 to B against A4 to A](../../game/verification/arda-worlds/sunletter/ramps.html#74) preserved ticks 125, 594 and 663. Four rooms, both patrols and all 24 map regressions passed. [Tests and limits](../../game/verification/arda-worlds/sunletter/README.md).

### SWITCHYARD-TRAM · Bellcord

The [last tram](../../game/verification/arda-worlds/bellcord/index.html#transmit) now has a torn ticket, a bell cord with a brass ring and a visible reply on the raised arm. Both route choices, one to three pulls, retries, replay, reduced motion and camera return passed on keyboard and emulated touch. Explore alone controls the signal.

[17,671 positions](../../game/verification/arda-worlds/bellcord/comparison.json), 68 rail returns, two 13-leg bot patrols, four rooms and [22,032 visibility checks](../../game/verification/arda-worlds/bellcord/motion/bellcord-sight.json) preserved movement and body coverage. [C7/A2](../../game/verification/arda-worlds/bellcord/ramps.html#72) kept the early sight window from 121 to 173 on one assignment and first contact at 514 on the other. QA now checks the existing east reader with the Turnback dimensions. [Tests and limits](../../game/verification/arda-worlds/bellcord/README.md).

### RIME-TRAYS · Seedwake

[Rime Ferry](../../game/verification/arda-worlds/seedwake/index.html#transmit) now carries sunflower and spruce trays. In Explore, follow the call to the hand release, load both frames with the bow crane and return three green lights. Keyboard and emulated touch covered both orders, mismatched and occupied frames, unload, replay, reduced motion and camera return.

[12,526 positions](../../game/verification/arda-worlds/seedwake/comparison.json), two 38-leg patrols, four live rooms and [23,904 visibility comparisons](../../game/verification/arda-worlds/seedwake/motion/seedwake-sight.json) kept the original movement and player outlines. The [canal experiment](../../game/verification/arda-worlds/seedwake/ramps.html#channel) found that using surface height for sight would expose 110 starting lines. The diagnostic stays outside the game. [Checks and limits](../../game/verification/arda-worlds/seedwake/README.md).

### RIME-CHANNEL · Icewire

[Both banks and both south corners](../../game/verification/arda-worlds/icewire/index.html) carry padlocks, a red seam and paired gold bands. The 60 paired photographs cover two renderers, both assignments and the held runner. [The first clear shot](../../game/verification/arda-worlds/icewire/index.html#sight) remains at 321 when moving and 322 when Cyan holds.

The first version changed the ground material and lifted boots at the approach. A separate decorative mesh fixed those readings. The last trim removed a partial edge overlap at tick 320. All [23,904 body masks and 3,248 floor samples](../../game/verification/arda-worlds/icewire/motion/icewire-sight.json) match Seedwake. [Four rooms](../../game/verification/arda-worlds/icewire/rime-rooms.json) covered 12 active bots. [Release checks and limits](../../game/verification/arda-worlds/icewire/README.md).

### KILN-ARCADE · Slipmark

The night shift uses [three painted tiles](../../game/verification/arda-worlds/slipmark/index.html) to get a clinic splint past the AI. Enter **Pass the splint** in Explore. Retry any gate, follow the trolley or go back to the shift signal. The other eleven interactive maps, twenty walks and saved sound choices still work.

[Both directions](../../game/verification/arda-worlds/slipmark/comparison.json) retain the one-tick shot at 172 and all 13 late lines. [Moving actors](../../game/verification/arda-worlds/slipmark/motion/slipmark-sight.json) keep their silhouettes in 22,416 comparisons. [Four rooms](../../game/verification/arda-worlds/slipmark/kiln-rooms.json) covered all twelve bots. See the [results and limits](../../game/verification/arda-worlds/slipmark/README.md) before interpreting browser timings.

### INK-CORNER · Register

The printers hide a warning on the sunbird sheet. [Approach the cabinet](../../game/verification/arda-worlds/register/index.html) from either side, find the mark and count the arrows at the latch. The separate decorative mesh keeps the original screen, doors, book walk and detours. All thirteen interactive maps share the existing Explore controls.

The [corner measurements](../../game/verification/arda-worlds/register/comparison.json) retain both assignments and all ten late lines. A thinner end plate restored the last visible pixel at tick 504. [Motion checks](../../game/verification/arda-worlds/register/motion/register-sight.json) cover 20,088 comparisons. [Four rooms](../../game/verification/arda-worlds/register/ink-rooms.json) exercised all twelve bots. [Review and limits](../../game/verification/arda-worlds/register/README.md).

### SAFFRON-LOCKER · Tideprint

[Free the case](../../game/verification/arda-worlds/tideprint/index.html#story) follows the medics’ stripes from the drip trap to the AI conveyor. Two recovery paths return players to the clue. The story uses the existing wheel, missing vane and latch. Narrow screens keep both choices in reach. The crew and machine routes still work separately.

[Both teams](../../game/verification/arda-worlds/tideprint/comparison.json) retain every opening, including the shot at tick 164 between two obstacles. [Four local rooms](../../game/verification/arda-worlds/tideprint/saffron-rooms.json) exercised all twelve bots. The [photo viewer](../../game/verification/arda-worlds/tideprint/index.html) covers both approaches and all 24 maps. [Verification and limits](../../game/verification/arda-worlds/tideprint/README.md).

### REEDLINE-GALLERY · Wildleaf

[Save a bloom](../../game/verification/arda-worlds/wildleaf/index.html#story) follows the spots on the moth and a pollen trail across the herbarium. The two false leads take players to the broken power line and the reed cuttings. A wider gap between layers keeps the downpipe paint legible across the garden. The desktop picture now fits below long toolbar labels. Switching the woven strip preserves the gallery and nursery screen in both positions.

The [native replay](../../game/verification/arda-worlds/wildleaf/comparison.json) retains all 128 first openings. [Both players](../../game/verification/arda-worlds/wildleaf/index.html#sight) can still see across the pipe at 156–159, then past the herbarium at 500. Cyan 7 and Amber 6 retain a single tick at 348. [Playtest](../../game/verification/arda-worlds/wildleaf/reedline-rooms.json) · [Checks and limits](../../game/verification/arda-worlds/wildleaf/README.md).

### CINDER-FIFTH · Vellum

[Find book five](../../game/verification/arda-worlds/vellum/index.html#story) follows the binders’ key from the barricade to the open book. The four-stop Key walk runs from the empty slot past the moth and diamond to the reading hall. The final mosaic stops short of both index lanes after the wider version clipped boot pixels.

The [two cameras](../../game/verification/arda-worlds/vellum/index.html#sight) show C6/A8 opening at ticks 202 and 281 on opposite assignments. All 95 split assignments, four one-tick first openings and [return routes](../../game/verification/arda-worlds/vellum/after-cinder-returns.json) survive. See [verification and limits](../../game/verification/arda-worlds/vellum/README.md).

### SALT-FOLD · Brinefold

[Find the well](../../game/verification/arda-worlds/brinefold/index.html#story) follows the folded survey from the dish through the dark drawer to the rust seam on the middle core. Keep the red binding recesses and the stamps below the steel ribs. Moving the printing back onto the outer plane can change the visible outline at the corners.

[Compare the two cameras](../../game/verification/arda-worlds/brinefold/index.html#sight) with C5/A3 at ticks 235–236, 263–264, 375–376 and in reverse at 412–413, 517–518 and 554–555. Swap to C5/A2 and hold the earlier arrival. Reopening moves from tick 268 to 314. [Verification and limits](../../game/verification/arda-worlds/brinefold/README.md) include the five Register stops.

### OPAL-DETOUR · Waypost

[Find the kite](../../game/verification/arda-worlds/waypost/index.html#story) follows a red kite from the inspectors’ route diagram to a two-punch ticket. The AI missed the break in the rail. Match the ticket to the hall post and take the footpath under the span to the stranded car. Try all three wrong choices and walk the four stops of Detour walk. [Compare both camera directions](../../game/verification/arda-worlds/waypost/index.html#sight) at 104–106, 111–113, 42–44 and 388–390 on both assignments. [Evidence and limits](../../game/verification/arda-worlds/waypost/README.md) include the southern post correction.

### RAIN-NINTH · Dewmark

[Find tray nine](../../game/verification/arda-worlds/dewmark/index.html#story) follows a hummingbird from the AI lens to the growers’ three-stroke seal and a bed of pink flowers. Repeat the three wrong choices and walk the four saved Seed stops. [Compare the two sightlines](../../game/verification/arda-worlds/dewmark/index.html#sight) at post 17 with C8/A7 at 424–428, 442–467 and 562, then swap marks at 270. Check the one-tick gaps at 214 and 490. The [review](../../game/verification/arda-worlds/dewmark/README.md) covers foot contact on the five stones and two existing narrow-screen limits.

### CLOUDBELL-PRESSURE · Petal

[Free the vent](../../game/verification/arda-worlds/petal/index.html#story) links the AI seal check to the pressure gauges. Two red peaks cross the gold limit. Follow the handprint to the wheel with three spokes and find the butterfly on the last pane. Try the wrong choices and walk the three stops of Overflow walk. [Compare both views](../../game/verification/arda-worlds/petal/index.html#sight) at wall 5. Holding the first arrival moves four openings to 954. With C6/A7 compare the cabinet and east wall from 279 to 286 and the west edge of the north wall at 1005–1006. [Evidence and limits](../../game/verification/arda-worlds/petal/README.md) include all 24 maps.

### FROSTWHEEL-MEDICS · Spokeline

Find the medics connects the empty moulds on the market wall to the workers carrying a friend past the bakery. Players can inspect either clue first. Both routes end with the white cross on the blanket clasp. The four Bicycle stops still resume from the journal.

[Compare both cameras and play the clues offline](../../game/verification/arda-worlds/spokeline/index.html) · [Controls, timings and limits](../../game/verification/arda-worlds/spokeline/README.md)

All 16 bots can now leave the east lane after stopping alongside the deck. The first 128 contact windows and 109 split lines match Petal. The older east door visibility issue remains open below.

### FROSTWHEEL-TRIM · Archlight

At the first clear shot, Amber 2 now sees Cyan 7 along the outside of the market. The east doorway has seven shallow courses on each side. The builders left the iron frame and timber doors inside the hall. The other entrance, both walkable openings and the snowy lane retain their original geometry for movement.

[Compare both cameras at tick 342](../../game/verification/arda-worlds/archlight/index.html) · [The 16 exits and 128 assignments](../../game/verification/arda-worlds/archlight/trim-navigation.json) · [Visibility, limits and timing](../../game/verification/arda-worlds/archlight/README.md)

### SPINDLE-WATER · Tidemark

The sailmakers pass the water off as canvas. At the quay, count the jars beneath the scanner. Read the arrows from either face of the ramp to find the neighbours sharing water at the market. The harbour now reaches the horizon behind the crane. The original harbour walk and both detours still return to the saved view.

[Play the stills](../../game/verification/arda-worlds/tidemark/index.html#route) · [Check both approaches](../../game/verification/arda-worlds/tidemark/water-navigation.json) · [Evidence and limits](../../game/verification/arda-worlds/tidemark/README.md)

### SPINDLE-SHUTTER · Rebate

The north oak shutter now projects 54.4 mm at its thickest brace. At tick 97 Amber 5 can see the first edge of Cyan 5 in either assignment. The wall still protects the player at 96. The four-metre exit, other shutter, paths, guided walk, AI scanner story and collision geometry are unchanged.

[Compare both sides](../../game/verification/arda-worlds/rebate/index.html) · [First twelve pixels](../../game/verification/arda-worlds/rebate/index.html#trace) · [Limits and timings](../../game/verification/arda-worlds/rebate/README.md)

### SPINDLE-RECEIVER · Fender

The receiver’s striped steel post now covers the five blocked C1/A6 shots at ticks 561–565. The neighbouring open shots, the C6/A3 east clearance and the C5/A5 shutter opening remain intact in both assignments. The 128 races and 192 walks retained their original paths. Across the full receiver sweep each movement policy gained 616 matches with visible cover and kept 59,676 open lines.

[Step through the impact](../../game/verification/arda-worlds/fender/index.html#trace) · [Route sweep](../../game/verification/arda-worlds/fender/fender-navigation.json) · [Visibility and timings](../../game/verification/arda-worlds/fender/README.md)

### COIL-MARKET · Waxwing

The visitor can now read gate 07, match the seal on one of two letters and avoid the AI sorter by posting through the winged slot. Three umbrellas on the printed receipt identify the makers’ stall. All 26 choices, wrong turns, replay and exit work by keyboard and touch emulation. Both destinations at the locker and post retain the same first sight, 79 split assignments and 14 changes when holding.

[Try the delivery](../../game/verification/arda-worlds/waxwing/index.html) · [Compare both runners](../../game/verification/arda-worlds/waxwing/index.html#sight) · [Tests and remaining gap](../../game/verification/arda-worlds/waxwing/README.md)

### COIL-LOCKER · Rivet

A folded steel rim over the low strap and two rear catches meet the existing collision planes. All 7,092 crossings per policy touch visible metal, including the 96 that missed before. The C2/A2 opening at 37 stays clear by 8.841 mm. The new trim covers the last few pixels at 34 from Cyan’s camera while that shot remains blocked. Neither movement nor the AI sorter story changed.

[Compare all three corners](../../game/verification/arda-worlds/rivet/index.html) · [Test the opening](../../game/verification/arda-worlds/rivet/index.html#trace) · [Results and limits](../../game/verification/arda-worlds/rivet/README.md)

### ROSEVAULT-CLOCK and ROSEVAULT-RELAY · Bellflower

PM 06 tracks the station route and PM 10 tracks Explore. The station is the 24th interactive story. Compare the brass radio key, the loose petal and the four holes in the ticket. Three pulses repeat 04. Send the fourth to see the last train answer. Return through the clockmaker’s shop and potters’ lane.

Navigation verified all 14 selected misses and 806 crossings at the two repaired fixtures per movement policy. Clear lines, first contacts, shot recipients and the other 23 stories hold. The inspection frames show small losses at the edges of some silhouettes. Physical phone readability remains open.

[Play the photographs](../../game/verification/arda-worlds/bellflower/index.html) · [Both cameras](../../game/verification/arda-worlds/bellflower/index.html#inspect) · [Routes and limits](../../game/verification/arda-worlds/bellflower/README.md)

### ROSEVAULT-POST and ROSEVAULT-ARCHES · Waymark

PM 06 and PM 10 closed the four outstanding station edges. With both team assignments, all 348 moving and 344 held crossings now meet the intended panel. The sight and damage replays still agree. At ticks 277–294 a full room can yield an A7 hit above the platform even when the duel misses. Keep that control in future audits.

The porters hide directions in a scarf. Follow thread starts at the station or at the end of Call train. Ten views and twenty choices lead from the needle to the family shelter. Both stories passed touch emulation and keyboard checks. Recheck the two pale bands and the narrow toolbar on a physical handset when available.

[Follow the thread](../../game/verification/arda-worlds/waymark/index.html) · [Compare the post](../../game/verification/arda-worlds/waymark/index.html#inspect) · [Tests and limits](../../game/verification/arda-worlds/waymark/README.md)

### SPINDLE-SHOULDER · Breakline

PM 06 and PM 10 reviewed the dock receiver and the west quay. The 451 new faces include a tapered metal rim, a life ring and a cable reel. The final reliefs sit on the slope of the old casing. The first upright versions hid 43 actors in the 640-pixel review. None of those losses remain. The complete sweep covers the 2,455 gaps per movement policy, including 66 elevated contacts, and preserves the 59,676 clear shots. Two shots at tick 398 still meet the old rubber 9.046 mm inside cover.

Guide tug lets the visitor send the scanner towards the buoy and free the water crew. It opens directly or after Pass the scan. Both paths, all 20 choices, reduced motion, an interrupted crossing and return to the original camera passed. Physical handset performance remains open.

[Play the story](../../game/verification/arda-worlds/breakline/index.html) · [View the approaches](../../game/verification/arda-worlds/breakline/index.html#inspect) · [Measurements and limits](../../game/verification/arda-worlds/breakline/README.md)

### SPINDLE-CENTRE · Gullwing

The [shutters](../../game/verification/arda-worlds/gullwing/index.html#inspect) now clear all 59,676 open lines in each policy. All 50,881 stopped lines still meet geometry. The first two 640-wide A5 views at ticks 97 and 98 grew from 12 and 16 to 93 and 112 visible pixels. The pipe, clips, two leaves and mural were isolated in 32 combinations. Both doors and the receiver remain usable. [Gull Hall](../../game/verification/arda-worlds/gullwing/index.html) continues the rescue with four cameras and three pairs of lamps. [Evidence and limits](../../game/verification/arda-worlds/gullwing/README.md).

### LIFT-LANTERN · Wickglass

Environment and QA verified a [base marker and a working tram](../../game/verification/arda-worlds/wickglass/index.html) at Cerulean Lift. The foot now shows its width and the clinic route has a second entry. Both assignments retain four A3 interceptions, the same deck timings and all 11,178 sampled actor readings. [Compare the lamp and teammate separately](../../game/verification/arda-worlds/wickglass/index.html#controls). The shaft above the base remains narrower than the collision volume. The device follow-up stays open.

### OPAL-DISTANCE · Kitewire

The [two-tone markers](../../game/verification/arda-worlds/kitewire/index.html#controls) preserve the seven punches and the post 29 correction. At 37 m the original colours separated in 0 of 36 A8 trials. The updated colours separated in all 36. The [flight](../../game/verification/arda-worlds/kitewire/index.html) connects the markers to a nine-stop warning for the stranded crew. All 18,342 actor masks and 828 recipient checks match. The [portrait fix](../../game/verification/arda-worlds/kitewire/toolbar.json) restores the original car view to 138 px at 320 × 568 with the new action present. Physical handset checks stay open.

### OPAL-EDGES · Rivetline

Environment and QA used [translucent markers](../../game/verification/arda-worlds/rivetline/index.html) on six pieces of cover. The opaque prototype narrowed the view at tick 389. The release marks all 135 previously unexplained stops while preserving all 86,116 clear samples per policy and all 20,148 tested actor masks. [Separate the opaque hits from marker contacts](../../game/verification/arda-worlds/rivetline/native/rivetline-edges.json). The 135 gaps in solid geometry remain. Confirmed on desktop with narrow views simulated.

### OPAL-CANVAS · Prismline

Rendering and gameplay QA restored both clear views in the [Opal comparison](../../game/verification/arda-worlds/prismline/index.html). At 640 × 360 the C6 view has 24 rival pixels at tick 389 and the A6 view has 34 at tick 235. Both mark assignments now pass all 160 clear edge controls. The shots at 388 and 390 remain blocked. All 24 worlds retain both routes and the WebGL captures match byte for byte before compression. See the [performance and sight checks](../../game/verification/arda-worlds/prismline/README.md).

### OPAL-COST · Crossgrain Canvas replay

Rendering and QA moved static camera triangles and projected corners into reusable buffers. The [eight-pose replay and 52 pairs](../../game/verification/arda-worlds/crossgrain/index.html) compare moving and parked cameras in both test orders. All 1,648 full-frame pairs preserve the colour and depth buffers, including the 24- and 34-pixel views. Rechecked both approaches on all 24 maps and all 3,456 opening races. [Measurements and limits](../../game/verification/arda-worlds/crossgrain/README.md).

### Glint · Sector atlas and OPAL-BLOCKED

[Open the atlas report](../../game/verification/arda-worlds/glint/README.md). Explore now compares three fixed views per sector across all 24 worlds. Each view leads back into the scene. Both screen sizes passed all 72 pairs. The desktop test also returned to a magnified origin from every angle. Crossgrain routes, cover and map identities stay in place.

OPAL-BLOCKED closed. [The 13 views](../../game/verification/arda-worlds/glint/art/index.html) distinguish the eleven hidden torsos from two exposed controls. All 25 visible WebGL samples on blocked views came from equipment. None passed through opaque surfaces. Keep the signed shots.

### GARDENS-TRAY · Rainfold

The [paired gallery](../../game/verification/arda-worlds/rainfold/art/index.html) follows the amber slot on the scanner to the covered middle tray. Both faces of the rack show the opening. The [Explore switch](../../game/verification/arda-worlds/rainfold/switch/switch.json) restores the cloth on departure at both zooms. Moving the cuttings below the cart rail preserved the four crouching controls. [Both approaches](../../game/verification/arda-worlds/rainfold/native/after-rain-tray.json) and [all damage outcomes](../../game/verification/arda-worlds/rainfold/native/damage.json) match Glint. [Results and limits](../../game/verification/arda-worlds/rainfold/README.md).

### GARDENS-REVERSE and GARDENS-PUMP · Afterrain

Gameplay QA and Rendering reproduced all 92 A6 hits per roster. Removing A3 in the [diagnostic views](../../game/verification/arda-worlds/afterrain/art/index.html) exposes C4. C4 still cannot hit A6. The 10 mm trial at the second shelter restored only one model in the six small WebGL cases. Keep collision, damage and shelter edges unchanged. See the [build comparison](../../game/verification/arda-worlds/afterrain/README.md).

The web client and environment team connected the AI seal to the hand pump, the [flowering rail](../../game/verification/arda-worlds/afterrain/story/rail-after.webp) and the ninth tray. [All 18 choices](../../game/verification/arda-worlds/afterrain/story/tour.json) passed on keyboard and emulated touch. PM 06 and PM 10 retain both story entrances and the original return camera.

### OPAL-SEAMS and OPAL-LANTERNS · Scallop

At 13 starting views and seven lateral positions each, [all 91 room outcomes](../../game/verification/arda-worlds/scallop/native/after/room.json) match Afterrain. Gameplay QA kept the two visible controls and 11 blocked shots. Rendering discarded a trial at panel 27 after it altered 30 moving silhouette comparisons. Keep the survey lamps. [Archived views](../../game/verification/arda-worlds/scallop/art/index.html) separate equipment, bodies and shadows.

The environment and web teams connected both cabinet faces to the [swallow on the wire](../../game/verification/arda-worlds/scallop/story/wire-after.webp). **Light span** is available directly and after **Fly signal**. Keep three shutters, 16 choices, retries, reduced motion and return at the original zoom. [Checks and remaining limits](../../game/verification/arda-worlds/scallop/README.md).

### GARDENS-FITTER, GARDENS-FRAMES and the nursery · Sunshower

In **Divert rain**, reach **Pink** and guide the butterfly to three different flowers. A second tap on the same flower does not advance the count. Keep **Tray** available without solving the flower puzzle. [Desktop](../../game/verification/arda-worlds/sunshower/story/webgl-1120-complete.jpg) · [Touch emulation](../../game/verification/arda-worlds/sunshower/story/webgl-320-complete.jpg).

In the [moving test](../../game/verification/arda-worlds/sunshower/motion/sunshower-sight.json), Fitter first becomes visible one or two ticks after the first hit when both players move. At aim 101 the remote position blend extends the gap to three or four ticks. [View the exact poses](../../game/verification/arda-worlds/sunshower/art/index.html). [The performance comparison](../../game/verification/arda-worlds/sunshower/README.md#performance) isolates the pipework and records static, actor and effect costs separately. Attack rules and shelter dimensions stayed fixed.

### SALT-FRAMES desktop and SALT-WELL · Wellmark

**Mark well** opens the paper survey directly or after **Find the well → Rust**. The village can recover its well by tracing the rust channel. [Before](../../game/verification/arda-worlds/wellmark/story/before-room.webp) · [Survey](../../game/verification/arda-worlds/wellmark/story/after-survey.webp) · [Water reaches the village](../../game/verification/arda-worlds/wellmark/replay/village.webp).

[Tests](../../game/verification/arda-worlds/wellmark/README.md) cover direct selection, both mistakes, the old story, return, postcards and the five-stop walk. The archival desktop test reproduced the slower Brinefold p95. The new comparison separates inspection and swivel costs across three quality levels. Physical handset work continues under SALT-HANDSET.

### SAFFRON-DELIVERY and SAFFRON-READABILITY desktop · Skiff

In **Deliver case**, put the two-stripe case on the boat, close the shutter and sail to the clinic. [Watch the crossing](../../game/verification/arda-worlds/skiff/replay/crossing.webp). Both entry points, two wrong cases, scanner interception, replay, reduced motion, the original puzzle and Salt walk passed.

The [paired tests](../../game/verification/arda-worlds/skiff/README.md) found the same 25 colour gains, 34 C8 controls, 44 blocked controls and ten misses on both releases. Only three of the 25 gains include body pixels. In motion A5 hides C5 in the five standing views at +350 mm. The locker and ramp comparison retains 34,248 paired visibility readings. Physical-device checks continue under SAFFRON-HANDSET.

### CINDER-SIGNAL and CINDER-BODY · Nightfold

Explore and Environment art delivered the [paper moth](../../game/verification/arda-worlds/nightfold/replay/flight.webp). Enter via **Fold moth** or the end of **Find book five**. Choose the two stars, tilt the violet pane, then count three golden lights. PM 06 and PM 10 acceptance covers the [two entries and retries](../../game/verification/arda-worlds/nightfold/story/tour.json), [Key walk](../../game/verification/arda-worlds/nightfold/walk/walk.json), both zooms and original shelf and window.

Rendering and Gameplay QA compared 636 stationary and 368 moving samples. At aim 14 all eight successful shots were possible while the presented target had no visible body. [Review the same frames](../../game/verification/arda-worlds/nightfold/readability/after/lantern.png). Keep the 20 Hz presentation and current damage rules during the follow-up. The [18,150 paired measurements](../../game/verification/arda-worlds/nightfold/motion/nightfold-sight.json) retain both teams’ paths and masks.
### CINDER-EDGE and SAFFRON-ENDS · Bookcloth

Level art marked the west bookcase with a gilt key and the clinic lockers with a matching seal. [Compare 24 pairs of views](../../game/verification/arda-worlds/bookcloth/index.html). Gameplay QA confirmed that all 22 originally unmarked stops now meet the trim. All 126 originally open shots remain open. [One-millimetre sampling](../../game/verification/arda-worlds/bookcloth/intervals.json) reveals gaps between original sample positions.

The old exact silhouette test detects differences. Review the [per-pixel audit](../../game/verification/arda-worlds/bookcloth/README.md#visibility) and compare the first and last visible frames before changing any edge. No server dimensions or timing rules changed.

### REEDLINE-LIGHT and CINDER-TIME · Moonwake

PM 06 assigned the nursery to Environment art and Explore. PM 10 reviewed the route and phone layout. The CTO accepted the [shutters, moth and restored starting camera](../../game/verification/arda-worlds/moonwake/README.md) after six runs covering both renderers and 156 observed states. The CO kept the scanner and the vault visible by moving the expand button below them. Gameplay QA checked [C5 at four positions and seven walking phases](../../game/verification/arda-worlds/moonwake/cinder/README.md). Moving the feet alone recovered six of the eight bodies. The other two require further inspection. No change to live timing or collisions.

### CLOUDBELL-BELLOWS, BOOKCLOTH-INTERVALS and CINDER-STANDING · Fernspring

PM 06 assigned the greenhouse pump to Environment art and Explore. PM 10 checked the old and new entrances, the pressure controls and a return through the nursery. The [bellows](../../game/verification/arda-worlds/fernspring/README.md) passed all 50 pressure transitions and six interactive runs. Gameplay QA identified an [eight-direction steering snag](../../game/verification/arda-worlds/fernspring/checks/README.md) and a way around the cabinet. The CO retained the existing case dimensions after the [edge comparison](../../game/verification/arda-worlds/fernspring/edges/README.md). The recessed rail hid A7 from C8 and the very thin foil gave little visual guidance. The [standing Cinder target](../../game/verification/arda-worlds/fernspring/cinder/README.md) cleared the upright by a fraction of one output pixel at tick 11. The shot reached the cylinder while the body mask stayed empty.

### CLOUDBELL-TURN and SAFFRON-PAINT · Wayfern

The greenhouse now leads visitors from the east arch past cabinet 19 to a gold seed at (8, 3). The [return walk and steering tests](../../game/verification/arda-worlds/wayfern/checks/README.md) retain the manual turn. At the harbour the two clinic stripes wrap the corners of lockers 19 and 20. [Compare the markings](../../game/verification/arda-worlds/wayfern/index.html) at 1× and 2×. Both places keep their cover, firing rules and routes. [Surface tests](../../game/verification/arda-worlds/wayfern/saffron/README.md) preserve the open shots and document the remaining geometric discrepancies.

### KESTREL-RETURN and CLOUDBELL-EDGE · Haulback

PM 06 assigned the rescue to Explore and Environment art. PM 10 checked both existing choices, the third choice, replay, reduced motion and return. The [brake and winch](../../game/verification/arda-worlds/haulback/README.md) use the stranded passenger’s reply. The CTO moved the berth from segment 4 to 6 after finding rear sill contact with the roof. The [final path](../../game/verification/arda-worlds/haulback/film/README.md) clears the roof and platform throughout the 1,221 samples. Gameplay QA retained the [previous paths and combat views](../../game/verification/arda-worlds/haulback/checks/README.md). The CO kept the current Cloudbell route pending a visual review of the [shorter fern](../../game/verification/arda-worlds/haulback/edge/README.md).

### CLOUDBELL-INLAY · Frond

Environment art compared the long fern, the centred test and the [two-part inlay](../../game/verification/arda-worlds/frond/index.html) from both directions. The gold tips now lead from the arch through (8, 3) to the bell. Navigation kept the turn, the cabinet and the original tile. A second pass pulled the tip clear of nine sampled shoe edges. See the [mask replay](../../game/verification/arda-worlds/frond/masks/README.md) and [movement and performance results](../../game/verification/arda-worlds/frond/checks/README.md). Desktop views at phone widths cover the layout. Recognition on a physical phone remains open.

### SALT-BRAKING and SALT-ORCHARD · Drawell

Gameplay QA reproduced the [30 cm braking difference](../../game/verification/arda-worlds/drawell/rooms/README.md) and isolated the two targets. Rendering checked [both views](../../game/verification/arda-worlds/drawell/sight/README.md) over ticks 310–314 with all 16 seats. The CO kept the original rules. Explore and Environment art added the [fox’s key and cherry orchard](../../game/verification/arda-worlds/drawell/index.html) after the well. All six control runs reached the harvest. The [regression checks](../../game/verification/arda-worlds/drawell/checks/README.md) cover both teams and all 24 environments.

### CLOUDBELL-GPU · Drawell

Rendering repeated the [static pass and replay](../../game/verification/arda-worlds/drawell/timing/README.md) in reverse and with identical packages. The earlier 0.41 ms increase in static GPU p95 did not recur in reverse order. Keep the tile and actor masks intact.

### GARDENS-PEEK and GARDENS-NINTH · Underleaf

* [The ninth bed](../../game/verification/arda-worlds/underleaf/README.md) opens in all 60 possible flower orders. Six playthroughs exercise key entry, touch emulation, mistakes, repicking, replay and camera restoration. Five runs keep the earlier 18 choices. The optional opening took 12.7 ms at p95 on desktop Chrome, High at 800 × 450 and 2×.
* [Both directions](../../game/verification/arda-worlds/underleaf/rooms/README.md) preserve all 12,456 room samples per build. In the [360 × 204 view](../../game/verification/arda-worlds/underleaf/sight/README.md) with smoothing, first damage is possible at tick 11 from A7 or tick 13 with mirrored aim from C6. The first body pixels appear at 15 in both cases. Drawing the local weapon leaves these results unchanged. A strong patch appears at 17. Recognition remains unmeasured.
* [Regression](../../game/verification/arda-worlds/underleaf/checks/README.md) retained 24 stories, 22 walks, 2,368 bot visits, 38,094 movement samples and 116,412 stationary shots. The 16-seat replay matched all 143 actor sets and 16 image samples. The opening sound preferences still persist independently.

### SAFFRON-BEACON and SAFFRON-EDGE · Homewake

* [The night crossing](../../game/verification/arda-worlds/homewake/index.html) follows the clinic delivery. Three signal switches, the opening scanner, an independently controlled bow lamp and the returning skiff use the original harbour. Six configurations covered 59 visits each, including 30 new visits. The six saved cards matched their game frames. The 194-frame recording preserves the two flashes and turn. The return took 9.8 ms at p95 on desktop Chrome, High at 800 × 450, 2×.
* [Room trials](../../game/verification/arda-worlds/homewake/edges/README.md) retained 44,040 moving commands and 113 controls per build. All 374 original and 190 additional reverse samples stopped at cover. [The image trials](../../game/verification/arda-worlds/homewake/sight/README.md) separate A5’s obstruction at +350 mm from the 0 mm case where removing A5 does not reveal the target.
* [The full checks](../../game/verification/arda-worlds/homewake/checks/README.md) retained 24 stories, 22 walks, 2,368 bot visits, 30,438 approach samples, 92,160 sight tests, 26,184 stationary shots and all 16 image checkpoints on the 143-frame match replay. Sound choices remain independent.

### SALT-TAIL · Longer Salt Archive replays

[Inspect 94 warmed-up frames and all six repetitions](../../game/verification/arda-worlds/homewake/timing/index.html). Drawell's matched p95 was 0.10 and 0.11 ms higher than Frond's in the two comparison orders. The pooled p95 was lower in both. All 106 actor sets and 16 image checkpoints agreed. The [two same-build controls](../../game/verification/arda-worlds/homewake/timing/README.md) give context for the noise. No change to the renderer or orchard is warranted by these runs alone.

### ROSEVAULT-CLOCK and ROSEVAULT-TILES · Pinion

The shelter star winds a clock at the station. [Turn the key](../../game/verification/arda-worlds/pinion/index.html) three times and open the shutters. The bird points to the reflected jug. From the lane use **Look back** to find the return clock. The player can reset the spring, replay the flight, save both views and resume the station walk. Reduced motion skips the travel between poses.

The first standing view on the return shows 11 high-contrast jug pixels and 353 clock-board pixels. The near post masks part of the dial. [Inspect 48 matched views](../../game/verification/arda-worlds/pinion/tiles/README.md) through both zooms and stances. Moving the inspection 20 cm off the door frame kept [both walks and the bot routes](../../game/verification/arda-worlds/pinion/routes/README.md) clear. [The release record](../../game/verification/arda-worlds/pinion/README.md) covers the original choices, the remaining worlds and the measured cost.

### SALT-SPIKES · Detent

[Inspect the three timestamps and both neighbours](../../game/verification/arda-worlds/detent/index.html). After the initial second, the only new character buffers arrived at 58, 78 and 83. Preparing the character models before the replay kept the same uploads but removed the compilation delay. The renderer now packs the final buffer directly. [The 4,548 loadout comparisons](../../game/verification/arda-worlds/detent/rigs/README.md) and [24-world checks](../../game/verification/arda-worlds/detent/checks/README.md) retained the same geometry, camera paths and cover. Both builds admit the same actors for all 106 frames. All 16 historical checkpoints and six additional ones match.

The [paired replay](../../game/verification/arda-worlds/detent/README.md) shows faster whole frames at 78 and 83 in both orders. The effect at 58 varies. The median across 94 warmed timestamps remains 1.00 ms. The original live calls at those times were already short. Check a full-rate live recording separately.

### COALCLAY-GLAZE and COALCLAY-RACK · Sunplume

The fired kiln now offers **Tile**. Lift the AI shutters, read the stitches on the cream jar and return the feather to the potters’ hoopoe. Both decoys explain their missing stitches. The repair supports replay, reduced motion and a saved postcard. In the world, the gatehouse now points toward the feather on the way out and the bowl on the way back. [Try the tile and compare 48 photo pairs offline](../../game/verification/arda-worlds/sunplume/index.html).

[Both teams](../../game/verification/arda-worlds/sunplume/routes/README.md) covered 13,232 ticks without a wall contact. The two builds agreed on all 88 shots. The signs clear 936 grazing lines. All 42 extra bot goals completed, with four replans by the van in each build. All 24 maps, 22 walks and the original 54 kiln views passed their [regression checks](../../game/verification/arda-worlds/sunplume/README.md).

### COALCLAY-VAN · Clasp

Environment art, Navigation and QA delivered [the repaired potters’ van](../../game/verification/arda-worlds/clasp/README.md). Both old Wayfinder stops were at the front. Testing three models found 30 more stops without matching surfaces at the two ends. The potters’ reclaimed scanner case and sill guards account for all 32. All 80 hits still land and all 140 stops still block. Both teams completed the rack walk and its return. [Compare the two-centimetre step](../../game/verification/arda-worlds/clasp/index.html) from either side.

The [bot investigation](../../game/verification/arda-worlds/clasp/routes/README.md#how-to-reproduce-the-bot-pause) reproduced a short wait after host pings from the south. The offset goal avoided the wait. No patrol, goal, collision or steering code changed. Navigation owns the follow-up below.

### INK-EDITION and COALCLAY-PING · Imprint

Explore and Environment art delivered [the courier’s hand press](../../game/verification/arda-worlds/imprint/index.html) with three tactile ink choices, lever, rolling impression, reduced motion, replay and postcard. Both original routes, retries and the broadcast retained [66 visits](../../game/verification/arda-worlds/imprint/register.json). The six new playthroughs covered [136 states](../../game/verification/arda-worlds/imprint/story/tour.json).

Navigation fixed the first turn from a reused starting cell. [All three delayed ping crossings](../../game/verification/arda-worlds/imprint/routes/README.md) now clear the van. All 11 clean ping trials, five ordinary patrol rooms, 2,368 standard bot visits and 3,072 races kept their results. QA verified [both teams on 24 maps](../../game/verification/arda-worlds/imprint/checks/README.md). The book guide turn and the cost of extra sweeps are tracked separately.

### INK-RAIL, INK-QUILL and COALCLAY-PLAN · Quillbend

Explore moved one intermediate cue 15 cm east, leaving the bookbinder’s balcony and the three destinations intact. [All 4,125 starts](../../game/verification/arda-worlds/quillbend/routes/README.md) now clear the turn. Both input methods completed the original walk, including resume, reload and restart. Environment art painted the two westward turns and wrapped the beam with the courier’s quill. Compare [52 pairs and the two camera traces](../../game/verification/arda-worlds/quillbend/index.html). [Both teams on every map](../../game/verification/arda-worlds/quillbend/checks/README.md) preserved access, 150 cover checks, 2,368 visits and 3,072 races. Close-up sole contact has its own follow-up.

Navigation measured [three marked departures](../../game/verification/arda-worlds/quillbend/routes/allocations.json). The first steering call allocated 0, 3,360 or 4,320 bytes on the original server. Later calls allocated zero at those positions. A list traversal control identified a possible saving of 32 bytes per lookup.

### COALCLAY-SWEEP, INK-SOLE and INK-FARE · Punchmark

[The marked departures](../../game/verification/arda-worlds/punchmark/routes/README.md) retain the corrected turn. The first steering call no longer allocates in the three tests. All 24 worlds matched on 17,248 height queries, 39,424 floor sweeps and 133,252 wall sweeps. The global checks retained both teams’ starts, cover, 2,368 visits and 3,072 opening races.

[The courier’s ticket](../../game/verification/arda-worlds/punchmark/index.html) sits within the two existing copper panels. Compare the 48 WebGL pairs and 32 Canvas pairs. [The painted corner](../../game/verification/arda-worlds/punchmark/checks/README.md) restored all 621 changed WebGL masks, and the 336 Canvas controls kept every actor sample. The three Book walk stops and saved state survived both local playthroughs. The [next survey](../../game/verification/arda-worlds/punchmark/workshop/workshop.json) covers five Frostwheel camera angles.

### FROSTWHEEL-REPAIR and FROSTWHEEL-YARD · Goldspoke

[Compare the press, the courier and the yard](../../game/verification/arda-worlds/goldspoke/index.html) from 14 playable views. A matching wheel, parcel and westbound arrows now lead from the workshop to the studio. Both doors remain clear. Keyboard and portrait touch emulation completed the four guide stops and a separate loop back to the stand. All 43,987 earlier prepared triangles matched.

[The global checks](../../game/verification/arda-worlds/goldspoke/checks/README.md) cover both teams, all 24 worlds and 22 walks. Local shot recipients and actor masks matched. The paired draw median rose 0.3 ms. Follow up on the old cover gaps inside the repair shop and the delayed exit east of the deck.

### FROSTWHEEL-APRON · Spokeguard

The [rack and tool case](../../game/verification/arda-worlds/spokeguard/index.html) fill 42 centre gaps. All 128 direct targets stayed visible. The 72 blocked centre shots meet a visible surface. The usable 1.51 m aisle passed 96 tests. [The two inputs](../../game/verification/arda-worlds/spokeguard/routes/README.md) kept all four stops and the glass studio return. The opening races, routes and 24 worlds passed the paired checks. Both six-view runs finished at a median of 3.8 ms.

### FROSTWHEEL-ANGLE · Ferrule

The [repair aisle](../../game/verification/arda-worlds/ferrule/index.html) now shows cover on all 8,808 sampled lines intersecting the furniture. The original 12,892 hits stayed clear. The two additional pieces fit inside the stand and bench, keeping the passable width and the bicycle guide. The 24 worlds passed the paired checks. The next [Resonance survey](../../game/verification/arda-worlds/ferrule/resonance/README.md) followed the existing route from the score to the instrument workshop in both directions.

### FROSTWHEEL-EAST · Wheeltrack

[Four photo pairs](../../game/verification/arda-worlds/wheeltrack/index.html) show the first cyan runner taking the turn 13 ticks earlier. The [server change](../../game/verification/arda-worlds/wheeltrack/README.md) removes 15 contacts on the 16 east departures and clears all 7,152 off-axis tests. The approach and the standard routes retain their existing contacts. All 24 world revisions, cover, sight, guides, audio choices and race outcomes matched Ferrule. The additional controls recovered 52 runs and expose a remaining problem when the goal moves.

### FROSTWHEEL-RETARGET · Rimshift

Navigation and Simulation recovered the eight retargets on each route object with a bounded approach to the latest target. [Paired traces](../../game/verification/arda-worlds/rimshift/README.md) show all 288 arrivals, unchanged motion in the 272 prior successes, 72 additional legal arrivals and 72 refusals. The old approach, normal departures, 384 ordinary pursuits, eleven Coalclay ledgers and all 24 worlds passed. The next environment work begins at the music stand.

### REST-RIGHT · REST-BENCH · REST-EXIT · Fifthnote

Environment art, Navigation and QA completed the route from the score to the west gate. [Six paired views](../../game/verification/arda-worlds/fifthnote/index.html) show the new musician, pickup, radio and return markers. [Verification](../../game/verification/arda-worlds/fifthnote/README.md) retains the original 104 circuits, all 736 bot goals across both test routes, 792 local visibility masks and the 24-world suite. The legacy low-bench impact is unchanged. The rival behind the separating wall was hidden in every paired test.

## Kilnmark · Glaze Circuit and the Resonance side gate

The [seven stops](../../game/verification/arda-worlds/kilnmark/index.html) follow the potter’s gold repair from the rack through the studio to the courtyard. Both collection orders, all 416 prescribed bot legs and 48 lines through openings and cover passed. [Release evidence](../../game/verification/arda-worlds/kilnmark/README.md) includes the unchanged interception and two crouched corner retries. At Resonance the three large opaque fields draw inside out. Both renderers reproduced all 64 reference frames.

## Inkferry · Rime Ferry print shop

Environment art completed the wide exit, right turn, door marker, four proofs and crossing above the plates. [Eight views and the recorded detours](../../game/verification/arda-worlds/inkferry/index.html) show the route. Navigation retained both stances and teams over 49.348 m. [QA](../../game/verification/arda-worlds/inkferry/README.md) matched 544 bot legs, 64 independent crossings, both nursery orders and the 24-world suite. The known canal shot remains blocked on tick 320.

## Goldfold · Coil Market repair yard

Closed COIL-LANTERN and COIL-SHELTER. [Two turns and the mural](../../game/verification/arda-worlds/goldfold/index.html) connect the kitchen to both gates. Both teams covered the [55.177 m extension and walk](../../game/verification/arda-worlds/goldfold/routes/README.md). Closed GLAZE-CORNER-TURN with a [separate diagnostic](../../game/verification/arda-worlds/goldfold/turn/README.md). The shipped controller reached all targets on its first plan at both tick rates.

## Claywing · Rosevault north terrace

Closed ROSE-NORTH, ROSE-RELAY and ROSE-FIRED. Environment art restored ground under the outer houses, marked the bend and carried the bird from the shutter onto the rounded vessel. [Eight comparisons, the recorded walk and 21 background pairs](../../game/verification/arda-worlds/claywing/index.html) run offline. [Navigation](../../game/verification/arda-worlds/claywing/routes/README.md) checked 800 bot legs, both doors and 48 platform trials. [QA](../../game/verification/arda-worlds/claywing/checks/README.md) matched 387,168 static shot results and all 144 station views. No movement, combat, sound or saved route changes.

## Brassline · Rosevault platform and cover review

Closed ROSE-PLATFORM-LINE, ROSE-EDGE-RAYS, ROSE-TERRACE-COST and COIL-COUNTER-SIGHT. The [guide](../../game/verification/arda-worlds/brassline/index.html) shows the inlay and the 25 mm and 465 mm margins. [Both teams](../../game/verification/arda-worlds/brassline/routes/README.md) completed 800 existing and 128 additional bot goals. [All 24 worlds](../../game/verification/arda-worlds/brassline/checks/README.md) retained routes and audio behaviour. [The terrace comparison](../../game/verification/arda-worlds/brassline/README.md) isolates the skyline and jar paint while holding the full shadow map. [The two cover issues](../../game/verification/arda-worlds/brassline/edges/README.md) are reproduced. Their visual fixes remain open.

## Carryover · 21 December 2026

[Scope comparison and Ranked restoration](../../game/verification/arda-worlds/carryover/index.html). Rosevault passed the centered 3× scope in both renderers and both motion preferences. Switchyard 5v5 retained the verified A and B results after restart and isolated restoration. No changes to collision, routes, default audio, maps or saved settings. Keep physical-device and public-service checks open.

## Lastseat · 21 December 2026

[Return comparison](../../game/verification/arda-worlds/lastseat/index.html) · [QA results](../../game/verification/arda-worlds/lastseat/README.md). Each archive passed 32 returns in two simultaneous 8v8 rooms, four immediate replacements and four fresh seats after the reservation window expired. In Rosevault two Chrome clients recovered their own audio mixes and interrupted a reload without spending ammo. Coil Market passed the firearm display and input checks. The internal server ran five modes. The prior native comparison still matches all 24 revisions, cover, navigation and speed checks. Keep the two archives intact. No changes to maps, team rules or player settings.

## Dispatchcheck · 21 December 2026

[Two players in Rosevault](../../game/verification/arda-worlds/dispatchcheck/index.html) verified one shot, the reload and a knife sprint after local confirmation by code and link. The [internal variant](../../game/verification/arda-worlds/dispatchcheck/README.md) skips the opening. The player archive preserves it. Neither may be published yet.

Both teams retained the 24-map baseline, 384 starts, 150 cover checks, 3,072 opening races, 2,368 bot visits, 98 saved states and 22 walks. All 384 pursuits completed with the same four brief contacts, at most nine ticks. Preserve the existing movement, map and sound settings through freeze. Check concurrent departures and returns before the frozen five-mode run.

## Relaybench · 21 December 2026

[Full archive replay](../../game/verification/arda-worlds/relaybench/README.md) covers all 24 maps, the 384 pursuits and both teams. [Compare the paused tab and interrupted reload](../../game/verification/arda-worlds/relaybench/index.html) with 16 verified Chrome connections. [Eight 90 s rounds](../../game/verification/arda-worlds/relaybench/matches/README.md) and [shorter burst tests](../../game/verification/arda-worlds/relaybench/pairs/README.md) passed shot ordering. Four brief bot contacts remain visible in [the map summary](../../game/verification/arda-worlds/relaybench/routes.json). No map, story, movement or server file changed.

## Safestop · 21 December 2026

[Late commands and remote view](../../game/verification/arda-worlds/safestop/README.md) now have separate checks. A 1.2 s omission previously cut through cover in 278 of the measured segments. The same test counted zero after the correction. The [interactive route](../../game/verification/arda-worlds/safestop/index.html) includes a real turn and original browser captures. Both spawn orders passed for all 24 maps. [Saved audio choices](../../game/verification/arda-worlds/safestop/audio/README.md) survived a return in the same browser profile. [Concurrent 8v8 trials](../../game/verification/arda-worlds/safestop/rooms/README.md) delivered every accepted shot. Server cost needs longer tests.

## Continuity · 21 December 2026

The [inter-round return](../../game/verification/arda-worlds/continuity/interval/README.md) preserves the series. Eight interrupted reloads in 8v8 recovered the correct equipment. [Decisive Ranked matches](../../game/verification/arda-worlds/continuity/ranked/README.md) kept ratings and XP on return. [Third-person reloads](../../game/verification/arda-worlds/continuity/pose/README.md) remain behind cover. The shared renderer changed the 11 city revisions. Both teams' routes, the archive identities and saved walks passed [comparison](../../game/verification/arda-worlds/continuity/README.md).

## Roundtrip · 21 December 2026

[Full-round and replay checks](../../game/verification/arda-worlds/roundtrip/series/README.md) passed on two local browsers. [19 before and after pairs](../../game/verification/arda-worlds/roundtrip/README.md) include a smaller nearby trace, a readable 3× sight and the new stage display. The [six older contacts](../../game/verification/arda-worlds/roundtrip/chase/README.md) cleared and 384 pursuit routes completed. Keep existing route geometry. The 24 map revisions, 22 walks and controls stay in place. [8v8 measurements](../../game/verification/arda-worlds/roundtrip/network/README.md) justify a separate host CPU check.

## Trigger · 21 December 2026

FPS-FIRE passed [combat and controller checks](../../game/verification/arda-worlds/trigger/README.md). All 24 map revisions stayed fixed. The same directed route, visibility, bot, jump and ramp checks passed on the integrated server. Keep the six earlier contacts and physical device checks open.

## Stride · 21 December 2026

[Movement tests](../../game/verification/arda-worlds/stride/movement/README.md) passed the ten simulation schedules and every published ramp. [Handling checks](../../game/verification/arda-worlds/stride/handling/README.md) covered the 21 slots. [Two local players](../../game/verification/arda-worlds/stride/README.md) confirmed stance, weapon swaps, reload and landing. Track the remaining scope and device limitations in [the release plan](release-dec24.md).

## Foldsignal · 21 December 2026

| Ticket | Owner and review | Verified result |
|---|---|---|
| COIL-OVERPASS | Environment · Gameplay | [Both scanner faces](../../game/verification/arda-worlds/foldsignal/index.html), four pier marks and two atlas photographs. [Route checks](../../game/verification/arda-worlds/foldsignal/checks/regression.json) include 240 moving silhouettes and 92,160 sight samples. |
| GLAZE-RETURN | Rendering · QA | [13 identical previews](../../game/verification/arda-worlds/foldsignal/render/README.md) and reduced first return cost. An immediate reopen varied between trials. |
| STORY-RETRIES | Exploration · Scenario | [60 journeys](../../game/verification/arda-worlds/foldsignal/story/README.md) including 39 histories where the sixth choice expires at step 12 and is available again at step 13. |

## Echofoil · 21 December 2026

| Ticket | Result |
|---|---|
| SKY-SURVEY | [24 before and after pairs](../../game/verification/arda-worlds/echofoil/index.html) show individually drawn machines from existing stops. Kept all 72 atlas poses. Refreshed 22 current plates. |
| STORY-FIFTH | [528 fifth choices](../../game/verification/arda-worlds/echofoil/story/outcomes.json) from all 256 fourth paths. Of the fifth panels, 286 were new on that route and 28 repeated the immediately preceding clue and choices. Marks identify 251 recent actions on 231 panels. Nine wrapped labels needed more room. |
| ROSEVAULT-DRAWS | [Matched submissions](../../game/verification/arda-worlds/echofoil/render/rosevault.json) after waiting for eight materials. A controlled load order reproduced the 16-call difference. The old loading order was never recorded. |
| GLAZE-CALLBACK | [Hidden preview](../../game/verification/arda-worlds/echofoil/render/glaze.json) moved out of the open Explore panel's first draw. The preview can still take time after closing. |

## Turnleaf · 21 December 2026

**DEPTH-ROTATION** passed [3,596 paired checks](../../game/verification/arda-worlds/turnleaf/touch/README.md) across the 124 third panels. At 480 and 511 px, 496 closed and 496 open views now fit. R3 repeated those screens and separated the atlas from movement controls under simulated cutouts. Water tug and Clinic dock also passed the [narrow display checks](../../game/verification/arda-worlds/turnleaf/README.md#narrow-controls).

**STORY-ENDINGS** covered [all 256 fourth decisions](../../game/verification/arda-worlds/turnleaf/story/README.md) with WebGL and Canvas. Of those, 101 led to a previous clue with the same choices. A crew print and the six most recent choices now appear in All places during every story. [Journal records](../../game/verification/arda-worlds/turnleaf/log/entries.json) cover 35 branches. Six long routes checked numbering and clearing, including 19 steps in one story. Both installed ports reached Home port and downloaded the exact frame.

## Storyglass · 21 December 2026

**STORY-ROTATION** passed across 35 story branches. At 568 × 320 all [101 photographed panels](../../game/verification/arda-worlds/storyglass/story/README.md) fit, including the five layouts that already worked. All 198 first decisions returned to their saved entrance across three runs. [Open journal](../../game/verification/arda-worlds/storyglass/touch/README.md) passes rose from 300 to 1,400 out of 1,400. All 36 pinned views fit and 12 repeat downloads matched.

**ENTRY-SIGHT** aligned two indoor views with the street. [Door tests](../../game/verification/arda-worlds/storyglass/checks/README.md) show the opening in both renderers at three sizes. Walking, sprinting and crouching cleared the walls without moving a start or changing a map revision.

**STORY-ESCAPE** reproduced the third Escape dropping the player back into the lobby on four stories in both renderers. All 48 restarts now [keep the clue](../../game/verification/arda-worlds/storyglass/README.md#keyboard-restarts). A further [124 choices](../../game/verification/arda-worlds/storyglass/checks/depth.json) fit at the default lens with the journal closed in both renderers.

## Gatefold · 21 December 2026

ENTRY-ROTATION and FROSTWHEEL-ENTRY passed. [Touch QA](../../game/verification/arda-worlds/gatefold/touch/README.md) checked all 24 crew signs, safe insets, enlarged postcards, pinned confirmations and both orientations. [Story QA](../../game/verification/arda-worlds/gatefold/story/README.md) restored all 249 entrances. [Movement QA](../../game/verification/arda-worlds/gatefold/checks/README.md) confirmed the two blocked cameras are now clear. All 24 maps retained their revisions, geometry and guided walks. The [walking guide](../../game/verification/arda-worlds/gatefold/index.html) offers 72 routes and two sets of entrance photos.

The separate story layout still clips controls at 65 of 70 sampled stops on a short landscape phone. The CTO assigned the follow-up below. Fourteen older desktop headings still show legacy map labels beside the fictional crew signs.

## Wayfinder · 21 December 2026

OUTPOST-ROTATION and COVER-ROTATION passed on the local release. [Near and far views](../../game/verification/arda-worlds/wayfinder/posts/README.md) preserve the route, clue and heading through both detours. [Shelter checks](../../game/verification/arda-worlds/wayfinder/cover/README.md) cover both sides of every crossing, platform loops, saved frames and a second visit to Water run. At 568 × 320 the tour places movement controls below a 303 × 243 scene with the journal closed. All 72 stops showed the selected object and hint at 1×. [QA](../../game/verification/arda-worlds/wayfinder/checks/README.md) checked both teams, bots, sight, light, sound and local timings. The [guide](../../game/verification/arda-worlds/wayfinder/index.html) includes a question for each shelter.

The entrance is a separate state. A 24-sector test exposed hidden hints on entry and return. An isolated trial restored them. Opal Viaduct needs a full row for story choices. Frostwheel has an obstructed first view and a small journal issue. The CTO took the next checks below.

## Bridgeview · 21 December 2026

- CROSSING-HINT accepted. The [keyboard guide](../../game/verification/arda-worlds/bridgeview/keys/README.md) stayed visible in all 1,152 crossing checks, 432 neighboring stops and 96 returns, including 40 from platform signs.
- CROSSING-VIEW accepted. The median height of the forward picture at 320 × 568 rose from 69 to 202 px. All [768 WebGL and 160 Canvas touch checks](../../game/verification/arda-worlds/bridgeview/touch/README.md) passed. These are Chrome simulations. Opening the journal can reduce the view to 62 px.
- All [144 crossings](../../game/verification/arda-worlds/bridgeview/checks/README.md) retained the original walk, run and crouch behavior. The deck occupies more pixels in all 96 portrait samples. Side cover can fall outside the picture, especially at 2×. Use [the offline guide](../../game/verification/arda-worlds/bridgeview/index.html) to compare the two banks.

## Chartfold · 21 December 2026

- ATLAS-PIN accepted. The [retained postcard](../../game/verification/arda-worlds/chartfold/pin/README.md) stayed fully visible in 400 views. A further 336 closed arrivals kept the controls accessible. All 72 exports matched.
- ATLAS-CLUE accepted. All [48 returns](../../game/verification/arda-worlds/chartfold/clue/README.md) showed the original story clue and choices. Both platform directions, Bed 9 and timed landings passed. Dismissal, 503, late success and a changed revision were tested separately.
- [Gameplay](../../game/verification/arda-worlds/chartfold/checks/README.md) retained both teams’ access, cover, 2,368 bot visits and 22 walks. The [gallery](../../game/verification/arda-worlds/chartfold/index.html) includes 61 pairs.

## Moorleaf · 21 December 2026

- TUG-PIN accepted for new story photos. [All 48 first-stop views](../../game/verification/arda-worlds/moorleaf/pin/README.md) kept both controls fully in view at 320 × 568. All 186 exports matched their original PNGs. [The collection](../../game/verification/arda-worlds/moorleaf/collection/album.json) retained 24 pictures and their sector marks through a browser restart. Continued travel with an older pinned card goes to ATLAS-PIN.
- BREAKWATER-DEPARTURE accepted. The [60 Hz peak](../../game/verification/arda-worlds/moorleaf/departure/README.md) fell from 59.96° to 40°. On 56 queued starts the new build always aligned within 5° in 200 ms. All locks, spawns and continuous walks passed. [Both teams](../../game/verification/arda-worlds/moorleaf/checks/README.md) kept their routes, cover and sightlines.

## Towline · 21 December 2026

- TUG-COMPACT accepted by Exploration and QA. [All 24 first scenes](../../game/verification/arda-worlds/towline/touch/README.md) gained height at 320, 360, 390 and 420 px. At 421 px all 24 retained their previous frames. The 320 × 568 Water tug picture grew from 288 × 69 to 288 × 173. At 568 × 320 the controls fit beside it. Both clocks are visible at 2× and the pump dial at 1×.
- BREAKWATER-BURST accepted for continuous walking. [The pier test](../../game/verification/arda-worlds/towline/burst/README.md) reduced peak angular steps to 36°, 18° and 9° at 30, 60 and 120 Hz. Maximum lag rose from 56.43° to 57.52°. All 50 target acquisitions remained immediate. [Both teams](../../game/verification/arda-worlds/towline/checks/README.md) retained cover, paths and visibility. Hardware touch and real network delivery remain unverified.

## Waypane · 21 December 2026

- GLAZE-LOBBY accepted. [All 24 entrances](../../game/verification/arda-worlds/waypane/panels/README.md) now carry individual crew signs on desktop. Clipped movement guides fell from 686 to zero in 1,248 comparisons. All [48 immediate return saves](../../game/verification/arda-worlds/waypane/cards/README.md) matched the visible camera per release. The first story frames kept their previous sizes.
- BREAKWATER-DELIVERY accepted for targeting. [Fifty acquisitions](../../game/verification/arda-worlds/waypane/delivery/README.md) on each of three schedules faced the latest received direction immediately. The separate walking trial remains offline. [Both teams](../../game/verification/arda-worlds/waypane/checks/README.md) kept their starts, cover, visibility and paths. No map revision changed.

## Kilnrest · 21 December 2026

- **GLAZE-ENTRY** moved the request ahead of dialog layout and skipped combat audio setup on silent lobby visits. [Opening traces](../../game/verification/arda-worlds/kilnrest/README.md#entry-timing) separate transfer, handler time, scene setup, rendering and callback intervals. A late response after closing cannot replace the next scene. Canvas reopening performance remains variable.
- **GLAZE-FOOTER** verified [1,160 layouts](../../game/verification/arda-worlds/kilnrest/story/README.md), 108 visits and 32 exports. The hint came back into view in 716 cases. All 240 short landscape views passed after moving Expand out of the bowl. The [other 23 sectors](../../game/verification/arda-worlds/kilnrest/panels/README.md) had 32 corrected desktop frames across 13 sectors.
- [World checks](../../game/verification/arda-worlds/kilnrest/checks/README.md) retained all 24 revisions, signed approaches, cover, bots, sound choices and actor masks. No gameplay or map data changed.

## Wakebend · 21 December 2026

- **BREAKWATER-SIX** tested the A6 shortcut and kept the existing route. The [384 races](../../game/verification/arda-worlds/wakebend/control/README.md) and 249,920 timed shots agree in the release. The 67-tick A6 deficit on metres 4–8 remains. The visible change removes five sharp turns there at 60 Hz. See the [matched views](../../game/verification/arda-worlds/wakebend/turns/README.md).
- **BREAKWATER-COVER** confirmed the [A3 and A8 sightlines](../../game/verification/arda-worlds/wakebend/cover/README.md) and actual victims from both sides. The C2 standing centre shot closes at step 15. The crouching walk remains open through step 19.
- [Release checks](../../game/verification/arda-worlds/wakebend/README.md) include both modes, 24 sectors, saved audio, both renderers, the tug route, a clean launch and an offline comparison. Human play and physical device review remain open.

## Claylight · 21 December 2026

- GLAZE-CANVAS reduced first-click and sowing medians in [alternating Chrome sessions](../../game/verification/arda-worlds/claylight/README.md#glaze-circuit-timing). Reopens were mixed. Both orders, all 32 postcards and [278 image checks](../../game/verification/arda-worlds/claylight/glaze/README.md) passed. [Compare screenshots and switch renderers](../../game/verification/arda-worlds/claylight/index.html).
- DYER-NARROW recovered all 224 previously scrolling [short-screen cases](../../game/verification/arda-worlds/claylight/jar/README.md) among 384 trials. All 5,784 measured controls passed. The smallest touch landscape tested was 400 × 320.
- FRONTLINES-CONTROL tracked [115,200 deck intervals](../../game/verification/arda-worlds/claylight/control/README.md). Both runners entered within five seconds in 368 of 384 races. All 16 exceptions involved seat six at Breakwater. [Occupied-room checks](../../game/verification/arda-worlds/claylight/angles/README.md) isolated the A3 and A8 angles. These three sectors do not score for deck occupancy.

## Goldrim · 21 December 2026

- DYER-JAR-TOUCH recovered all 14 cropped portrait readings in [146 paired story views](../../game/verification/arda-worlds/goldrim/story/README.md). A further 84 rotation checks and [72 short-screen checks](../../game/verification/arda-worlds/goldrim/compact/README.md) cover the carving, the journal and movement. [Compare 36 photo pairs](../../game/verification/arda-worlds/goldrim/index.html).
- ROSE-FIRST-STEPS identified A7 as the runner opening the two early angles. [The first 60 ticks](../../game/verification/arda-worlds/goldrim/rose/README.md) matched in both releases. Preserve the shipped arrangement. [All 24 maps](../../game/verification/arda-worlds/goldrim/checks/README.md) kept their openings, cover, walks and bot routes.

## Amberfold · 21 December 2026

**ROSE-OPENING** and **ROSE-PETAL**. The [paired start adjustment](../../game/verification/arda-worlds/amberfold/starts/README.md) removed the 456 centre hits without a new or transferred spawn hit. The [larger sweep](../../game/verification/arda-worlds/amberfold/checks/README.md) retained 2,652 off-centre hits. In different positions, 60 shots reached the intended target instead of an intervening player and twelve became misses. All 416 door and 96 shelter returns finished within 2 mm of the assigned start.

The loose petal now matches the orange lamps. Both zooms and the Blue retry passed [208 paired story stops](../../game/verification/arda-worlds/amberfold/story/README.md). [Compare the photographs and all deck entries](../../game/verification/arda-worlds/amberfold/index.html). The motion follow-up and the [next framing study](../../game/verification/arda-worlds/amberfold/jar/README.md) are in the queue.

## Raincurl · 21 December 2026

**COIL-HOOKS** and **GLAZE-REOPEN**. Both delivery paths, retries, immediate saves and return cameras passed across [172 paired visits](../../game/verification/arda-worlds/raincurl/story/README.md). Each [umbrella hook](../../game/verification/arda-worlds/raincurl/marks/README.md) now contributes five connected pixels at 1× on the 288 × 136 software receipt. [Try the delivery and compare the views](../../game/verification/arda-worlds/raincurl/index.html).

The [24-world comparison](../../game/verification/arda-worlds/raincurl/checks/README.md) preserved 240 market routes, 416 door returns, 160 courier legs and 128 opening races. [Glaze Circuit](../../game/verification/arda-worlds/raincurl/glaze/README.md) reopens faster on both renderers. The first Canvas draw and planting still merit isolated measurement. The next sector has a [pre-existing occupied spawn hit](../../game/verification/arda-worlds/raincurl/openings/README.md) on both builds.

**FRONTLINES-OPENINGS** recorded [the three paired starts](../../game/verification/arda-worlds/raincurl/openings/README.md). Rosevault split deck arrivals 64–64, Breakwater 63–63 with two ties, Rime Ferry 64–64. No human rounds were measured. The races measure first entry. Holding a contested deck remains unmeasured.

## Quaymark · 21 December 2026

**RIME-NOTCHES** and **GLAZE-SWITCH**. Both frame codes are visible through all [132 crane comparisons](../../game/verification/arda-worlds/quaymark/marks/README.md). The [public tour](../../game/verification/arda-worlds/quaymark/story/README.md) passed both orders, 32 retries and 24 immediate postcards. Its first clue names the marks beside the frames. [Load the ferry offline](../../game/verification/arda-worlds/quaymark/index.html).

The [24-world checks](../../game/verification/arda-worlds/quaymark/checks/README.md) matched on 56 ferry routes, 76 patrol legs, both teams’ sight and 213,640 shot outcomes. The [bowl transition](../../game/verification/arda-worlds/quaymark/glaze/README.md) uses one geometry build for the inspection and a smaller copy for the repair. After restoration and close all six observed visits released both sets of data. Reopening still costs about 200–230 ms.

## Seedrise · 21 December 2026

**GLAZE-SPROUT** and **DYER-JAR-JOURNAL**. At the [kiln](../../game/verification/arda-worlds/seedrise/story/README.md), the five new leaves now follow the sowing action in either collection order. The comparison covers 108 public visits and [36 fixed perspectives](../../game/verification/arda-worlds/seedrise/views/README.md). All 16 planted postcards matched. The [jar](../../game/verification/arda-worlds/seedrise/jar/README.md) now fits the open journal in 22 previously scrolling desktop cases. All 152 closed-journal views stayed fixed. [Compare 88 pairs](../../game/verification/arda-worlds/seedrise/index.html).

Both teams retained [112 routes, 36 patrol turns and the same cover](../../game/verification/arda-worlds/seedrise/checks/README.md). The trolley retained all [198 paired visits](../../game/verification/arda-worlds/seedrise/cableway/README.md). The [ferry study](../../game/verification/arda-worlds/seedrise/ferry/README.md) found a covered frame mark in all 16 loaded views. The [timing trial](../../game/verification/arda-worlds/seedrise/README.md#drawing-times) measures the cost of entering the joined scene.

## Pinroll · 21 December 2026

**RESONANCE-PINS** and **DYER-JAR-ZOOM**. Players can now read the musicians’ [five ivory notes](../../game/verification/arda-worlds/pinroll/heads/README.md) from either side of the field radio. Each mark gained contrast against its own dark seat. The upright rear grip clears the sign. Both note sequences keep their pitches. The relay still repeats four pulses and leaves the fifth socket empty. The [story check](../../game/verification/arda-worlds/pinroll/story/README.md) covers 140 visits per build, retries, replays and both returns. The [jar](../../game/verification/arda-worlds/pinroll/jar/README.md) now fits after **Smooth → See original** at 2× with the journal closed. Eleven of 152 poses needed a change.

The [release report](../../game/verification/arda-worlds/pinroll/README.md) covers all 24 worlds. Both teams keep their cover and access. The [combat checks](../../game/verification/arda-worlds/pinroll/checks/README.md) compare 104 routes, 15,594 positions and 136,864 fixed and moving shots. Only **Five beats** changed among the 144 atlas pictures. [Compare 280 pairs](../../game/verification/arda-worlds/pinroll/index.html) or [read the pins](../../game/verification/arda-worlds/pinroll/heads/index.html) offline. The [next story test](../../game/verification/arda-worlds/pinroll/bowl/README.md) reproduces the early sprouts in both orders.

## Waystitch · 21 December 2026

**FROSTWHEEL-COATS** and **DYER-JAR-WIDE** shipped together. The [bakery](../../game/verification/arda-worlds/waystitch/story/README.md) has a shuttered AI eye, a directional white patch on the leading coat and three buttons on the other. Both rescue orders ask for the arrow. The original **Blue** answer, **Red** retry and both exits remain. In the [tiny view](../../game/verification/arda-worlds/waystitch/arrow/README.md), removing the white mark changed 14 grayscale pixels by at least 32 levels at 1× and 51 at 2×. The [new jar frame](../../game/verification/arda-worlds/waystitch/jar/README.md) recovered all 33 clipped views across 152 pairs, with no loss of street width.

[Release checks](../../game/verification/arda-worlds/waystitch/checks/README.md) cover 24 worlds, both teams, 20,441 opening positions, 256 door and 96 shelter returns, 472 occupied poses and 252,008 shot outcomes. All 144 atlas images matched. Compare the [270 pairs](../../game/verification/arda-worlds/waystitch/index.html). The [radio trial](../../game/verification/arda-worlds/waystitch/pins/README.md) gives the next artist measurements from the untouched game and a larger test head.

## Presswell · 21 December 2026

**INK-PRESS-WELLS** and **DYER-JAR-FRAME** shipped together. [Ink Junction](../../game/verification/arda-worlds/presswell/README.md) now has matching leaf, eye and sun cases on both sides of the van. The hand press keeps its original camera and answers. Both builds completed 136 story visits each. Red selections rose from 72/96 to 96/96 in the [touch matrix](../../game/verification/arda-worlds/presswell/ink/README.md). All outer selections, pulls and returns passed. The 320 px postcard now includes extra scenery. In Dyer’s Cut, six of 56 checked layouts gained height. All 98 carving references fit the 320 × 568 ordinary 1× view.

[Both teams](../../game/verification/arda-worlds/presswell/checks/README.md) retained all starts, cover, actor masks, 320 door returns, 62 single-plan patrol turns, 115,976 fixed shots and 488 moving shots. Only the Last edition atlas plate changed. Use [the viewer](../../game/verification/arda-worlds/presswell/index.html) and the [tap replay](../../game/verification/arda-worlds/presswell/ink/taps.html) offline. The [next investigation](../../game/verification/arda-worlds/presswell/coats/README.md) measured both bakery approaches in Frostwheel.

## Giltbarb · The dyers’ mark

**DYER-NOTCH** and **SAFFRON-SKIFF-520** reached both local player ports. The [jar](../../game/verification/arda-worlds/giltbarb/notch/README.md) now has two bright bands along its cut and copper lines along the other side. At 288 × 137 the missing vane measured 13 strong pixels at 1× and 51 at 2×, up from 11 and 42. The [machine copy and cart](../../game/verification/arda-worlds/giltbarb/story/README.md) stayed unchanged. Keyboard and touch retained all 18 visits, both returns, five walking probes and 11 survey stops. [All 24 worlds](../../game/verification/arda-worlds/giltbarb/checks/README.md) retained their maps and actor masks.

The [skiff controls](../../game/verification/arda-worlds/giltbarb/skiff/README.md) passed 80 of 80 offset taps, up from 32. A second CSS pass resolved the 47 px side insets at 512 and 521 px. The final run covered 280 taps and 168 journal views on two renderers. Real hardware remains open. The CO accepted the paired evidence and routed the [Ink Junction findings](../../game/verification/arda-worlds/giltbarb/ink/README.md) to Exploration.

## Slingpost · The clinic line

**CERULEAN-HOIST** and **SAFFRON-SKIFF-WIDTH** reached both local ports. [Carry supplies](../../game/verification/arda-worlds/slingpost/story/README.md) now raises a separate case 1.54 m per pull. At 320 px the cross rises 27 pixels per pull before leaving the frame on handover. Both inputs kept 27 visits, seven walking probes, the saved camera and the original wall relief. [42 actor masks and 28 match captures](../../game/verification/arda-worlds/slingpost/checks/README.md) matched. Try [the rope](../../game/verification/arda-worlds/slingpost/rope/index.html) or [the comparison](../../game/verification/arda-worlds/slingpost/index.html) locally.

The [skiff](../../game/verification/arda-worlds/slingpost/skiff/README.md) fits at 699 × 320 and 700 × 315. Across eight sizes and inset combinations on two renderers, 16 of 16 offset taps selected the middle case, up from four. Both ports returned to Kiln Arcade. Touch used browser emulation. The [signature trial](../../game/verification/arda-worlds/slingpost/notch/README.md) recorded the next map before any installed art change.

## Quillmark · The potters’ three feathers

* **COALCLAY-VAN-KEY** completed by Environment and QA. [The stamp](../../game/verification/arda-worlds/quillmark/index.html) clears the wheel, placard and rivet on both sides. [The rescue](../../game/verification/arda-worlds/quillmark/story/README.md) passed 32 choices on each input and all eight saved frames. Two narrow kiln buttons grew from 31 to 143 CSS px. The standing reverse 2× view crops the key. Crouch at 1× on that side to see all three feathers.
* **SAFFRON-SKIFF-HEIGHT** completed by Exploration and QA. [700 × 320 and 915 × 441](../../game/verification/arda-worlds/quillmark/skiff/README.md) retain 44 px or larger targets. Ten expanded taps with both notices selected the correct case. Smaller fallback widths remain queued.
* **KESTREL-SECOND-GPU** completed by Rendering and QA. [Both browsers and both GPUs](../../game/verification/arda-worlds/quillmark/colour/README.md) reproduced the late changes and matched their own repeats. The two browser channels agree per adapter. Preserve the separate adapter baselines.

## Bowline · The sailmakers’ disguise

* **SPINDLE-SAILS** completed by Environment and QA. [Six sleeves](../../game/verification/arda-worlds/bowline/index.html) uncover the ship marks. [Five viewports](../../game/verification/arda-worlds/bowline/watch/README.md) keep all six tips in the opening clue. Both teams kept their routes, all 128 water legs completed and [669,696 sampled shots](../../game/verification/arda-worlds/bowline/checks/README.md) caused no opening damage.
* **SAFFRON-SKIFF-COLUMN** released for Deliver case. [All 12 offset taps](../../game/verification/arda-worlds/bowline/skiff/README.md) selected the middle item in Chrome touch emulation. Hardware and the two boundary sizes remain open.
* **KESTREL-COLOUR** reproduced. [The 102nd read](../../game/verification/arda-worlds/bowline/colour/README.md) begins a repeatable change in 27 frames. Both explicit-false runs recovered 128 reference hashes. The player renderer remains unchanged.

## Shutter · Radio and passenger

**KESTREL-WATCH** shipped with [two matching plates](../../game/verification/arda-worlds/shutter/README.md) and a direct instruction for Rescue watch. The close-up still frames the radio. [Five screen sizes](../../game/verification/arda-worlds/shutter/watch/README.md) passed the atlas return. The [rescue](../../game/verification/arda-worlds/shutter/story/README.md) passed all replies, brake retries, winch actions and the two local ports. [Both teams](../../game/verification/arda-worlds/shutter/checks/README.md) kept access and cover.

**FROSTWHEEL-LARGE** shipped after [1,488 layout comparisons](../../game/verification/arda-worlds/shutter/layout/README.md) and 324 additional scale checks. **SAFFRON-TOUCH-SPACE** compared the current controls with [two private alternatives](../../game/verification/arda-worlds/shutter/skiff/README.md). The side option selected the desired middle target on 12 of 12 offset taps. Carry its footer and short-screen limits into the next trial.

## Plimsoll · Cloudbell water levels

**CLOUDBELL-FLOAT** shipped with [six floats](../../game/verification/arda-worlds/plimsoll/README.md) and [a corrected guided close-up](../../game/verification/arda-worlds/plimsoll/glass/README.md). All 18 scale and limit points and three centres fit at all five tested sizes. [The vent and bellows](../../game/verification/arda-worlds/plimsoll/story/README.md) passed on both player ports.

**FROSTWHEEL-INSET** shipped after [1,488 layout comparisons](../../game/verification/arda-worlds/plimsoll/layout/README.md) at ordinary and 125% clue sizes. **CINDER-TURN-WALK** corrected four combined inputs and preserved eight controls. **SAFFRON-SKIFF-TOUCH** measured [196 direct hits and 42 misses per build](../../game/verification/arda-worlds/plimsoll/controls/README.md). The follow-up targets the middle hit width. Chrome emulated touch and insets.

## Ripcord · Medics at the hoist

**SAFFRON-CASE** shipped with [an interrupted strap](../../game/verification/arda-worlds/ripcord/README.md) and two updated atlas views. Both teams kept their cover and opening routes. [Free the case and Deliver case](../../game/verification/arda-worlds/ripcord/story/README.md) passed on both ports. [The landscape delivery](../../game/verification/arda-worlds/ripcord/passage/README.md) retained all 96 poses and cleared 33 scrolling cases.

**CINDER-SEND** now fits the nine stitches and radio in [five automatic close-ups](../../game/verification/arda-worlds/ripcord/send/README.md). **OUTPOST-INSETS** and **LANDSCAPE-STORY** shipped after [the touch sweep](../../game/verification/arda-worlds/ripcord/layout/README.md). All 53 earlier overflows cleared and the 876 sign views remained unchanged. Chrome emulated inputs and insets.

## Hemline · Cinder Library and touch controls

**CINDER-RIBBON** shipped on both sides of the field case with [nine stitches on each fold](../../game/verification/arda-worlds/hemline/README.md). The 1× stamp and its atlas picture show the new binding. Both renderer paths kept all occupied silhouettes. The [book and night routes](../../game/verification/arda-worlds/hemline/story/README.md) passed on both ports. The camera study remains private.

**OUTPOST-POCKET** and **OUTPOST-LANDSCAPE** shipped after [176 portrait](../../game/verification/arda-worlds/hemline/pocket/README.md) and [990 landscape](../../game/verification/arda-worlds/hemline/landscape/README.md) comparisons. The journal scrolls independently. The sign checks include all 24 worlds and ten extra circuits. Physical touch hardware and the separate portrait inset study remain open.

## Rivetmark · Opal Viaduct and the outpost signs

**REEDLINE-OUTPOST-FRAME** shipped after [816 paired states](../../game/verification/arda-worlds/rivetmark/layout/README.md). The shared desktop rule fits 316 affected visits in the 24-world sweep and leaves 294 comparison states alone. **OPAL-SPAN-BOLTS** shipped with [sixteen open washers](../../game/verification/arda-worlds/rivetmark/README.md). All 112 routes, 90 patrol legs and 129,056 controlled shots matched. Both public ports passed Find the kite and Light span.

**KILN-BOARD-REPLY** closed with [the existing screen retained](../../game/verification/arda-worlds/rivetmark/kiln/README.md) after 1,676,376 measured shots in two copies. **BREAKWATER-TUG-INTERRUPT** rejected all four stale taps in the [private camera experiment](../../game/verification/arda-worlds/rivetmark/walk/README.md). Hardware checks remain open.

## Potsherd · Reedline Conservatory

**REEDLINE-CLAY-LABELS** shipped with [six stamped faces](../../game/verification/arda-worlds/potsherd/README.md) and a [control fix](../../game/verification/arda-worlds/potsherd/layout/README.md). At 320 × 568 Expand covered part of the rightmost tag. In the Reeds story it now sits below the pots. Both live tours completed 44 visits, all 20 choices and 11 Guide moth stops. All 168 routes, 106 patrol legs, moving sight checks and controlled shot results matched.

**KILN-C7-REPLY** compared [13 private versions](../../game/verification/arda-worlds/potsherd/kiln/README.md). Keep the original. **BREAKWATER-TUG-TOUCH** reproduced and fixed the second-touch release in an [isolated browser trial](../../game/verification/arda-worlds/potsherd/walk/README.md). Physical touch and interruptions remain open.

## Waxmark · Tideglass Works

**TIDEGLASS-FLASK-FRAME** shipped. The [final panel](../../game/verification/arda-worlds/waxmark/fit/README.md) fits the picture and keyboard hints in all three desktop layouts. UI and QA checked 35 states on five screen sizes and replayed the delivery on both player ports. The far 1× frame still blends the small glints. Use 2× for the wax detail.

**TIDEGLASS-FLASK-SEALS** shipped. All six [wax impressions](../../game/verification/arda-worlds/waxmark/index.html) stay 4.5 mm inside the original tabs at the tightest point. [The ferry](../../game/verification/arda-worlds/waxmark/story/README.md) passed all 16 choices on keyboard and emulated touch. [Both teams](../../game/verification/arda-worlds/waxmark/checks/README.md) kept 88 routes, 82 bot legs, 96 door returns and 128 deck outcomes. Existing angled hits on Amber 6 and the 1.625 s median deck gap remain.

**KILN-C7-STRAFE** found [26 lost replies](../../game/verification/arda-worlds/waxmark/kiln/README.md) in 81 lateral positions. **BREAKWATER-TUG-STANCE** restored a [950 mm crouch](../../game/verification/arda-worlds/waxmark/walk/README.md), held the requested bearing and removed the first redraw jump. Holding two touches together still failed to switch zoom in the emulator. Keep these two experiments out of play.

## Copperband · Salt Archive

**SALT-RECEIVER-DIALS** shipped. [Three tuning marks](../../game/verification/arda-worlds/copperband/index.html) fit inside the copper rims on each side. All three remain visible in the 320-pixel 1× sample. The [well route](../../game/verification/arda-worlds/copperband/story/README.md) passed all 20 choices and the 18 survey actions with keyboard and emulated touch. [Both teams](../../game/verification/arda-worlds/copperband/checks/README.md) kept 104 routes, 98 bot legs, 160 door returns and all 128 deck outcomes. Paired median cost rose by 0.125 ms on Canvas and held steady on both WebGL sizes.

**KILN-C5-RETURN** tested [429 private variants](../../game/verification/arda-worlds/copperband/kiln/README.md). The 12.349 m tip restored C5 and C8 and kept all 160 visits. A6 retains six of 37 tested angles toward C7. A longer return affected travel. **BREAKWATER-TUG-WALK** checked [614 frames](../../game/verification/arda-worlds/copperband/walk/README.md) through full walks, return, turns, crouching, jumps and a paused zoom. The trial reduced the first step to 6.18 mm, but the crouching eye fell to 610 mm and zoom shifted it by 100 mm mid-route. Keep both experiments private.

## Dewlace · the rainwater planter

**RAIN-LEAF-VEINS** shipped. Environment art and QA checked [the 13 leaves](../../game/verification/arda-worlds/dewlace/index.html) from both sides. The existing triangular outline of each blade contains a pale midrib and two side veins. [The ninth tray](../../game/verification/arda-worlds/dewlace/story/README.md) passed 53 visits per input, all 24 choices, two tray cycles and 36 walking probes. [All 112 routes](../../game/verification/arda-worlds/dewlace/checks/README.md), 160 door returns and 78 bot legs matched. Desktop Canvas cost rose by 0.20 ms per paired block median.

**KILN-OPENING-A6** tested [13 private shapes](../../game/verification/arda-worlds/dewlace/kiln/README.md). The selected return removed all 296 uniform A6 hits, preserved the other pairs and kept all 256 centre checks blocked. It changed 86 C5 positions and one race against A6. The team kept the original cover.

**BREAKWATER-TUG-TURN** reproduced a 9.37° first-step turn in the [relative camera trial](../../game/verification/arda-worlds/dewlace/turn/README.md). A second private build sets the actual story bearing and eases the eye height over 1.2 m. Both input types kept the correct heading through Face north and the first step. The three builds saved 18 matching postcards in total. Both trials retained 144 fixed shots and 32 controls each.

## Cobaltshift · three doors to the clinic

**KILN-SHIFT-TAGS** shipped. Environment art and QA verified [both approaches](../../game/verification/arda-worlds/cobaltshift/index.html). The clinic case repeats the gate counts on each face. During review the first 2× shot showed only the lower badge. Raising the story camera now shows all six diamonds and both straps at entry. [The story](../../game/verification/arda-worlds/cobaltshift/story/README.md) retains the three mistakes and retries, delivery, signal, replay and manual zoom. [The release](../../game/verification/arda-worlds/cobaltshift/README.md) retains all 136 routes, 160 door returns and 82 bot legs. The same five opening pairs remain exposed to angled shots in both builds.

**BREAKWATER-TUG-FRAME** passed the [private camera sweep](../../game/verification/arda-worlds/cobaltshift/framing/README.md). All 144 story frames fit across eight layouts and both entrances. The renderer uses its explicit heading argument. Apply the same angle to the render and compass when testing movement. The ordinary crew and atlas controls matched in all 32 checks. Free turning, walking away and postcard capture are still open.

## Brineglass · the tug crew’s pressure gauge

**BREAKWATER-PUMP-DIAL** shipped. A [blue drop and enamel scale](../../game/verification/arda-worlds/brineglass/index.html) connect both faces of the dial to the hose fitting. The [five timers and flag puzzle](../../game/verification/arda-worlds/brineglass/story/tour.json) keep both entry points, the wrong hook and battery replies, successful pumping, stowing the flag and replay. Both teams keep their [routes, covers and sightlines](../../game/verification/arda-worlds/brineglass/checks/README.md). The pump is clearest at 1×. Check the [private camera trial](../../game/verification/arda-worlds/brineglass/README.md#framing) separately.

**PARALLAX-CASE-RETURNS** closed every opening in the [private 69,724-section survey](../../game/verification/arda-worlds/brineglass/edges/README.md). Every successful shot remained visible. The new returns hide the last part of 152 blocked targets across the test views. Four underside joints still need trimming.

**SALT-A6-1170** cleared [the second pass](../../game/verification/arda-worlds/brineglass/salt/README.md) by resuming on 353 when A1 came within 75 mm of the shared point. All 302 warned crossings cleared. The separate entry rule covers 29 of 33 remaining cases at a cost of ten extra plans. Neither study changed the game.

## Daypost · both ends of the letter

**PARALLAX-DIAL-FRAME** shipped. [Send a letter and Check radio](../../game/verification/arda-worlds/daypost/index.html) show both pins, the needle and the mountain crest at 1×. Manual zoom carries into the next ordinary stop. Keyboard and touch each passed 56 states and 26 additional branch choices. See [the eight screen sizes](../../game/verification/arda-worlds/daypost/frames.json) and [the 24-world report](../../game/verification/arda-worlds/daypost/checks/README.md).

**PARALLAX-CASE-EDGES** finished in a [private scene](../../game/verification/arda-worlds/daypost/edges/README.md). The guards close all 54 sampled gaps while keeping 192 hits, 240 stops, 48 bot legs and all 1,536 successful target views readable. The finer sweep still finds 90 open axes and 1,112 open diagonals. Sixty blocked projections lose a fragment of the opponent. Keep the original case in play.

**SALT-A6-1300** finished in [isolated replays](../../game/verification/arda-worlds/daypost/salt/README.md). Stopping one step earlier preserves the steady 1,300 ms arrival. The 800 ms hold clears all five schedules at that departure. A separate 850 ms trial on 335 starts leaves 34 overlaps and adds time to 38 previously clear visits. No steering change shipped.

## Crestmail · a letter from the ridge

**PARALLAX-RADIO-PATCH** shipped on both faces of the [Parallax radio](../../game/verification/arda-worlds/crestmail/README.md). The embroidered peaks meet the envelope above a red seal. Compare [the two approaches and the mirror](../../game/verification/arda-worlds/crestmail/index.html) at 1× and 2×. All 112 recorded states matched, including reduced motion. The [court check](../../game/verification/arda-worlds/crestmail/routes/README.md) preserves 48 bot legs, 192 hits and 240 stops. Only Listening dish needed a new atlas shot. The initial close view and existing cover gaps have separate tickets below.

**SALT-A6-BURST-RELEASE** completed in [isolated replays](../../game/verification/arda-worlds/crestmail/salt/README.md). An earlier warning and a 750 ms limit on the projected crossing moved the uneven brake and release to steps 301 and 346. Both passes cleared with a 1,039 mm minimum. A6 arrived 116.67 ms later in that run and up to 816.67 ms later in the trials. The steady 1,400 ms case kept steps 313 and 352. The 1,300 ms departure still fails during the hold. No steering change shipped.

## Stitchrail · the moths on the western rack

* **CINDER-WEST-RACK** — Environment art and QA linked the [paired stars and red stitch](../../game/verification/arda-worlds/stitchrail/index.html) to the moth’s wings and the fifth book. The new timber and green tape fill all 72 earlier visual gaps. [Both occupied-room tests](../../game/verification/arda-worlds/stitchrail/routes/README.md) retain 192 hits, 240 stops, 96 bot legs, 1,256 passing steps and the earlier shelf results. The largest reduction in visible area on a successful line was 43.28%. The northern inlays remove 260 faces. The west repairs use 166. [Costs](../../game/verification/arda-worlds/stitchrail/README.md#frame-times) separate the two changes.
* **SALT-A6-SECOND-PASS** — Navigation and QA isolated [two overlaps](../../game/verification/arda-worlds/stitchrail/salt/README.md) at a steady 1,400 ms departure. Braking at 313 with the earlier release step of 352 retained 960.81 mm separation. A6 arrived 66.67 ms later. The selective policy preserved every arrival on 1,202 paired schedules and 42 waypoint checks per order. Private tests still fail during uneven updates.

## Boundleaf · five diamonds at the north rack

* **CINDER-RACK-SEAM** — Environment art and QA closed [all 72 sampled gaps](../../game/verification/arda-worlds/boundleaf/fit.json) in the visible cover. The [paired views](../../game/verification/arda-worlds/boundleaf/index.html) include the join, both faces, the east end and two approaches. All 96 hits and 120 stops match. The [millimetre survey](../../game/verification/arda-worlds/boundleaf/routes/README.md) found no holes in the sampled edge or joint strips. All 48 bot legs, 628 passing steps and 88 shelf controls match. The earlier remote position delay by shelf 19 remains. The narrowest successful shot retains 57.45% of the former silhouette.
* **SALT-A6-DOUBLE95** — Navigation and QA reproduced a 713.43 mm minimum on step 328. In the [private test](../../game/verification/arda-worlds/boundleaf/salt/README.md), a 60 mm allowance starts braking on 325 and keeps both minima above 1,097 mm. The 654 previous paired schedules, 180 newer pairs and 368 extra pairs pass in both orders. Early overlaps and added travel time still preclude a live change.

## Airwave · a signal on the north sheet

* **CINDER-NORTH-SHEET** — A [book and radio mark](../../game/verification/arda-worlds/airwave/index.html) follows the curl of the print. All 96 north views changed while the 64 controls match. [All 48 bot legs](../../game/verification/arda-worlds/airwave/routes/README.md) arrived. The 216 rack shots and 129,056 opening shots match. The rack still stops shots through 72 visible gaps. All walking and shelf masks match, including the earlier delayed shelf view. [Both story routes](../../game/verification/arda-worlds/airwave/story/tour.json) retained 170 states across five settings.
* **SALT-A6-MILLISECOND** — At 1,628 and 1,629 ms the [first waypoint](../../game/verification/arda-worlds/airwave/salt/README.md) straddles the 75 mm acceptance radius. Moving two thirds of a millisecond between 111 and 112 swaps the result. Checking the upcoming turn clears the pair and preserves all 654 earlier clock cases per order. Eighty-four of 180 new clock pairs still overlap per order. This remains a private trial.

## Nightpost · lanterns and inspection trays

* **COIL-ROOFTOPS** — The [two sides of the wall](../../game/verification/arda-worlds/nightpost/index.html) now tell the story of folded mail and machine inspection. The market route and held-item tests retain all [4,448 silhouettes and 232 shot results](../../game/verification/arda-worlds/nightpost/routes/README.md). The materials and other 813 meshes match. Both teams retained all approaches.
* **COIL-NEAR-474** — The [new ink profile](../../game/verification/arda-worlds/nightpost/point/README.md) passed all 214 fixed views and 91 of 102 nearby turns. The three gains are at step 475. At 474, +4 still shows a flat point with and without smoothing. Preserve the gold rim and letter height. Physical phone recognition remains open.
* **SALT-A6-ENTRY** — [Projected forward separation](../../game/verification/arda-worlds/nightpost/salt/README.md) clears all 222 original and 432 additional timing pairs per order, recovering 8 and 43 misses. It retains the prior forecast fallback. Some A6 arrivals are up to 133.33 ms later. At other start times two actors can converge without triggering a stop. This experiment remains outside the game.

## Quilltip · back through the gate

* **COIL-POINT-WIDTH** — The [ink bevel](../../game/verification/arda-worlds/quilltip/cut/README.md) restored the point on approach 475 with smoothing and return 83 in both modes. All 214 fixed samples pass. Small turns improved from 79 to 88 of 102. The mark fits the original oval and adds two scene triangles. [Both teams](../../game/verification/arda-worlds/quilltip/routes/README.md) retain the 232 occupied shot results and 4,448 silhouette footprints. The existing 2× standing crop remains.
* **SALT-A6-EARLY-EXIT** — [Lateral clearance](../../game/verification/arda-worlds/quilltip/salt/README.md) moved the 1,700 ms reference release from 353 to 374. A 400 ms stop until 362 produced the same 974.21 mm minimum. Clearance avoided overlap on all 338 activated early visits per order. Other visits never triggered. With irregular updates, 13 activated misses occurred before release. A private 100 ms projection still left eight misses in 222 stressed visits per order. The published movement code stays unchanged.

## Sealcut · the courier's wax

* **COIL-OVAL-CUT** — The [published cut](../../game/verification/arda-worlds/sealcut/cut/README.md) has a distinct point at all 34 gate bearings and 89 of 90 approach samples. The letter changed inside the outline of the original flap. [Both teams](../../game/verification/arda-worlds/sealcut/routes/README.md) retain all 232 shot outcomes and 2,432 actor footprints. The paired median changes were +0.10 ms at 800-wide WebGL and zero at 360 and in Canvas. Physical recognition is still open.
* **SALT-A6-CATCHUP** — At the [2,750 ms departure](../../game/verification/arda-worlds/sealcut/salt/README.md) a private 250 ms stop for A6 restores 909.93 mm of separation. Releasing after a projected clearance missed other crossings. A relative speed check clears all 360 paired schedules per order but leaves 405 overlaps per order among the 1,505 fine departures. Keep these controls outside the game.

## Reedwax · the potters reclaim the gate

* **COALCLAY-GATE-COST** — [Both sides](../../game/verification/arda-worlds/reedwax/detail/README.md) gained strong pixels in all 32 comparisons. The [1× isolation](../../game/verification/arda-worlds/reedwax/gate/README.md) used 2,400 frames per release with mirrored orders. The normal game comparison gave paired changes of 0.00 ms in both WebGL sizes and +0.05 ms in Canvas. All 936 grazing lines, 220 shots and 2,944 masks matched. The [replay](../../game/verification/arda-worlds/reedwax/checks/rooms.md) reproduces the two Gun Game impact counts by changing only the intervals.
* **SALT-A6-DOUBLE** — [The paired steps](../../game/verification/arda-worlds/reedwax/salt/README.md) reproduce the skipped 2,640 ms start. A private 500 mm forecast clears another 72 pairs per order, leaving 72 overlaps per order.
* **COIL-LETTER-WAX** — [Six stamp variants](../../game/verification/arda-worlds/reedwax/wax/README.md) at 360 × 204. The oval keeps both arms in all 34 samples. The point stays distinct at 12 of 17 offsets without smoothing and nine with smoothing. Keep the original until the cut survives movement.

## Loomshade · the watcher follows the kite

**COIL-MURAL-COST checked on the local desktop.** [Four runs](../../game/verification/arda-worlds/loomshade/mural/README.md) put the courier, umbrella and scanner together at +0.900 ms in the head-on view. At the gate the median was unchanged. Keep the artwork. The [letter test](../../game/verification/arda-worlds/loomshade/wax/README.md) found only one column of chevron pixels at the gate without smoothing.

**OPAL-C3-EDGE investigated by Environment, Rendering and QA.** [The paired room replay](../../game/verification/arda-worlds/loomshade/edge/README.md) preserves the 912 earlier outcomes and adds 336 shots with 96 overlaps. At step 112 on the shifted view, C8 fills the pixel behind C3. Lighting the concrete changes its strongest difference from 23 to 30 levels with C8 hidden and leaves it at one with C8 present. The wall remains unchanged. All 5,344 measured masks, 32 racer paths and both live handoffs passed.

**OPAL-WATCH-LENS delivered by Environment and QA.** Choose Fly signal → Gold → Fly → Right → Star. In [the viewer](../../game/verification/arda-worlds/loomshade/index.html) compare the eye and reflections as the crew raises both pennants. The successful flight is the only changed stage. All 484 active controls, 24 maps, both audio settings and the reduced-motion endpoint passed. A physical phone recognition check remains open.

**SALT-A6-PHASE and SALT-A6-BRAKE investigated by Navigation and QA.** [Variable updates](../../game/verification/arda-worlds/loomshade/salt/README.md) left six late stops per order. [Earlier warnings](../../game/verification/arda-worlds/loomshade/brake/README.md) cleared those six in both orders. Additional calculations, delays and paths that never trigger still need review. No experimental braking rule shipped.

## Twinfoil · two foil strips on the bridge

**OPAL-TWIN-BARS delivered.** Find the paired gold holes through Fly signal or walk in from the platform. [Compare both faces](../../game/verification/arda-worlds/twinfoil/index.html) and move the third tab through all 17 offsets at A8 tick 42. All four earlier losses are clear. Across both approaches, both assignments and three phone-size modes, the split holds in 462 of 612 looks, up from 374. A8 still has 150 misses. The [paired tests](../../game/verification/arda-worlds/twinfoil/README.md) preserve the flight, return, 912 shot results, two-team cover, 32 bot paths, silent defaults and saved settings.

**SALT-A6-CROSS investigated.** The [private comparison](../../game/verification/arda-worlds/twinfoil/salt/README.md) reproduced the 121.09 mm minimum in step 432. A timed stop has an arrival cost and misses other crossings in 1,505 extra departures per order. No timing rule shipped.

**COIL-FISH-COST tested on desktop.** The [equipped courier comparison](../../game/verification/arda-worlds/twinfoil/coil/README.md) alternated six page orders and six draw orders. The visible 1× difference of +0.100 ms falls within the observed control variation. Keep the print, timber, umbrella and both doorway edges.

## Sealwake · checking the middle flask

- TIDEGLASS-SEAL shipped. Environment art used the existing brass die for the [third seal](../../game/verification/arda-worlds/sealwake/glass/README.md). QA verified keyboard and touch, the tow and both retries, twelve postcards, reduced motion, two renderers, 1,168 shots and 3,360 actor masks. [All 24 worlds](../../game/verification/arda-worlds/sealwake/checks/README.md) retain their geometry, entrances, routes, atlas and saved audio settings.
- SALT-A2-TURN completed privately. Navigation [tested four rules](../../game/verification/arda-worlds/sealwake/salt/README.md) on 2,735 schedules in each planning order. The combined change removed all 34 closer passes from the later sweep but lost 85 early arrivals per order. Leave player movement unchanged.
- Rendering compared [eleven foil widths](../../game/verification/arda-worlds/sealwake/post/README.md) on Opal Viaduct. The 124 mm gap retained all seven punches and gave the first complete set of divider readings at the recorded aim. Turning by half a pixel exposed four losses. The trial remains private.

## Tuglight · the crew answers from the wheelhouse

- BREAKWATER-RECEIPT shipped. Environment art fitted [a drop and two waves](../../game/verification/arda-worlds/tuglight/water/README.md) to the glass. QA verified 60 story views, six postcards, rain, both zooms, 440 occupied shots, 3,192 masks, both teams and the [transition to 8v8](../../game/verification/arda-worlds/tuglight/routes/README.md). The [24-world checks](../../game/verification/arda-worlds/tuglight/checks/README.md) preserve all atlas files, route geometry and saved audio settings.
- SALT-A2-EDGE completed in QA. Navigation found [34 closer passes per order](../../game/verification/arda-worlds/tuglight/salt/README.md) at 2,517–2,533 ms with two uneven clocks. Preserve the published steering.
- At Tideglass Works, [the two carriers](../../game/verification/arda-worlds/tuglight/ferry/README.md) arrive correctly. Checking the seals leaves that view unchanged. [A trial on the middle bottle](../../game/verification/arda-worlds/tuglight/seal/README.md) affects 358 desktop and 29 touch pixels after inspection.

## Goldtrace · three mirrors and a signal from the tug

- PARALLAX-TRAIL shipped. The [rack ends](../../game/verification/arda-worlds/goldtrace/views/README.md) carry three equal mirror symbols. At least one gold triangle remains visible in all 366 sweep samples. Both teams retain their routes, 392 shot outcomes and 3,696 target masks. Both input methods completed the dial. Only Parallax and two current atlas photographs changed.
- SALT-A2-HORIZON completed privately. Navigation verified [725 controls and 1,005 fine starts per order](../../game/verification/arda-worlds/goldtrace/salt/README.md). Veto and extension caught all misses through 150 ms. Two of the five extra gains under extension reduce later separation. Keep both rules in QA.
- Environment art and QA found that the [water delivery](../../game/verification/arda-worlds/goldtrace/tug/README.md) changed the controls alone. [The droplet study](../../game/verification/arda-worlds/goldtrace/water/README.md) stays inside pane 459 in twelve same-frame comparisons. Six resets and postcards matched. It remains a browser study.

## Foilmark · the paper copy and the end of the mirror rack

- SALT-19-SLIP shipped. Environment art fitted a [paper copy and two tags](../../game/verification/arda-worlds/foilmark/views/README.md) in cabinet 19. Gameplay QA matched all 296 shots and 2,352 actor masks. [Both teams](../../game/verification/arda-worlds/foilmark/checks/README.md) reach the rooms, cover and ramps. All 24 revision hashes changed through the shared assembly code. Only this cabinet and one current picture look different.
- SALT-A2-GAP completed privately. For each planning order [725 controls and 1,005 fine starts](../../game/verification/arda-worlds/foilmark/salt/README.md) remove seven longer encounters from the controls but leave 166 closer passes in the fine run. Retain the released bot movement.
- SALT-LIVE-EMITTER isolated [eight builds between frames](../../game/verification/arda-worlds/foilmark/emitter/README.md) to long-emitter tip lookups across two full rooms. Three changes exposed both body and equipment. Physical hardware and later slots remain open.
- Environment art and QA found the Parallax snow trail can leave the 2× view. Eight [paired study views](../../game/verification/arda-worlds/foilmark/mirror/README.md) show a local inset that also fixes the overlap visible from the opposite side. The study runs in private tabs only.

## Latchmark · the canal lock and the cabinet turn

- RIME-A8-LOCK shipped. Environment art and gameplay QA compared [five placements](../../game/verification/arda-worlds/latchmark/views/README.md). Amber 8 sees 14–23 shackle pixels on narrow WebGL. [Both paths](../../game/verification/arda-worlds/latchmark/routes/README.md) retain opening times and silhouettes. All 24 maps passed the paired checks.
- SALT-A2-ORDER completed privately. Navigation ran [725 visits in each order](../../game/verification/arda-worlds/latchmark/salt/README.md). CO kept the released movement. The correction increased time below 90 cm in seven cases per order. At the same turn a [temporary file slip](../../game/verification/arda-worlds/latchmark/slip/README.md) reads best from the front.

## Chalkline · the porters’ chalk and the lock

- LIFT-C6-BANDS shipped. Environment art and gameplay QA verified the [two approaches](../../game/verification/arda-worlds/chalkline/lamp/README.md), [224 nearby hits](../../game/verification/arda-worlds/chalkline/routes.json) and [active signal and routes](../../game/verification/arda-worlds/chalkline/checks/README.md). Only the lamp and its Signal relay atlas photo changed. Six strong pixels on the distant A1 frame still limit readability.
- SALT-A1-TRAFFIC completed in [private trials](../../game/verification/arda-worlds/chalkline/salt/README.md). Navigation replayed 5,608 entry controls, 1,736 restored orders and 3,097 new pairs. CO retained the original steering. The follow-up disjoint-plan check avoided all 35 delays in 725 traffic pairs but increased the count of near samples twice.

## Fairlead · clearing the loft rail

- QUAY-C5-97 shipped. [76,800 visits](../../game/verification/arda-worlds/fairlead/sweep/README.md) cleared 520 contacts at 97 ms and 336 at 95 and 96 ms. Plans, arrival times, the 20,839 ms control and 52 earlier recoveries hold. The 72 existing late visits relative to Eyelet remain.
- SALT-A1-SIDE completed in [private replays](../../game/verification/arda-worlds/fairlead/salt/README.md). The lateral input avoided a second contact in all 1,736 altered visits. The first contact at step 47 remains. The released input and 5,608 original controls are unchanged.
- LIFT-C6-GLARE completed in [isolated views](../../game/verification/arda-worlds/fairlead/lift/paint/README.md). The two chalk rails improve on posts alone in all 30 comparisons, with little contrast at long range. The player still uses the Glasswing lamp.

## Undertow · the sail loft turn and the return to shelf 19

**SALT-A1-RESTORE completed in private.** Navigation and QA [replayed the second turn](../../game/verification/arda-worlds/undertow/routes/README.md) with the current builds. The 100 ms sweep failed at step 103 before the 60 Hz shelf contact. The 20 Hz recovery stayed clear. Across 4,032 paired runs, releasing input once removed 144 contacts and countering drift removed 228. On 5,608 current-entry schedules those counts were 100 and 104. The 640 original schedules appear in both studies. The published controller keeps its original shelf entry and deadlines.

**QUAY-C5-CYCLE delivered.** The [C5 comparison](../../game/verification/arda-worlds/undertow/quay/README.md) traces all 124 delays back to the choice to brake or keep rolling. The steering limit now keeps the slow approach within 375 mm of the turn. Of the 124 visits, 52 recover a full cycle and 72 retain their earlier times. The two wider grids improve 692 and 48 visits without adding any wall contacts or late arrivals. Both teams retain their entrances, cover and sight lines in the [24-world comparison](../../game/verification/arda-worlds/undertow/regression/README.md). The [Armenian viewer](../../game/verification/arda-worlds/undertow/index.html) separates the release from the private shelf tests.

**QUAY-C5-97 started.** Navigation recorded [four boundary traces](../../game/verification/arda-worlds/undertow/boundary.json) on the released assembly. In phase 2, reference 198, the 37 and 64 ms controls clear the rail. At 38 and 63 ms the following 100 ms step at 209 hits wall 40 while targeting cell 75. Start by comparing approach speed at 208 and projected stopping position against the actual motion on both axes.

## Glasswing · the clinic lamp at Cerulean Lift

**LIFT-GLASS-READ delivered.** The porters' second blue upright marks the edge of the lamp for both teams at step 130. [Compare the two approaches](../../game/verification/arda-worlds/glasswing/index.html) at steps 126 and 130. The 16 mm addition holds across 488 camera samples. The [six variants](../../game/verification/arda-worlds/glasswing/lamp/README.md) show why the northern pane remains open. At step 341 one variant hid a third of a small target.

The [route replay](../../game/verification/arda-worlds/glasswing/routes/README.md) retains 94,668 clear lines and marks eight more of the 2,376 already blocked crossings. All 224 nearby successful shots keep their recipients. The [world checks](../../game/verification/arda-worlds/glasswing/checks/README.md) retain both teams' cover access, 22 walks and the existing six pursuit contacts outside the sector. The atlas replaces only the current Signal relay photograph. Both player ports passed the [portable check](../../game/verification/arda-worlds/glasswing/README.md#starting-elsewhere).

**SALT-A1-RESTORE started in review.** On the [rejected west return](../../game/verification/arda-worlds/leafpress/routes/README.md#why-a-clear-sweep-still-fails) at 60 Hz and 1,300/1,350 ms, step 103 starts 11.03 mm above Z 4.8. A preliminary 100 ms projection at the current requested direction puts the sweep to (24, 4.8) about 1.57 mm below clearance at X 21.175. Test that prediction in the replay. The 20 Hz comparison already starts step 35 below Z 4.8 but aims at (20.8, 4.8375) and recovers. Check the whole sweep, since height relative to that line alone would give a false alarm.

## Keelson · the workshop ramp at Spindle Quay

Completed QUAY-C5-WALL40 on December 20. [Compare the rail from both sides](../../game/verification/arda-worlds/keelson/index.html). The inside wall could be reached while cruising after slowing. The bot now reduces its request early enough to clear the rail. The two former contact cases finish at 20,799 and 21,096 ms. The original 20,839 ms arrival and both stair clearances hold.

[All 25,600 eastern visits](../../game/verification/arda-worlds/keelson/sweep/README.md) matched. The 8,640 probes cleared all 20 contacts. A separate 25,600 probes, including 1,920 shared records, cleared 244 contacts and improved 444 arrivals. The 124 older delays against Eyelet remain. [Both teams](../../game/verification/arda-worlds/keelson/checks/README.md) retained their routes, cover, visibility, guides and audio choices across the 24 worlds.

Started LIFT-GLASS-READ. [The glass comparison](../../game/verification/arda-worlds/keelson/README.md#cerulean-lift--choosing-the-next-view) groups all 1,158 unmarked crossings. The lamp is first from both sides in 1,094. C7/A2 step 126 already hits the south upright. Step 130 gives a nearby unmarked line. Moving figures and any art change remain open.

## Fallboard · Frostwheel market turn and Cerulean Lift lamp

Completed FROSTWHEEL-A2-100 on December 20. [Compare 16 photo pairs and 182 steps](../../game/verification/arda-worlds/fallboard/index.html). The old 5 ms gap to Typebar came from a late turn and a final update inside the arrival circle. Amber 2 now starts the last leg 139 ms earlier than Windlass, takes 34 ms longer on that stretch and finishes at 10,877 ms. [No visits slowed](../../game/verification/arda-worlds/fallboard/sweep/README.md) among 25,344 paired trials. The 60 Hz steering calculation rose from 80.718 to 82.004 µs per visit.

[All 24 worlds](../../game/verification/arda-worlds/fallboard/checks/README.md) retained both teams’ routes, cover, lighting, target visibility, 22 walks and independent audio settings. The 20 Spindle Quay contacts in special tests remain for QUAY-C5-WALL40.

Completed LIFT-RETURN-COST on December 20. The [three camera tests](../../game/verification/arda-worlds/fallboard/lamp/README.md) found no repeatable timing penalty from the 12 triangles. Keep the 8 mm strip. WebGL and Canvas matched all 61 samples each. Of 82 historic crossings, 76 depend on this strip alone and six also cross the south rail.

## Windlass · approach to the eastern stairs

Completed QUAY-C5-APPROACH on December 20. [Compare 16 photo pairs and 221 steps](../../game/verification/arda-worlds/windlass/index.html). At step 204 C5 stays in motion while the projected stop clears the inside edge. A separate pace adjustment protects the stair turn. [Twelve crossings](../../game/verification/arda-worlds/windlass/traces/comparison.json) show the full 345 ms gain before the stairs. C5 arrived without contact in 20,839 ms, 195 ms behind the earlier run with two contacts.

[The timing study](../../game/verification/arda-worlds/windlass/sweep/README.md) preserved all 25,600 main arrivals with 40 earlier. In 8,640 separate probes, 76 of 96 contacts cleared and 124 schedules took one cycle longer. Steering cost increased slightly. [All-world checks](../../game/verification/arda-worlds/windlass/checks/README.md) retained 31,708 earlier test records, 2,310 moving target comparisons and independent audio choices.

## Eyelet · Spindle Quay market signs

Completed QUAY-PRINT-COST on December 20. Rendering removed the hidden centre from nine rear layers on three signs. [Inspect the layers and photographs](../../game/verification/arda-worlds/eyelet/index.html). [Measured boat completion](../../game/verification/arda-worlds/eyelet/cost/README.md) improved in 84 of 96 blocks against the control mean, with a 4.5 ms median versus 5.0 and 5.1 ms on this device.

[QA](../../game/verification/arda-worlds/eyelet/checks/README.md) confirmed all 24 layouts, both loft approaches, 160 fixed bot visits, 2,310 moving target comparisons and saved audio settings. All 38 pairs in the [photo archive](../../game/verification/arda-worlds/eyelet/views/README.md) matched. The [C5 replay](../../game/verification/arda-worlds/eyelet/approach.json) sets the starting point for the next investigation.

## Runout · Frostwheel final approach

Completed FROSTWHEEL-A2-94 on December 20. [Compare the frames](../../game/verification/arda-worlds/runout/index.html) and [replay the routes](../../game/verification/arda-worlds/runout/README.md). Releasing input before the last long step puts Amber 2 inside the 75 mm circle on the first pass. The 94/60 arrival improved from 11,244 to 10,993 ms, 206 ms ahead of Typebar. The 99/54 arrival remains 11,169 ms.

- [Two headings](../../game/verification/arda-worlds/runout/sweep/README.md) produced 440 faster finishes and no delays across 25,344 visits against Tiller. Every Cyan 2 record matched. CPU steering at 60 Hz rose by 1.583 µs per visit.
- [The 24-sector checks](../../game/verification/arda-worlds/runout/checks/README.md) retain player access, cover, first encounters, 22 walks and 98 saved states. An additional 688 eastern loft visits and 16 Ink Junction visits finished earlier. The C5 stair reference remains 21,184 ms. Both local ports passed the four-stop Frostwheel replay.

## Tiller · Spindle Quay eastern stairs

**QUAY-EXIT-TIME · shipped.** PM 06 coordinated navigation, visual QA and performance QA through the CTO. At [step 429](../../game/verification/arda-worlds/tiller/index.html), Cyan 5 moves through the turn at 1.213 m/s. Arrival is 105 ms sooner. All 5,052 previously clear times and the planned cells match. On [25,600 eastern approaches](../../game/verification/arda-worlds/tiller/traces/clocks.json) 208 finish sooner and none finish later or touch a wall. Eastern steering under the 90 ms schedule costs 2.08 µs more per visit. [All sectors](../../game/verification/arda-worlds/tiller/checks/README.md) passed the controls.

**FROSTWHEEL-A2-94 · reproduced.** [Two native recordings](../../game/verification/arda-worlds/tiller/README.md#next-return) locate the delay at the last straight. The first steering difference is step 96. A2 selects the last leg at 162 instead of 164 and then crosses the 75 mm finish between samples. The 94/60 clock still takes 45 ms longer than Typebar.

## Starboard · Spindle Quay market ramp

**QUAY-SILHOUETTE · shipped.** Environment art lowered the top of the twin-sail windbreak by 55 mm. Rendering QA compared [17 positions at both zooms](../../game/verification/arda-worlds/starboard/index.html#motion). Fourteen previously reduced open silhouettes gain area at 1× in WebGL, twelve in Canvas. All 112 open targets survive. The 24 successful room shots retain their masks. The [1 mm grid](../../game/verification/arda-worlds/starboard/routes/README.md) preserves all 120,456 stops and 2,368 openings. On eight blocked reverse views a small part of the head is now visible. Both teams still reach both workshops.

**QUAY-CANVAS-CADENCE · measured.** Rendering and performance QA replayed the [threshold and stairs](../../game/verification/arda-worlds/starboard/README.md#small-canvas-playback) on one visible page at a time with a fresh copy of the earlier player. Recorded 1,296 calls and waits. The longest callback gap was 36.6 ms. The earlier 200 ms pause did not recur. Keep the data for a live recurrence. No renderer change.

## Filigree · Cerulean Lift clinic lamp

**LIFT-SOUTH-UPRIGHT · shipped.** PM 06 and Gameplay QA tested eight widths. The [14 mm upright](../../game/verification/arda-worlds/filigree/index.html) marks 44 more existing obstructions, including C5/A8 at 199 and 211–226 on both assignments. The [native replay](../../game/verification/arda-worlds/filigree/routes/README.md) preserves the three ties, 94,668 clear segments and 3,768 successful shots. The [moving target checks](../../game/verification/arda-worlds/filigree/lamp/README.md) keep the 72 previous successful shots and 152 additional ones visible. The south side, passage and clinic wall show the upright at all 61 positions in each renderer. The centre post hides it from the water. All 11 signal instants and [both teams’ routes](../../game/verification/arda-worlds/filigree/checks/README.md) match. Signal relay is the only refreshed atlas plate.

## Spoke · Frostwheel market stairs

**FROSTWHEEL-A2-INTERVAL · shipped.** PM 06 and Gameplay QA checked the approach from both sides. A2 used to abandon its return to the centre line after passing the exit. The [paired photos](../../game/verification/arda-worlds/spoke/index.html) first differ at step 160. A2 turns 178 ms earlier and finishes 102 ms earlier on the 99/54 clock. The [movement comparison](../../game/verification/arda-worlds/spoke/traces/README.md) preserves C2's 632 ms gain on the original clock and all 4,736 main records. The [larger replay](../../game/verification/arda-worlds/spoke/intervals/comparison.json) includes the original 2,992 variations. Of 25,344 trips, 106 finished earlier, none later than Caprail. Both teams passed the [24-world controls](../../game/verification/arda-worlds/spoke/checks/README.md).

## Caprail · Spindle Quay stair landing

**EAST-LOFT-INTERVAL · shipped.** PM 06 and Gameplay QA checked both teams at the eastern workshop. [Compare C4 and A2](../../game/verification/arda-worlds/caprail/index.html) after shortening a single approach step or extending every 71 ms step to 90 ms. The bots now brake before residual motion can carry them into the wall. All [906 contacts in 3,456 variations](../../game/verification/arda-worlds/caprail/traces/README.md#variations) cleared, with 276 finishes up to 335 ms later. The 2,048 main visits, 160 fixed loft paths, 3,072 races and [24-world controls](../../game/verification/arda-worlds/caprail/checks/README.md) matched. An expanded test at every seat also caught 18 contacts at the low wall. [All 8,192 visits](../../game/verification/arda-worlds/caprail/sweep/comparison.json) now clear the route. C5's longer approach remains open below.

## Sailframe · timing the workshop doorway

**QUAY-CANVAS-FRAMES · shipped.** PM 06 coordinated the rendering change through the CTO. QA checked [both teams and all 24 worlds](../../game/verification/arda-worlds/sailframe/checks/README.md). Reuse ray lengths and orientation vectors during camera movement. [The matched draws](../../game/verification/arda-worlds/sailframe/README.md#what-improved) saved a median 1.05 ms at 800 × 450 and 0.50 ms at 360 × 204. All [28 photo pairs and 67 moving frames](../../game/verification/arda-worlds/sailframe/index.html) agree. The smaller player took longer at two cameras even though the isolated passes were quicker. The earlier 200 ms pauses did not recur in either publication. Preserve that distinction in follow-up work.

## Freewheel · the market stairs

**FROSTWHEEL-C2-BURST · shipped.** The first useful crossing is at step 151. The [paired viewer](../../game/verification/arda-worlds/freewheel/index.html) shows C2 advance immediately at 152, then reach the later turns at 213 and 239. C2 saved 632 ms and A2 saved 271 ms. All [4,736 main visits](../../game/verification/arda-worlds/freewheel/traces/README.md) retained their plans. The additional 2,992 trials removed 42 floor and footing failures with 32 later finishes. The [24-world controls](../../game/verification/arda-worlds/freewheel/checks/README.md) preserved 2,368 fixed visits, 384 pursuits, 3,072 races and both teams’ visibility decisions.

## Typebar · the east edge of the press

**INK-DECK-EDGE · shipped.** PM 06 coordinated navigation, rendering and both-team gameplay checks. [Six paired cameras](../../game/verification/arda-worlds/typebar/index.html) show A5 skirting the press with 6.82 mm clearance at step 65 and reaching the deck at step 365. The [1,184 native visits and 444 offset controls](../../game/verification/arda-worlds/typebar/traces/README.md) retained their cell plans and times. [All 2,368 fixed visits](../../game/verification/arda-worlds/typebar/checks/README.md) now finish without wall contact. The one affected pursuit retains its 13 plans, first sight at step 215 and finish at step 623. Keep the six pre-existing pursuit contacts separate from the fixed visits.

## Drydock · weather at the Quay

**QUAY-INDOOR-RAIN · shipped.** PM 06 coordinated environment art, visibility and gameplay QA. [A2 at step 306](../../game/verification/arda-worlds/drydock/index.html) now shows the stair room without a rain overlay. All seven doors and the open upper window retain rain looking outside. Across [1,352 comparisons](../../game/verification/arda-worlds/drydock/rain/README.md) the crosshair stayed clear. [Both teams](../../game/verification/arda-worlds/drydock/checks/README.md) retained their routes, cover and sight lines. A conservative mask can leave a narrow dry area near a shoulder. Recheck this if the avatar models or the interior trim change.

## Icebound · the workshop ramp

**FROSTWHEEL-TANGENT · shipped.** PM 06 coordinated navigation, rendering and gameplay QA. The [studio, parlour, kitchen and two opposing starts](../../game/verification/arda-worlds/icebound/index.html) show why the 26 contact events represented 1,959 clipped steps at 60 Hz. [Replays](../../game/verification/arda-worlds/icebound/traces/README.md) preserved 4,736 cell plans with zero floor or wall corrections. Affected 60 Hz arrivals took 1–3 more ticks. The [24-world comparison](../../game/verification/arda-worlds/icebound/checks/README.md) matched all 384 pursuits, 3,072 races and 600 visibility windows, with the first exposure up to two ticks later. Run `python game/qa/icebound_smoke.py` after pulling.

## Breakwater · stair divider

**EAST-LOFT-BURST · shipped.** PM 06 coordinated navigation, rendering and gameplay QA. The [loft comparison](../../game/verification/arda-worlds/breakwater/index.html) pairs the two teams at the old impacts. The original 128 contacts at walls 26 and 22 are gone across 2,048 irregular visits. All finish times and cell plans match. The [independent interval tests](../../game/verification/arda-worlds/breakwater/traces/README.md) still have 906 contacts across 532 of 3,456 visits. The [24-world checks](../../game/verification/arda-worlds/breakwater/checks/README.md) reproduce all fixed visits, pursuits and opening races. Run `python game/qa/breakwater_smoke.py` after pulling.

## Bluewake · clinic lamp

**LIFT-SOUTH-RETURN · shipped.** PM 06 coordinated rendering, navigation and gameplay QA. The porters’ lower enamel tie now marks [46 more blocked lines](../../game/verification/arda-worlds/bluewake/routes/README.md) in Cerulean Lift. The 5 and 6 mm candidates disappeared intermittently on small Canvas screens. The 12 mm tie stays visible across [both approaches](../../game/verification/arda-worlds/bluewake/index.html#motion). The 72 nearby hits still land, with some [smaller target silhouettes](../../game/verification/arda-worlds/bluewake/lamp/README.md). Both teams keep their routes. The clinic signal and the atlas photos match. [Test notes and replay](../../game/verification/arda-worlds/bluewake/README.md).

## Keelturn · two turns at the east house

**EAST-LOFT-TURN · shipped.** PM 06 coordinated navigation, rendering and QA through the CTO. The [paired runs](../../game/verification/arda-worlds/keelturn/index.html) show both approaches. East contacts dropped from 29 to zero at each of five rates with all 16 arrivals on the original plan. The western workshop retained its clean routes. [Paired checks](../../game/verification/arda-worlds/keelturn/checks/README.md) found 19 changed visits and one changed pursuit, all with fewer contacts. All 24 worlds, both player ports and both Harbour walk inputs passed. Recheck a fresh game with `python game/qa/keelturn_smoke.py`.

## Tideguard · painted windbreaks

**QUAY-RAIL · shipped.** PM 06 coordinated the city artist, navigation and QA through the CTO. The [quay and market](../../game/verification/arda-worlds/tideguard/index.html) gained painted guards. A tide scale marks the lane sill. Two exposed post ends were trimmed to the edge of the ramp. [Replay](../../game/verification/arda-worlds/tideguard/routes/README.md) confirms 1,022 newly represented stops and no intersections on 2,368 open probes. [Three display modes](../../game/verification/arda-worlds/tideguard/sight/README.md) retained the 112 open views and 368 moving masks. The [handoff](../../game/verification/arda-worlds/tideguard/README.md) includes both team routes, frame timing, preserved settings, clean startup and the live walk.

## Sailcloth · the sailmakers’ decoy

**QUAY-TWIN-SAIL · shipped.** City art and rendering put the water crew’s twin sails on the fitted repair, the brass plate and pattern. [Both entries](../../game/verification/arda-worlds/sailcloth/index.html) show the same story from different directions. The market rail now marks the turn. All 2,208 moving and 48 fixed rival masks match. QA confirmed all 224 two-way visits and both Harbour walks.

**COALCLAY-RETURN-COST · measured.** [Private paired captures](../../game/verification/arda-worlds/sailcloth/kiln.json) isolate the wall, the firebox, both together and an identical-build control. All nine panels, 100 shaft readings and 20 current pictures including the cold and fired views match Quillfire. Keep the published geometry. The control varied enough to warrant another hardware run before any optimization.

## Northreed · returning from the quay

**LIFT-NORTH-TIE · shipped.** Environment and rendering tested the 4 mm bar in a separate build. QA found three complete dropouts at 360 × 204. An 8 mm bar kept the same 82 newly marked paths across both assignments, retained all 94,668 open lines and remained visible through the [entire measured approach](../../game/verification/arda-worlds/northreed/index.html#motion). The night signal, all 144 atlas pictures, eight earlier south crossings and A3 interception order match. The [route report](../../game/verification/arda-worlds/northreed/routes/README.md) still counts 1,248 unmarked stops.

**ROSE-GLIMPSE · desktop measurement complete.** Gameplay QA compared [two viewing directions](../../game/verification/arda-worlds/northreed/glimpse/README.md) at both corners in four stance pairs. The moving observer sees three outfits and two held items. The opposite view compares the sampled remote player with the exact room position at the same gait phase. First pixels and higher contrast frames are reported separately. Actual recognition and the original 24 hit discrepancies remain open.

## Bluewire · Cerulean Lift and Rosevault

**LIFT-SOUTH-TIE · shipped.** Environment, rendering and QA compared the [south lamp frame](../../game/verification/arda-worlds/bluewire/index.html) in the two packages. Both assignments gain four marks. All 94,668 open paths, the A3 intercept and the night signal survive. There are still 1,330 blocked samples missing a visible lamp surface. The [four millimetre test](../../game/verification/arda-worlds/bluewire/lamp/trial/README.md) on the return side is separate from this release.

**ROSE-OBLIQUE · investigation complete.** Gameplay QA verified [both corners](../../game/verification/arda-worlds/bluewire/oblique/README.md). All 24 empty silhouettes result from the exposed target radius. The issue remains reproducible. No changes to damage, collision, body scale, walls or targeting. Check the moving pose and actual first exposure next.

## Gillmark · Coil Market

**COIL-POST-FIT** completed by Environment, Navigation and QA. The [paired builds](../../game/verification/arda-worlds/gillmark/routes/README.md) retain the 2.04 m opening and the 310 mm counter recess. All 11,564 hits clear the painted geometry. Both teams keep the original 1,312 bot legs. The [new gate cloth](../../game/verification/arda-worlds/gillmark/index.html) carries a carp with a key and the interrupted scanner. The [kitchen shoulder](../../game/verification/arda-worlds/gillmark/checks/README.md) remains visible on all 38 accepted headings.

**LIFT-LANTERN-GAPS** tested by Rendering and QA. [Three private variants](../../game/verification/arda-worlds/gillmark/lamp/README.md) mark C8/A6 through ticks 30, 31 and 33. The south tie covers two additional contacts and preserves all 94,668 open lines, the night signal and the small A3 silhouette. Only the separate trial uses it.

## Skythread · Rosevault

**ROSE-SEAM** completed by Rendering, Environment and QA. The [new valley](../../game/verification/arda-worlds/skythread/index.html) crosses the former join at the clock. [Both adapters](../../game/verification/arda-worlds/skythread/edges/README.md) show complete coverage in portrait and landscape while turning. The canvas paths agree when bitmap creation is unavailable or fails. [The station route](../../game/verification/arda-worlds/skythread/routes/README.md) retains 800 bot arrivals, 112 open and sheltered lines, and the 30.90 m loop through the two gates.

**COIL-RETURN-OVERLAP** investigated by Navigation and QA. A 1.5 mm extension on one post explains all 30 return angles. In the [isolated fit](../../game/verification/arda-worlds/skythread/routes/return.html) the wood stops at the wall and all 11,564 successful shots clear the art. At 15 of the 30 headings, level eye and sloping shot rays end at different heights. Keep these separate when checking the fit.

## Reedtip · Coil Market

**COIL-KITCHEN-TANGENT** completed by Environment and QA. The [reed inlay and two pairs of brass bands](../../game/verification/arda-worlds/reedtip/index.html) expose the courier in all 38 sampled doorway views. [All 324 original readings](../../game/verification/arda-worlds/reedtip/tangent.json) now include body pixels. All 430 accepted moving samples show a target in both renderers. [The survey](../../game/verification/arda-worlds/reedtip/routes/README.md) explains why the bare mitre and short tabs were rejected. Keep the full-width bands.

**COIL-A8-OVERTAKE** completed by Navigation. In the [paired room replay](../../game/verification/arda-worlds/reedtip/routes/README.md#interception), the first transfer from A1 to A8 is at 750 ms in both directions at 20 Hz. A8 braking prevents it through 900 ms. The refined 60 Hz samples put the transition a single update apart. Keep the current selection rule.

## Fanlight · Cerulean Lift

**LIFT-LANTERN-PROFILE** completed by Environment and QA. [See the market turn, two signals and moving players](../../game/verification/arda-worlds/fanlight/index.html). The open ironwork crosses 461 more of the 2,376 blocked body lines. Another 1,338 still cross the empty spaces in the frame. All 94,668 clear lines and every previously visible target survived. The [stair, delivery and night tram checks](../../game/verification/arda-worlds/fanlight/checks/README.md) matched both builds. One current atlas photograph changed.

**COIL-C8-INTERCEPT** completed by Navigation. [With A1 absent](../../game/verification/arda-worlds/fanlight/routes/README.md), 72 left-step headings reach A8 at 550 ms. With A1 stationary, zero reach A8. When A1 moves aside, 43 reach A8 and the centre still goes to A1. Keep the existing collision and recipient rules.

## Quillfire · Coalclay

**COALCLAY-RETURN-SHAFT** completed by Environment and QA. [Inspect the nine ceramic reliefs and the three quills](../../game/verification/arda-worlds/quillfire/index.html). The third rib now covers 27 visible pixels at 1× on Canvas at the return. All 240 [kiln comparisons](../../game/verification/arda-worlds/quillfire/edges/README.md) improved. The old jar, handoffs, three saved postcards, both approaches and 1,392 local actor masks passed [paired checks](../../game/verification/arda-worlds/quillfire/checks/README.md).

**COIL-C8-SIDESTEP** completed by Navigation. At 550 ms on the left step, 72 geometric headings reached A8 and zero selected A8. The centre hit A1. Swapping banks reproduced the outcome. Retain the published cover. [Replays and return lines](../../game/verification/arda-worlds/quillfire/routes/README.md).

## Pinwing · Coil Market

**COIL-DOOR-MOTION** completed by Rendering and QA. [Compare both turns](../../game/verification/arda-worlds/pinwing/index.html). The same server rules accept all 38 doorway shots. Both renderers show the runner at 36, with the dressed body crossing 26 extended rays. The [kitchen crouch](../../game/verification/arda-worlds/pinwing/motion/README.md) remains hidden at two original positions. The 400 straight and 108 east-gap hits, 31 cm opening, weapon and hand masks survived. [All 24 maps](../../game/verification/arda-worlds/pinwing/checks/README.md) and the market round trip passed.

**COIL-OPENING-DEPTH** completed by Navigation and Balance. The [35 private layouts](../../game/verification/arda-worlds/pinwing/routes/README.md) preserve the measured paths. Even the full faces cannot intercept the outer rays. Leave both blocks in their published positions. Check the step at C8 separately.

## Inkflight · Coil Market

[Follow the five proofs and the river](../../game/verification/arda-worlds/inkflight/index.html) in the printing shop opposite the indigo curtains. Both teams can cross the workshop from either door and return past the press. The west-to-east route, crouched clearance, sightlines and street exits remain intact. The comparison includes the desktop and narrow galleries, the two renderers, both heights and both magnifications.

[Results](../../game/verification/arda-worlds/inkflight/README.md) close COIL-FRAME-DEVICE on the available Intel UHD 770 and COIL-OPENING-TURNS in the isolated harness. Keep the published counter and opening layout. A second device remains untested. Investigate the old doorway discrepancy before any gameplay proposal.

## Leafpress · Rosevault and Salt Archive

[Turn through 24 directions at the station clock](../../game/verification/arda-worlds/leafpress/index.html) and revisit the route to the workshop. Both heights, the actor masks and the station views agree. The panorama now has a single prepared source for repeated drawing. At the archive the two pinned prints cover the backing sheets early in the draw. No physical path, audio setting or objective changed.

[Results](../../game/verification/arda-worlds/leafpress/README.md) cover ROSE-READBACK, SALT-PRINT-COST and SALT-A1-ANCHOR. The first two yielded rendering changes. The navigation trial stays outside the player build. A clear first step alone did not prevent a later collision.

## Nightferry · Salt Archive

[Follow the folded page](../../game/verification/arda-worlds/nightferry/index.html) from the human boat to the fox and ledger. Check the pinned corners at both heights and turn past the original keeper. The new prints occupy the two long faces of shelf 20. Both atlas pictures use their previous viewpoints. The two sides still pass the same shots, cover and patrols.

[Results](../../game/verification/arda-worlds/nightferry/README.md) close WICKFLASH-FRAME, SALT-LANTERN-COST and SALT-A1-EXIT. Keep the full lamps and the released planner. The next checks separate synchronous image reads from frame pacing and test the first cell of the return.

## Wickflash · Salt Archive and Rosevault

**SALT-FIRST-FEEDBACK** completed. The rifle and scope now share one central confirmation. The [comparison](../../game/verification/arda-worlds/wickflash/index.html) includes the occupied shelf, both pottery openings and two additional moving crossings. All 24 miss images match. In 56 hit pairs only the central 34 × 34 pixels differ. [Shot results](../../game/verification/arda-worlds/wickflash/routes/README.md) and audio calls match. The existing hit radius still permits a contact before an opponent is visible.

**SALT-A1-STALE-GOAL** concluded with three isolated variants. Delaying a correction and excluding replacement plans recovered the early reversals. The longer run still delayed 336 of 640 cases and increased contacts in 252. Retain the released controller. [Late controls](../../game/verification/arda-worlds/wickflash/routes/comparison.json) anchor the next diagnostic.

## Larkstamp · Rosevault

**ROSE-CORNER-ANIMATION** completed. From the station, follow the clockmaker’s bird through the jar gate and past the workshop shelf. The [gallery](../../game/verification/arda-worlds/larkstamp/index.html) compares both directions, stances and zooms. At both corners the moving arm appears on step 3 in the standing test. The stationary target’s arm appears on step 4, or step 5 at the shelf in Canvas. At the initial pose the offset ray still hits while the body is hidden. Both teams kept the station walk and the [extra loop](../../game/verification/arda-worlds/larkstamp/routes/README.md). All 16 bot seats completed their 1,088 orders without touching a wall.

**SALT-A1-RETARGET** completed as an isolated test. Ten of 288 paired traces changed. All arrivals completed, yet the 20 Hz room with changing orders reversed its winner. Retain the released controller. See the [retarget record](../../game/verification/arda-worlds/larkstamp/routes/retarget.json) and the [cross-world checks](../../game/verification/arda-worlds/larkstamp/checks/README.md).

## Threadwell · Salt Archive

**SALT-FIRST-RECIPIENT** established why A2 can strike C2 while aiming at C5. [The lantern panels](../../game/verification/arda-worlds/threadwell/index.html) mark the corner and the keeper's route. They retain the cover silhouette. The 45 cm radius still accepts an offset shot at ticks 12–14 while the stationary Fitter body is out of view. [The two directions and stance controls](../../game/verification/arda-worlds/threadwell/edges/README.md) separate shadow, equipment and body. [All 24 worlds](../../game/verification/arda-worlds/threadwell/checks/README.md) passed.

**SALT-A1-TURN** produced [a test correction](../../game/verification/arda-worlds/threadwell/routes/README.md) with no retry at shelf 19. The first leg took 510 ticks instead of 606. Only the final variant preserved every global visit, pursuit and race. **COIL-FRAME-COST** tested [seven hidden faces](../../game/verification/arda-worlds/threadwell/README.md#coil-market). Both experiments remain in QA.

## Springseal · Salt Archive

**SALT-LIVE** captured [1,247 frames](../../game/verification/arda-worlds/springseal/cold.json) in two fresh practice rooms. Seven later rigs were built between render calls. First submission and the first visible pixel can be several frames apart.

**SALT-SHELF-18** is complete. [The fox and well](../../game/verification/arda-worlds/springseal/index.html) guide the turn from Paper drawer toward Dish reader. Both teams walked around the east end in either stance. All 16 bots finished 256 assigned legs. The [six one-tick windows](../../game/verification/arda-worlds/springseal/routes/README.md) and both patrols stayed intact. The [24-world checks](../../game/verification/arda-worlds/springseal/checks/README.md) cover the existing walks, story, postcard exports, silence on entry and saved sound preferences.

Holding input, releasing and freezing reopen the route between A2 and C5 on ticks 268, 313 and 314 respectively. All 2,668 [actor measurements](../../game/verification/arda-worlds/springseal/edges/README.md) per version agree. The occupied room also shows an earlier hit on C2 near shelf 20.

## Gatefoil · Coil Market counter and exit sign

[Compare the stall and gate](../../game/verification/arda-worlds/gatefoil/index.html) at both zooms. Follow the paper boat under the blue eye. The old sign and battens projected across the eastern opening. [The new fit](../../game/verification/arda-worlds/gatefoil/checks/README.md) removes all 46 early intersections without changing the 460,416 sampled stationary outcomes. Eight of ten [matched angle pairs](../../game/verification/arda-worlds/gatefoil/edges/README.md) gain visible pixels on both renderers. In Rosevault the 32-pixel reference for a visible patch is first met at four steps at the north gate and four or five by the shelf. The offset shot is already accepted before taking a step.

[Sixteen cover layouts](../../game/verification/arda-worlds/gatefoil/routes/README.md) show why one recorded heading cannot establish safe starts. A 349 mm trial plate preserves all 48 paths but leaves nine exposed directions. Keep these changes out of the player package. [The screen profile](../../game/verification/arda-worlds/gatefoil/README.md) points to the existing shutter frame for a cheaper rendering trial.

## Nutfall · Rosevault clockmaker and pottery gates

[Compare the four openings](../../game/verification/arda-worlds/nutfall/index.html) from both sides of the workshop and the pottery courtyard. Follow the brass bird plan to the matching wheels on the west frame. Press the previous version button to see how far the old timber projected across the opening. [The magnifier](../../game/verification/arda-worlds/nutfall/edges/README.md) distinguishes the west-only trial from the shipped fit. Together the four edges recover body visibility at 96 of 120 sampled angles and two additional sidestep poses. At two wall corners, the rival remains entirely hidden during 24 successful static shots.

[Movement](../../game/verification/arda-worlds/nutfall/routes/README.md) matches across both teams, both stances, six bird routes and 800 bot goals. [Combat checks](../../game/verification/arda-worlds/nutfall/checks/README.md) retain the same recipients on 470,880 stationary Rosevault tests. The Coil Market trials leave spawn protection open. The 38 previously hidden hits there miss the posed model while reaching its damage radius.

## Shutterfin · Coil Market kitchen

Closed COIL-COUNTER-RAIL, COIL-SPAWN-ANGLES and the ROSE-WALNUT experiment. [The comparison](../../game/verification/arda-worlds/shutterfin/index.html) shows the painted protector, original tableware and 24 paired counter views. [Route checks](../../game/verification/arda-worlds/shutterfin/routes/README.md) retain 512 original and 320 booth goals. A separate test confirms the pocket behind the counter has no entrance. [The ten opening directions](../../game/verification/arda-worlds/shutterfin/routes/comparison.json) can strip armour at round start. The [Rosevault trial](../../game/verification/arda-worlds/shutterfin/edges/README.md) restores 36 of 120 hidden contacts on both renderers. Production work on that door and target-device profiling remain open.

## Next in line

| Ticket | Owner | Player experience and acceptance |
|---|---|---|
| RELEASE-P0 | CO · QA | Follow [the plan](release-dec24.md). [Isolated Ranked recovery](../../game/verification/arda-worlds/carryover/README.md) passed. [Lobby and room returns](../../game/verification/arda-worlds/frontdoor/README.md) passed all five modes with keyboard and emulated touch. [17 first-person models](../../game/verification/arda-worlds/gunmetal/README.md) passed the Tokyo rack and Yerevan scope checks. Third-person checks covered 2,520 switch returns across 21 slots. [Near-wall replay](../../game/verification/arda-worlds/threshold/README.md) passed on 24 maps. Physical phones remain open. [Coalclay route timing](../../game/verification/arda-worlds/threshold/coalclay.json) confirmed that the median cyan path takes 0.70 s longer at 60 Hz. [128 active openings and 32 seat rotations](../../game/verification/arda-worlds/crossing/index.html) confirmed amber reached the third and fifth ranks earlier in the delayed-fire control. Rotated 5v5 wins split 16–16, with amber first damage in all 32 trials. Keep geometry and spawn order. [Sightline](../../game/verification/arda-worlds/sightline/README.md) repeated 1,120 cases on each build. The pottery wall caught the second moving shot in the scripted push. A 100 ms reaction gave 26 ties in 32 trials. All 560 physical pairs matched after swapping colors. [Shoulder](../../game/verification/arda-worlds/shoulder/index.html) verified muzzle alignment and corrected two support arm poses. [Handback](../../game/verification/arda-worlds/handback/README.md) fixed the missing shot, incorrect gun cues and HTTP/2 entry. [Gauntlet](../../game/verification/arda-worlds/gauntlet/README.md) verified the HTTPS game UI and both seat returns, corrected first-person grip and removed a false reticle pulse. [Breech](../../game/verification/arda-worlds/breech/README.md) passed moving M4A4 and AK-47 swaps and all 24 maps. [Parallax](../../game/verification/arda-worlds/parallax/README.md) fixed both overlapping mouse orders and prepared rifle layers off the main thread. [Quickdraw](../../game/verification/arda-worlds/quickdraw/README.md) reduced first draw time, matched 112 reload samples and passed swaps after 160 ms incoming delay for both teams. [Turnstile](../../game/verification/arda-worlds/turnstile/README.md) fixed the local handshake test and updated both models and four selection icons. [Foyer](../../game/verification/arda-worlds/foyer/README.md) cut the median first frame time on return to 64 ms and retained 210 finishes. [Steadydraw](../../game/verification/arda-worlds/steadydraw/README.md) fixed a reload rewind under delay and clipped phone controls on return. [Deckview](../../game/verification/arda-worlds/deckview/README.md) passed five compact modes, 24 rotations and all 21 weapon selections per team. [Eyepiece](../../game/verification/arda-worlds/eyepiece/README.md) closed the AWP hint overlap, touch aiming, rotated reload, exit and rapid rack issue. [Sidestep](../../game/verification/arda-worlds/sidestep/README.md) cleared the scoped scoreboard and delivered AK-47 and M4A4 surfaces, simultaneous touch movement, sprint, jump, crouch, aim and automatic fire. [Lockback](../../game/verification/arda-worlds/lockback/README.md) verified the AUG and FAMAS models, empty and reloading states, holds, cancellations and new rounds. [Sable](../../game/verification/arda-worlds/sable/README.md) verified the MP5-SD and Desert Eagle, second-finger selection, delayed respawns and reconnects. [Hinge](../../game/verification/arda-worlds/hinge/README.md) checked Gun Game promotions, delayed round resets and repeated swipe-to-rack taps, and updated Five-SeveN and P250. [Keyslot](../../game/verification/arda-worlds/keyslot/README.md) fixed the [missing scope taps](../../game/verification/arda-worlds/hinge/scope-misses.json), second-finger drags and late actions across repeated equips. Tec-9 and UMP-45 passed the same views. [Tumbler](../../game/verification/arda-worlds/tumbler/README.md) verified concurrent reloads on return, focus changes, two-tab mute and audio settings on both teams. P90 and XM1014 passed the Gyumri comparisons. [Ratchet](../../game/verification/arda-worlds/ratchet/README.md) completed MP7 and MAC-10, automatic fire through six delayed swaps and real hidden-tab sound checks. [Anchor](../../game/verification/arda-worlds/anchor/README.md) checked return timing, tab controls, 24 maps and offline recovery on ten disposable accounts. [Beacon](../../game/verification/arda-worlds/beacon/README.md) corrected the 8v8 partial reload check, compared all peers through 36 volleys, recovered from 12 long Chrome frames and reproduced both archives byte for byte. [Remainder](../../game/verification/arda-worlds/remainder/README.md) checked all 17 firearms with both teams, 68 returns and 187 offline 3D views. [Bridle](../../game/verification/arda-worlds/bridle/index.html) verified MP5-SD and UMP-45 magazine motion across both teams, reduced motion, interruption, all 17 transfers and 68 returns. [Escapement](../../game/verification/arda-worlds/escapement/index.html) reduced first-switch preparation on four guns and traced 4,220 reload intervals. Heavy-load stalls affect the older build too. Keep physical performance QA open. [Pendulum](../../game/verification/arda-worlds/pendulum/index.html) shipped both reloads locally, cut the moving pistol buffers by 28% versus the prototype and corrected 48 clipped sprint frames. All 187 portraits and tip positions survived. [Filament](../../game/verification/arda-worlds/filament/index.html) fixed moving grain on the six weapons. Early presses, held fire and taps while strafing passed. [Selvedge sidearms](../../game/verification/arda-worlds/selvedge/sidearms/index.html) removed both sleeve cuts. All 19,206 reload samples across landing, sprint and crouch passed. [First fire and sprint recovery](../../game/verification/arda-worlds/triggerwindow/README.md) passed on all 17 firearms with a second client. The focused mouse picker stays open after a sprint. [Relay Keys](../../game/verification/arda-worlds/relaykeys/README.md) restored movement after number and wheel choices. Both teams passed keyboard navigation, held-fire release and all 21 first-person selections. [AWP sensitivity](../../game/verification/arda-worlds/lensreturn/README.md) now matches 3× for the mouse, arrows and touch. Reload, knife switches and focus recovery passed. [First-frame checks](../../game/verification/arda-worlds/coldframe/README.md) passed for 17 firearms, both teams, reduced motion, narrow screens, Gun Game promotions, quick turns and 3× respawns. [Direct entry and rejoin](../../game/verification/arda-worlds/crossfade/README.md) now cover early selection, simultaneous rotation, cached finishes and bounded memory. [Reload and scope rotation](../../game/verification/arda-worlds/pivot/README.md) preserved both clients’ shots, ammo and preferences and eliminated six repeat hand rebuilds. [First rotation](../../game/verification/arda-worlds/halfturn/README.md) passed 81 dimension pairs, 900 direct draws, 24 scoped turns and four interrupted reloads. [Room recovery](../../game/verification/arda-worlds/changeover/README.md) covers the serial package comparison, stale pages across a map revision change, sign-in, saved finishes, Ranked rollback, audio and a failed account check. The two players also returned after three consecutive failures each. [Return cancellation](../../game/verification/arda-worlds/respite/README.md) passed with delayed responses, both expired seat outcomes and a 320 px browser with storage denied. [Room entry and delayed maps](../../game/verification/arda-worlds/switchyard/README.md) passed both teams after fixing the stalled welcome. [Map retry](../../game/verification/arda-worlds/mapretry/README.md) passed the HTTP 503, mismatched revision, real page reload and Enter checks. [Exit timing](../../game/verification/arda-worlds/exitclock/README.md) matched the three-shot sample with delayed state delivery. The original timeouts did not recur. [Delayed state recovery](../../game/verification/arda-worlds/gapreset/README.md) passed all 12 cases on both teams, including stopped frames during knife sprint. [Respawns and new rounds](../../game/verification/arda-worlds/newlife/README.md) passed with held movement, fire and scope on both teams. All 17 firearms rejected stale shots and reloads. [Interrupted reloads](../../game/verification/arda-worlds/reloadcut/README.md) passed both clients and both archives. All 11 saved house previews now open in Explore. [Clean Git transfer](../../game/verification/arda-worlds/transit/README.md) passed with isolated stores, Lisbon restored and both Yerevan clients back in play. [Local launchers](../../game/verification/arda-worlds/harborseal/README.md) now isolate endpoints and registration from the hosting environment. Windows profiles passed restart and rollback. Linux simulation passed, a native Linux launch is pending. [Held Fire and room return](../../game/verification/arda-worlds/focusreturn/README.md) passed all five modes after blocking accidental button activation. [First-shot reload](../../game/verification/arda-worlds/volleydelay/README.md) passed on both teams with keyboard, mouse and touch. [Both teams with 17 weapons](../../game/verification/arda-worlds/chamberline/README.md) passed all 34 early reloads and the separate reserve, cooldown, rapid switch and 3× tests. [Moving reloads and sprint contacts](../../game/verification/arda-worlds/runningfire/README.md) passed on both teams. Fixed three inconsistent corner contacts in Yerevan and Melbourne. [Corner transitions](../../game/verification/arda-worlds/cornerrun/README.md) passed 32 local WSS rooms with the Shift release fix, plus crouch and braking. [Repeated stamps](../../game/verification/arda-worlds/tickorder/README.md) passed 24 action rooms, 96 corner rooms and two browser clients. A controlled duplicate comparison was fixed in QA. The original live failure remains unconfirmed. [Session timing](../../game/verification/arda-worlds/seatclock/README.md) passed on build 9f1d82a454b6. With held seats the longest measured gap fell from 163 to 71 ms across matched local runs. Two simultaneous 8v8 rooms passed per archive over loopback WS. [Held movement and late commands](../../game/verification/arda-worlds/returnrace/README.md) passed on 32edc758cd87. At the 800 ms mark, drift in two Harbor trials fell from about 60 cm to zero. All 16 new private WSS rooms returned exactly one player under fire. Late samples failed and fresh actions worked with team markers intact. [Two Chrome tabs](../../game/verification/arda-worlds/returnrace/tabs.json) passed in both admission orders. Closing the losing tab left the winner able to sprint, fire and return again. The refusal directs players to Join room while the button says Play. [Play and return](../../game/verification/arda-worlds/playagain/README.md) passed on bd8c0217bf86. Client and QA verified both admission orders and all six secondary panel cases. The active tab kept its seat until it left, then the other tab joined and fired. Both 320 px transient retries and the 30-second expiry checks passed. [Scoped play across tab changes](../../game/verification/arda-worlds/stillaim/README.md) passed on 5be4d56632c1. Client and QA confirmed the AWP, knife sprint and fresh input on both teams. A separate incoming state pause revealed six unintended equips, two team markers and four late touch actions. All fell to zero. [Gun Game promotion](../../game/verification/arda-worlds/shiftfire/README.md) passed on 18f2386180ef. Gameplay and Rendering QA confirmed both automatic transitions, the final muzzle on the preceding gun, two-client ammunition and rapid returns. Fixed four sudden changes to the view and six stale sounds. [Last shot and replay](../../game/verification/arda-worlds/lastshot/README.md) passed on ffaa6249d136. Two late recoil animations and two tracers fell to zero. Verified 14 finished Gun Games per build, both roles, held Fire, 50 XP each across two consecutive games, fresh M4A4 ammunition and 71 old packets ignored after eight seat returns. All 64 traces passed in the separate promotion test under load. [AK-47 and mixed shot deliveries](../../game/verification/arda-worlds/mixedfire/README.md) passed on 165bee1ceda5. The observer only showed the fresh shots. Both teams handled the last cartridge, a dry trigger, interrupted reload and fresh shot. Fixed two stale empty gestures. Verified 11 finishes on the new AK-47. [Rifle movement and camera](../../game/verification/arda-worlds/marchline/README.md) passed on a52b0945287a. The AK-47 kept the correct ammo and first hand frame across both interrupted reloads. M4A4 received a new visual pass. Fixed action positions in 14 viewport trials. [AWP input and art](../../game/verification/arda-worlds/glassrun/README.md) passed on 49f80679db25. Both teams recovered the scope after delayed input. All 48 swaps held position. Melbourne braking reached cover on all normal and minimum hold attempts. Delaying the first write reproduced short stops. Keep the original contact requirement. [AUG, AWP and multiplayer controls](../../game/verification/arda-worlds/lockstep/README.md) passed on a31ef522edcc. Fixed six unrequested reloads and restored the background reload queue. Both observers suppressed delayed shot effects. Eight timed narrow returns opened exactly one socket each. The loaded cover tests recorded 83 unmatched samples. Two lighter repeats recorded none. [FAMAS and immediate reloads](../../game/verification/arda-worlds/firstdraw/README.md) passed both teams on ea4a13c7266b. The new guard removed 12 duplicate requests. All 24 switches showed the expected first frame with workers enabled and blocked. Two four-switch bursts under load took 1224 and 972 ms, one observer clock differed by 3 ms. The repeat passed. [Galil AR and observer timing](../../game/verification/arda-worlds/drawclock/README.md) on b795192420ac measured command, receipt and first draw for 64 switches, aligned four observer ages, and verified both teams switching after losing a reload command. [MP5-SD and room entry](../../game/verification/arda-worlds/entryfire/README.md) on 07f96022763a reused 8/8 matching images and tested opening shots during Yerevan map startup. The loaded 5v5 repeat peaked at 151 ms on the server with all ordered events delivered. [UMP-45 and lighting](../../game/verification/arda-worlds/lightpass/README.md) on 16d06c8c4d63 cut Yerevan light queries from 203,064 to 140,594. All 24 maps matched. [MP7 and memory](../../game/verification/arda-worlds/linewatch/README.md) on a84a0ad0c485 limits the sunlight cache to one scene. The 92 ms movement replay contacted the wall before rounding its end. The AWP replay reproduced a delayed completion when a periodic update was replaced. Next check repeat visits to the three small maps under a controlled CPU budget. Measure the first frames after an input arrives and repeat the 288 ms stall alongside an isolated touch control. Keep expired traces and cues suppressed. Keep loaded and serial runs separate at freeze. Repeat Harbor camera sampling under load at freeze. Repeat the missed trace under load at freeze. Keep the blocked-storage sign-in fallback visible in QA notes. Keep deadlines, per-command checks and the original 30-second window. Preserve the untraced internal rebuild timeout for freeze review. Keep timing limits and rerun the serial and concurrent matrix on the frozen candidate. Retest first rotation on a physical low-memory phone when available. Prioritize P0 fixes and the December 23 freeze. Retain the six prior chase contacts as the bot baseline. The reconstructed source inventory still needs the original artwork ledgers. Retain all prior city tickets. Repeat all five modes, return, profile, audio and cover checks on the frozen package. Public assets and founder hosting still require confirmation. | Four paired returns added 5–14 ms to median setup time on this host. Check the long cold normal uploads (472.5 and 404.3 ms under load) against the isolated sample (5.7 and 7.4 ms) and real devices.
| FPS-NET | Network · QA | [Local full rounds](../../game/verification/arda-worlds/relaybench/matches/README.md) and [bounded queues](../../game/verification/arda-worlds/relaybench/queue/README.md) passed. [State and frame measurements](../../game/verification/arda-worlds/dispatchcheck/README.md) support retaining the current settings. [Both archives](../../game/verification/arda-worlds/lastseat/README.md) passed overlapping joins, returns, disconnects and team marker checks. [Private TLS replays](../../game/verification/arda-worlds/crossing/wss.json) passed with full 5v5 and 8v8 and a separate two-client mid-reload return. Repeat with independent external WSS clients after provisioning. Check genuine loss, delayed inputs and fallback connections. |
| FPS-IMPACT | Effects · Gameplay | [Saved choices](../../game/verification/arda-worlds/safestop/audio/README.md) passed local signal checks. Repeat on physical speakers, mobile controls and a real GPU. |
| RESONANCE-CANVAS | Rendering · QA | Compare [synchronous readback and moving views](../../game/verification/arda-worlds/pinroll/README.md#local-drawing-times) in one foreground tab. Reverse the camera order, repeat with and without pixel reads, then check a real device when available. Keep postcard fidelity and distinguish callback intervals from display latency. |
| BREAKWATER-TUG-DEVICE | Exploration · QA | Extend the [private interruption trial](../../game/verification/arda-worlds/rivetmark/walk/README.md) to another direction key, rotation and app switching. Repeat on real hardware when available. Retain 272 choices, lens reversals, manual heading and movement. |
| SALT-RADIO-FRAME | Exploration · QA | Try an eye near 1.06 m only in the magnified story frame. Check all three bands, the two stamped crystals, the patch, all three needles, the first step and zoom transitions across the screen sizes. Keep [the signed atlas views](../../game/verification/arda-worlds/copperband/plates.json) and survey controls fixed. |
| PARALLAX-CASE-FOLDS | Environment art · QA | In the [private returns](../../game/verification/arda-worlds/brineglass/edges/README.md#limits-and-next-check), trim the four 9 × 86 mm underside overlaps. Try a lower fold behind the eastern knob. Check the saved view of standing A2 from crouched C1, 180 mm inside the east edge. Repeat all 69,724 sections, 70 camera lines, 432 shots, 6,656 masks, bot legs and timings. |
| SALT-A6-1130 | Navigation · QA | Check [the four missed steady entries](../../game/verification/arda-worlds/brineglass/salt/README.md#testing-entry-separately) at 1,130–1,160 ms. Try identifying aligned accelerating followers on step 298. Retain the 75 mm release, check step 357 at 1,100 ms and avoid new plans. Repeat all 335 starts and 7,191 controls per order. Keep private. |
| PARALLAX-LANDSCAPE | Exploration · QA | At [844 × 390](../../game/verification/arda-worlds/daypost/frames.json) the radio canvas is 62 pixels tall and the dial spans about 15 pixels. Check the existing expand button on a handset, the one o’clock gap and the return path. Compare room for controls with the full letter view at all eight sizes. |
| COALCLAY-DEVICE | Rendering · QA | Walk [both gate approaches](../../game/verification/arda-worlds/reedwax/index.html) on a physical phone at 1× standing and crouched. Check arrow direction in shadow, the cut eye, the three staples, silhouettes against each panel and frame times with smoothing off and on. Compare Canvas against its 25.10 ms desktop median. |
| SALT-EMITTER-LATE | Rendering · QA | Extend the [two live rooms](../../game/verification/arda-worlds/foilmark/emitter/README.md) beyond slot 33. Include HUD and weather, both rig and item visibility, compilation cost and tip latency. Compare on target hardware. Keep shot effects and player settings intact. |
| CLOUDBELL-DEVICE | Environment art · QA | Walk from the east arch toward the bell and back on a physical phone. Check whether the threshold and the tip communicate the turn at 1× and from a distance at 2×. Record the change when nearby floor leaves the zoomed view. Compare with the [matched photos](../../game/verification/arda-worlds/frond/index.html). |
| REEDLINE-DEVICE | Rendering · QA | On a physical phone try Guide moth at both zooms. Check whether players can distinguish all three groups of dots, see the vault on alarm and tap the intended flower. Measure the lamp and flight cost in both smoothing settings. |
| CINDER-DEVICE | Rendering · QA | Check the three roof lights and two stars on a real phone in both zooms. Repeat the three detail tiers at 360 × 204. Log temperature and recognition separately from pixel counts. |
| SAFFRON-HANDSET | Rendering · QA | On a physical handset compare [Skiff and Library](../../game/verification/arda-worlds/skiff/README.md#performance) with smoothing off and on. Log device, heat, renderer and timing. Check recognition separately from colour changes. Keep the default off. |
| SALT-HANDSET | Rendering · QA | Repeat the [six Salt Archive cameras and drawer sweeps](../../game/verification/arda-worlds/wellmark/README.md#performance) on a physical handset. Record tier, device, heat and order. Verify that the three marks and the water are legible on the real screen. Check the two-dot key, wheel, first harvest and the [four-pixel Canvas sample](../../game/verification/arda-worlds/drawell/sight/README.md) separately. |
| OPAL-HANDSET | Rendering · QA | Test the [watch lens](../../game/verification/arda-worlds/loomshade/index.html) after Star and the [tapered strips](../../game/verification/arda-worlds/twinfoil/index.html) at 37 m on a physical phone. Try both zooms, the far A8 and near C8 approaches, reduced motion and portrait controls. Record glint, colour, strip and hole recognition separately. |
| LIFT-LANTERN-DEVICE | Rendering · QA | On a physical handset, check whether the new stripes communicate the 44 cm footprint. Use [ticks 28 and 36–39](../../game/verification/arda-worlds/wickglass/README.md) and test the 1,799 outer contacts separately from A3. Keep all four interceptions and revisit the reverse clinic timing. |
| COIL-READABILITY | Rendering · Gameplay QA | On a handset measure the actual edge of the crouched model at +380, +430 and +432 mm. Compare visibility at ticks 12–17 and frame times with the [desktop reference](../../game/verification/arda-worlds/hemside/step.html). Preserve the +410 mm control, all 31 signed starts and earlier positive samples. The 450-column trial lost 39 previously positive frames. |
| ROSEVAULT-FIRST-GLIMPSE | Rendering · Gameplay QA | At [the rightward pass](../../game/verification/arda-worlds/postbell/step.html) compare the A3 body samples in frames 5, 7 and 10 with a physical small screen at the player’s selected smoothing setting. Can an observer identify the target at the first flash? Keep the C3 movement, the packet schedule and every recorded recipient. |
| SWITCHYARD-HIT-READABILITY | Rendering · Gameplay QA | Replay the [first four frames](../../game/verification/arda-worlds/signalcord/step.html) on a physical handset. Compare the first recognisable torso or sleeve with the measured first colour. Preserve all 4,424 recipients, both blocked starts, the steel joint and smoothing choice. |
