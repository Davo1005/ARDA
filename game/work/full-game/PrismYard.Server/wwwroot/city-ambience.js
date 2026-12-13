// City authors export their loop URL from the same module that supplies their scene.
export function connectCityAmbience(audio, cities) {
  let world = null;
  let visit = null;
  let controller = null;
  const requested = new Set();
  const playing = new Set();

  async function play(exportName, loop, cueUrl) {
    const context = audio.context;
    if (!world || !controller || requested.has(exportName) || context?.state !== "running" || !audio.mix) return;
    const {signal} = controller;
    requested.add(exportName);
    try {
      const asset = cueUrl ?? (await import(`./assets/worlds/${world}/scene.js`))[exportName];
      if (!asset || signal.aborted) return;
      const url = new URL(asset, location.origin);
      if (url.origin !== location.origin) return;
      const response = await fetch(url, {signal});
      if (!response.ok) throw new Error("Could not load city sound.");
      const buffer = await context.decodeAudioData(await response.arrayBuffer());
      if (signal.aborted) return;
      const source = context.createBufferSource();
      source.buffer = buffer;
      source.loop = loop;
      source.connect(audio.mix);
      playing.add(source);
      source.onended = () => { source.disconnect(); playing.delete(source); };
      source.start();
    } catch (error) {
      if (!signal.aborted) {
        requested.delete(exportName);
        console.warn("City sound unavailable.", error);
      }
    }
  }

  function start() {
    void play("ambientUrl", true);
    if (visit === "tokyo") void play("entryRadioUrl", false);
  }

  function setWorld(key) {
    const next = cities.has(key) ? key : null;
    if (next === world) return;
    controller?.abort();
    for (const source of playing) {
      source.stop();
      source.disconnect();
    }
    playing.clear();
    requested.clear();
    controller = next ? new AbortController() : null;
    visit = null;
    world = next;
    start();
  }

  function enterRoom(key) {
    setWorld(key);
    visit = world;
    start();
  }

  function cue(event) {
    const detail = event.detail;
    if (visit === "yerevan" && detail?.world === visit && detail.cue === "three-knocks" &&
        detail.url === new URL("./assets/worlds/yerevan/three-knocks.wav", import.meta.url).href) {
      void play("three-knocks", false, detail.url);
    }
  }

  return {setWorld, start, enterRoom, cue};
}
