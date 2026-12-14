# Earth Now

[![Hourly clouds](https://github.com/adrimayy/earth-now/actions/workflows/clouds.yml/badge.svg)](https://github.com/adrimayy/earth-now/actions/workflows/clouds.yml)

The Earth as the naked eye would see it from space at this moment: a web app for the phone that also works with no internet.

**Open it:** [www.adrianorangel.org/earth-now](https://www.adrianorangel.org/earth-now/). On an iPhone, Share → Add to Home Screen makes it an app.

There are no labels, lines, titles or buttons. One finger turns the globe, two fingers move, zoom and twist it, and two fingers dragged down together tilt the view toward the horizon once the planet more than fills the screen. Double-tap to step closer; double-tap the Moon to go there.

![Earth Now](https://www.adrianorangel.org/img/og/earth-now.jpg)

[How I built it, in real screens →](https://www.adrianorangel.org/earth-now.html)

**The hard part:** a satellite's infrared picture isn't a cloud map: cold ground looks just like cloud. So I built my own hourly cloud pipeline from NOAA data (`tools/clouds.py`), and cut the first load from 6.9 s to 1.7 s by loading a small starter set first.

## What it shows

- The Sun, Moon, stars and planets where they are right now, and the day and night sides that follow from them.
- Brightness and colour as a person with 20/20 vision would see them, not as a camera would: the eye adapts to what it is looking at, loses colour and sharpness in the dark, and is dazzled by the Sun. Stars only appear when nothing bright is in view.
- The ground at true scale (mountains are not exaggerated), the atmosphere, clouds with real thickness, city lights, lightning, the aurora, sun glint on the sea.
- The Moon with its real relief, lit by the actual Sun, and the Earth in its sky.

## Files

```
index.html     The whole app: one page, everything it draws
sw.js          Keeps it working with no internet
manifest.json  Lets a phone add it to the home screen
icon.png       The home-screen icon
tex/           Maps of the Earth and Moon, the Milky Way, and the star list
tools/clouds.py               Builds the hourly cloud map
.github/workflows/clouds.yml  Runs it every hour on GitHub
```

No build step. Open `index.html` from any web server to run it.

## Changing it

When `index.html` or anything in `tex/` changes, raise the version in the first line of `sw.js` (`earth-now-v23` → `earth-now-v24`). Otherwise phones that already hold the app keep the old copy.

## Clouds

Online, the app shows this hour's clouds. A job in this repository builds the map every hour (`tools/clouds.py`, run by `.github/workflows/clouds.yml`) and puts it on the `live` branch, where the app picks it up. The map is about an hour old when it appears. The job reads two public NOAA sources:

- **The hourly mosaic of the weather satellites** (GMGSI: GOES-West, GOES-East, two Meteosats and Himawari). In daylight, cloud is whatever is brighter in visible light than that place's clear-sky look, which is the darkest it has been at the same hour over the past week. At night, cloud is whatever is colder in infrared than the week's warmest reading.
- **How high the cloud tops are**, from how much colder they are than the ground in the same infrared pictures (about 6.5 °C for every kilometre). Thin cloud lets the warm ground shine through and reads lower than it is; in daylight the visible picture says how thin it is (dim means thin), and the ground's share of the reading is taken out. The app draws each cloud at that height.
- **The GFS weather model**, for what the satellites cannot give: cloud poleward of about 60 to 65°, low cloud at night (it is as warm as the ground, so infrared does not see it), the ground temperature (so that cold air behind a front is not read as cloud), and where snow and ice lie. Over the sea, the model's cloud is put in the satellites' terms before it is used: in the last 14° the satellites see well, model values and satellite values are ranked, and each model value takes the satellite value of the same rank. Without that the model's cloud is much fainter than the satellites', and cloud stopped in a ring around each pole where the satellites' view ends.

Limits:

- The night side is less exact than the day side. A night cloud's brightness is the average for cloud that cold, and low cloud at night and all cloud near the poles are the model's forecast, not an observation.
- Over snow and ice, cloud is hard to tell from the ground and is underestimated.
- A place that has been cloudy at the same hour all week has no clear-sky look to compare with, so thin cloud there can be missed.
- The map says how much cloud each spot of about 10 km holds and how high its top is, not the shape of each cloud. Those two measurements tell the families of cloud apart, and closer than 10 km the app draws each family its own way, blending smoothly between them:
  - thin and high (cirrus): a see-through veil drawn out into streaks;
  - low and not full (cumulus, broken stratocumulus): separate ragged clumps that cover exactly the measured share of the spot, lit on the side facing the sun;
  - low and full (stratus, fog): a smooth, even sheet;
  - thick and high (storms, fronts): a solid white sheet with a bulging top;
  - in between (middle cloud): a continuous, gently uneven sheet.

  Which family is where is measured. The single clumps and streaks are not the real ones, and cirrus streaks always run roughly east-west.
- Over ice (Antarctica with its ice shelves, Greenland's ice sheet, the pack ice within about 10° of the poles) low cloud is drawn as a thin even sheet, not as clumps: heaped cloud needs a surface that warms the air. This goes by what lies underneath, not by latitude.
- Cloud heights are measured from the ground up, so the app adds the height of the ground below (smoothed over about 150 km). Cloud over Antarctica's ice or over Tibet sits above the surface, not inside it.
- Only one layer is known at each spot. Thin high cloud above low cloud is filed at a height between the two.
- Without this project's map (the stand-in picture or the stored map) there are no measured heights: only the brightest cloud is drawn as deep, the rest as low, and there is no cirrus.
- Seen from the side, cloud is a lit, lumpy sheet at the right height, not a true volume: towers do not stand up as separate shapes.
- Poleward of about 65° no satellite in this map sees the cloud. What is drawn there is the weather model's forecast: the pattern is the model's, not an observation.
- At night there is no visible picture to say how thin a cloud is, so thin high cloud is still placed too low there and drawn as low cloud.
- Where two satellites' views meet (near 106° W, 38° W, 23° E, 93° E and 178° W) a faint straight step can show, mostly at a low Sun.

If that map is unreachable or more than 6 hours old, the app falls back to a 3-hourly picture from [live-cloud-maps](https://github.com/matteason/live-cloud-maps) (contains modified EUMETSAT data). That one is a heat picture, not a map of cloud, and cannot tell cloud from ground colder than about −7 °C, so it is only a stand-in. With no internet the app keeps showing the last map it received for 36 hours, then a stored cloud map carried slowly by the winds: realistic, but not today's weather.

To stop the job: Actions tab → clouds → ⋯ → Disable workflow.

The aurora's strength follows NOAA's planetary K index when it can be fetched; otherwise an ordinary quiet night is shown.

## Ground detail 

The ground picture built into the app has 5 km to a pixel. A 20/20 eye resolves about one sixtieth of a degree, which from the space station's height is some 115 m, so below about 17,000 km the app is blurrier than the eye.

Opening the app once with `?detail=1` at the end of its address turns on streamed ground detail (`?detail=0` turns it off again; the choice is remembered on that device). Adding `&detailinfo=1` shows in a corner what it is doing.

- **What is fetched.** Tiles of [Sentinel-2 cloudless](https://s2maps.eu) by EOX IT Services GmbH (contains modified Copernicus Sentinel data 2024), straight from EOX's public tile server, for the spot being looked at. They are kept as ten pictures, each twice as sharp as the last and half as wide, from 5 km down to 10 m a pixel, which is all the satellite's camera resolves. Only tiles that can be seen are fetched, coarse ones first and nearest the middle of the screen first, and the device keeps up to about 5,000 of them.
- **What is fetched, exactly.** For a grid of points across the screen, only the one or two levels that the shader blends there, plus the 5 km level (the colour reference) and one level eight times coarser that stands in while the sharp tiles load. While the view is zooming only the stand-ins are fetched. Up to 16 requests run at once. Compared with the first version this is 3 to 5 times fewer tiles for a view straight down.
- **How it is used.** The photographs are coloured for display (over Australia's deserts nearly pure red, over farmland nearly black), so their colour is never used as it is. What is used is how each photo pixel differs from the photos' own 5 km average, applied to the app's colour there: fully in brightness, and more gently in hue. Both are ratios between two parts of the same photograph, so its colouring cancels and each 5 km keeps the app's colour. Lighting, haze, clouds and the eye model then act on the result as on any ground.
- **The shoreline.** The app's own map of the sea is good to about 10 km. Where it is unsure, the photograph decides: dark and no greener or redder than it is blue is water, anything else is land. Inshore water takes the photograph's colour; the open sea keeps the colour the app works out from the light.
- **What it does not do.** From the lowest the app goes (13 km up) the eye would resolve about 4 m, and no free photographs of the whole Earth are that sharp, so the closest views are softer than the eye. Lakes and rivers far from the coast are drawn in the photograph's colours but do not glitter. The Sun's shading as it was at about 10:30 in the morning is baked into the photographs and stays. Probably nothing north of about 84° N or over most of Antarctica, where the satellite does not photograph (not yet checked).
- **When it cannot.** With no connection, a tile server that does not answer, or a device without room for it, the app shows what it always has.

The newest edition of the imagery is free for non-commercial use with attribution; the app shows the credit line for a few seconds when the first tile arrives.

## Close-up heights

The height map built into the app has one value every 5 km, so from near the ground an island was a few blocks and a coast a row of steps. Below about 300 km the app now fetches finer heights for the ground being looked at and uses them in the map's place.

- **What is fetched.** [Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) (Mapzen's, hosted by AWS as open data: SRTM, USGS 3DEP, GMTED2010, ETOPO1 and other open surveys), in the "terrarium" PNG form, at about the fineness of a screen pixel on the ground and no finer than some 20 m. A view needs 4 to 30 tiles.
- **How it is used.** The tiles are put together into one square patch of 1024 by 1024 heights round the spot in view, with smaller copies for distant use. Inside the patch the shader traces the ground, shades its slopes, casts its shadows and draws the shoreline (where the height meets sea level) from these heights; at the patch's edge they fade into the 5 km map. A new patch is made when the view moves well off the old one.
- **The search along the ray** (with or without the patch) now takes short steps near the eye and longer ones far away, and when it runs out of steps on steep ground it looks for the crossing instead of giving up. Before, low sideways views showed bands of the ground behind through the hills.
- **When it does not.** Above about 300 km, while the Artemis flight plays faster than 30x, with `?heights=0`, where ground detail is turned off (`?detail=0`), or with no connection: the app then shows the 5 km map as before.
- **Not checked.** This was built against a stand-in tile server (`tools/terrmock.py`, which serves the app's own 5 km heights with invented detail), because the build machine cannot reach AWS. Real tiles were first seen on a phone after release.

## Moon detail

Near the Moon (within about 70,000 km, or after double-tapping it) the same tile system streams the Lunar Reconnaissance Orbiter's Wide Angle Camera mosaic of the whole Moon (NASA/GSFC/Arizona State University) from NASA's Moon Trek tile server, down to about 83 m a pixel. Its coarsest level matches the app's own Moon picture (4,096 pixels round), and only how each spot is lighter or darker than that is used, so craters and ridges appear while the colour stays the app's. It matters from close by: from Orion's distance during the Artemis II eclipse (about 11,000 km) a phone pixel already covers about 3 km, as coarse as the app's own Moon picture, and the softness there is the eye's own: in earthshine, rod vision resolves only about 6 arcminutes (Shlaer 1937).

## Loading

- The first picture is drawn from a starter set of 2.7 MB (pictures at 2048 pixels across); the full pictures (up to 8192) follow in the background, one at a time. On a 20 Mbit/s connection the first picture comes after about 1.7 s instead of 6.9 s, and once everything is in, the picture is the same as before.
- The offline store keeps the app (a few small files, renewed with each release) apart from the pictures (kept across releases; a release that changes a picture gives it a new name). Installing fetches only the starter set; the other pictures are kept as they are first used, so the sharp Moon works offline once the Moon has been visited online.

## Where the data comes from

- Earth by day, by month, at night, its heights and stored clouds: NASA Blue Marble and Black Marble.
- Moon heights and colour: NASA's Lunar Reconnaissance Orbiter (LOLA and LROC).
- Live clouds: made here from NOAA's GMGSI satellite mosaic and GFS model (NOAA Open Data Dissemination). The data is changed in the making and this project is not endorsed by NOAA. Stand-in: live-cloud-maps by Matt Eason, from EUMETSAT data.
- Close-up heights: Mapzen Terrain Tiles, hosted by AWS Open Data (SRTM, USGS 3DEP, GMTED2010, ETOPO1 and other open surveys).
- Aurora activity: NOAA Space Weather Prediction Center.

## Limits

- Checked in a software renderer and tried on one iPhone; other phones and graphics chips may differ.
- The ground map is about 5 km per pixel, so up close it is softer than the eye would see, and city lights are blobs rather than streets.
- Lunar craters under about 2 km are generated, not the real ones.

## Links into another moment

The screen has no buttons, so other moments are reached by link:

- `?eclipse`: the total eclipse of 12 August 2026, from 35 km above northern Spain, looking toward the eclipsed Sun half a minute before the Moon's shadow arrives. The shadow passes at its real speed, about 2 km a second.
- `?artemis`: the Artemis II flight (1 to 11 April 2026) seen from where Orion was, from lift-off at pad 39B to splashdown off San Diego. Between 01:59 UTC on 2 April (Orion leaving the rocket's upper stage) and 23:49 UTC on 10 April it follows the path NASA tracked (JPL Horizons, spacecraft -1024): NASA's 2-minute table thinned to 146 points, with a smooth curve through positions and velocities that stays within 1.5 km of it. Checks against NASA's own event times: closest to the Moon 8,283 km from its centre at 23:00 on 6 April (NASA: 8,282 km at 23:01), and the Earth's shadow from 00:10:30 to 01:17:50 on 3 April (NASA: 00:10 to 01:17).
  - Leaving the pad the view rests on the launch site: along the shore to pad 39A at lift-off, then down on the whole site as it falls away, turning to the horizon ahead between two and four minutes up. The climb follows the heights NASA gave for the rocket (about 13 km at 70 s, 45 km at 132 s, 90 km at 200 s). The pad and the splashdown point are placed by map latitude; an earlier version took it as the angle at the Earth's centre, which put lift-off 18 km north of the pad.
  - Launch and landing are outside the tracking and are rebuilt, and marked "rebuilt" on screen. Before: the tracked orbit followed backwards to its low point at 00:27 UTC (where the apogee-raise burn was made; NASA: 00:23), then the 185 by 2,250 km orbit NASA gave for the first revolution, in the same plane, joined by a climb from the pad (straight up at first, then downrange; the pad lay within 33 km of the orbit's plane at lift-off, and the rebuilt orbit reaches its high point at 23:25, when NASA lists the perigee-raise burn). After: the fall followed forwards to the air at 121 km (23:53:29 UTC; NASA: 23:53), then slowed along the same ground line to the sea at 00:07, the last four minutes under parachutes. The paths through the air are smooth guesses, not records, and the splashdown point (32.6 N, 118.3 W) is only "off San Diego" placed on that line.
  - Chapters: Launch, Into orbit, Free of the rocket, High Earth orbit, Burn for the Moon, Earth's shadow, Coast to the Moon, Approach, Far side, the four eclipse chapters below, Leaving the Moon, Coast home, Final approach, Entry, Splashdown. The bar is the minute-and-a-half cut: each chapter is as wide as its share of it.
  - Speed: on Auto the flight plays in a minute and a half: 15 seconds for the launch, 15 for the landing, and one minute for the tracked flight between, slowing where the crew took the most photographs. The pace comes from the photo times on the Artemis II Photo Timeline (artemistimeline.com): 292 photos fall inside the tracked flight, counted per half hour. A quarter of the minute is spread evenly over the nine days and three quarters in proportion to the photos, so the far side and Earthset get about ten seconds, the eclipse about four, and the empty coasts flash by at up to 51,000x. Any fixed speed from 0.25x to 10,000x can be set instead; 1 is real time. The eye's adaptation keeps the flight's clock, so played fast it adapts as fast.
  - View: one fixed field of view for the whole flight, the eye at Orion's place, so the Earth and Moon grow and shrink only as the real distance changes. Near the Earth (launch, the first orbits, the low pass on 2 April, the landing) it looks ahead along the flight, tipped down just far enough that the horizon lies level across the upper part of the picture: surface below, the curve of the Earth and its line of air, space above. How far down follows from the height alone, so the view runs without a jump from nearly level at the pad to the whole Earth face-on by about 30,000 km. Farther out it faces whichever of the Earth and Moon looks larger. Drag to look around. Which way the crew faced is not in the tracking.
  - Markers: when the Earth or the Moon is out of the picture, a small marker sits where the line to it leaves the screen: a miniature of the body drawn by the app's own renderer (the same light, air, clouds and eye as the big picture, aimed at the body), with a tip pointing the true way. A click turns the view to face it. They show only with the controls or while the view is being dragged.
  - Clouds: those of the flight's own days. 39 maps were built from NOAA's archive of the weather satellites with the same script as the hourly job (`tools/clouds.py --at 2026-04-06T18`), every six hours through the coast and more closely near the Earth on 2-3 and 10 April; the map nearest the flight's clock is shown. They are in `tex/artemis/`.
  - Not shown: the spacecraft itself.
- `?artemis=eclipse`: straight to the crew's total eclipse behind the Moon (7 April 2026, from 00:35 UTC), following Victor Glover's account step by step:
  1. *"Where the Moon was, there is a black hole in the universe."* It opens as the last of the Sun goes behind the Moon. The eye has just had the Sun in it: its cone pigment is bleached, and until it is rebuilt nothing faint can be seen.
  2. *"That hole starts to slowly come back into focus. And I can see a ring behind the rock."* As the pigment recovers, the brightest thing left appears first: the Sun's corona and the sunlit dust between the planets (zodiacal light), brightest at the Moon's edge nearest the hidden Sun. It needs no air: it is beyond the Moon. Real eyes take minutes; here the first minute runs ten times fast.
  3. *"Over the western edge, we saw craters. But they were blue."* After a minute the view turns to the Moon's edge facing the Earth, at true size, and the eye settles on its far fainter light: sunlight reflected off the Earth (earthshine), bluer than sunlight because the Earth's air scatters blue light back into space, and seen mostly by the rods, which add a bluish cast in dim light (the Purkinje shift).
  The eclipse plays in real time as chapters - Black hole, The ring, Blue craters, Sun returns - in a player laid out like YouTube's on a phone: tap to show or hide the controls (they hide after 3 s); back 15 s, play / pause and forward 15 s in the middle; double-tap the left or right of the picture to skip 15 s; press and hold for 2x; time and chapter at the bottom (tap the chapter for the list); a bar split into the chapters with a dot to drag; captions with Victor Glover's words at the moments he describes, and playback speed, at the top. All in real time. The crew wore eclipse glasses until the Sun was gone, so the eye settles within seconds: the Moon is a black hole for a moment, then the corona shows as a halo with fine streamers ("baby hair": the corona's charged gas drawn out along the Sun's magnetic field), and the Earth-lit side is in sight within seconds, as Glover reported at the time. The field of view is fixed for the whole eclipse and the eye stays where the crew were, so the Moon shrinks as Orion draws away (about a quarter over the eclipse); nothing zooms. Over twenty minutes, the time the rods take to adapt, the eye's level sinks toward the Earth-lit side and its faintly blue craters grow clearer.
- `?artemis=earthset`: straight to the crescent Earth setting behind the Moon's edge, 6 April 2026 at 22:41 UTC.
- `?artemis=earthshine`: straight to the Blue craters chapter of the eclipse.
- `?at=2027-08-02T10:00Z`: any date and time; the clock runs on from there.
