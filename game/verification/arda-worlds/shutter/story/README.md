# Shutter · Bring the car home

Open **Signal car → Read lamp → Find cases → Check lens**. Choose **Twin peaks** to follow the rescue crew. **Blue eye** follows the AI and offers another attempt. Match the light in the passenger’s window with **Short → Long → Short → Check car**. At **Bring home** repeat the same three pulses and choose **Winch in**.

| Stop | Keyboard | Simulated touch |
|---|---|---|
| Raised mitten | [Window](after-watch-1120.jpg) | [Window](after-watch-320.jpg) |
| Machine lens | [Lookout](after-lens-1120.jpg) | [Lookout](after-lens-320.jpg) |
| Trip the brake | [Reset](after-winch-alarm-1120.jpg) | [Reset](after-winch-alarm-320.jpg) |
| Safe landing | [Postcard](after-postcard-1120.png) | [Postcard](after-postcard-320.png) |

[The main recording](tour.json) contains 56 signal stops and 33 winch actions for each build and input, with four movement probes, all eight possible replies, a scanner retry, brake resets, replay and return. All original poses and action heights matched. Four saved postcards matched the active game surface. The 54 photo pairs include each reply and the winch sequence. [Deployment checks](../live.json) used keyboard on 5080 and simulated touch on 5081.

[The light and motion tests](signal.json) compared both lamp views at 1× and 2× on WebGL and Canvas. At 10 ms sampling the shutter was open over three intervals, 10–470, 850–1,980 and 2,360–2,820 ms. All eight sets of light pixel counts matched. The four extra tours per build repeated 33 winch actions with Canvas stills and WebGL motion on both sizes. HUD timings and moving frames can vary. The archive retains measurements and hashes from the extra runs. Photos in this guide are from the main recording.

Use `python -B game/qa/shutter_tour.py verify` and `python -B game/qa/shutter_signal.py verify` at the repository root. For each driver replace `verify` with a running game URL and a fresh folder to record another run.
