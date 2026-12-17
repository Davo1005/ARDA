function composePostcard(view, city, place) {
  const postcard = document.createElement("canvas");
  const footerHeight = Math.max(38, Math.round(view.width * 0.052));
  const inset = Math.round(footerHeight * 0.45);
  postcard.width = view.width;
  const placeHeight = place ? Math.max(21, Math.round(footerHeight * .5)) : 0;
  postcard.height = view.height + footerHeight + placeHeight;

  const ctx = postcard.getContext("2d");
  ctx.drawImage(view, 0, 0);
  ctx.fillStyle = "#22282b";
  ctx.fillRect(0, view.height, postcard.width, footerHeight + placeHeight);
  ctx.textBaseline = "middle";
  const baseline = view.height + footerHeight / 2;
  ctx.font = `bold ${Math.round(footerHeight * 0.29)}px sans-serif`;
  ctx.fillStyle = "#99dcce";
  ctx.textAlign = "right";
  ctx.fillText("ARDA", postcard.width - inset, baseline);
  const brandWidth = ctx.measureText("ARDA").width;
  ctx.font = `600 ${Math.round(footerHeight * 0.45)}px Georgia, serif`;
  ctx.fillStyle = "#fff8e8";
  ctx.textAlign = "left";
  const labelWidth = Math.max(1, postcard.width - 3 * inset - brandWidth);
  ctx.fillText(city, inset, baseline, labelWidth);
  if (place) {
    ctx.font = `500 ${Math.round(footerHeight * .32)}px sans-serif`;
    ctx.fillStyle = "#b9d9d2";
    ctx.fillText(place, inset, baseline + placeHeight, Math.max(1, postcard.width - 2 * inset));
  }
  return postcard;
}

function downloadPostcard(blob, world) {
  const link = document.createElement("a");
  const url = URL.createObjectURL(blob);
  try {
    link.href = url;
    link.download = `arda-${world.replace(/[^a-z0-9-]+/gi, "-")}-postcard.png`;
    document.body.append(link);
    link.click();
  } finally {
    link.remove();
    // Let the browser consume the click before releasing the file.
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
}

export function connectExplorePostcard(view, button, status, preview) {
  let current = null;
  let latestUrl = null;
  let latestAlt = "";

  function releasePreview() {
    if (latestUrl && preview.photoViewer.source === latestUrl) preview.photoViewer.dismiss();
    preview.thumb.removeAttribute("src");
    if (latestUrl) URL.revokeObjectURL(latestUrl);
    latestUrl = null;
    preview.open.hidden = true;
    preview.empty.hidden = false;
    preview.label.textContent = "";
    latestAlt = "";
    preview.pinnedPostcards.clear();
  }

  function remember(blob, world, city, place) {
    const url = URL.createObjectURL(blob);
    releasePreview();
    latestUrl = url;
    const label = place ? city + " · " + place : city;
    preview.label.textContent = label;
    latestAlt = "Explore postcard from " + (place ? place + ", " + city : city);
    preview.thumb.src = url;
    preview.empty.hidden = true;
    preview.open.hidden = false;
    preview.pinnedPostcards.latest(blob, world, city, place);
  }

  preview.open.addEventListener("click", () => {
    if (latestUrl) preview.photoViewer.show({
      src:latestUrl, label:preview.label.textContent, alt:latestAlt,
      restoreFocus:() => preview.open.focus({preventScroll:true})
    });
  });

  view.addEventListener("keydown", event => {
    if (event.code !== "KeyP" || event.ctrlKey || event.metaKey || event.altKey || !current) return;
    event.preventDefault();
    if (!event.repeat) button.click();
  });

  button.addEventListener("click", async () => {
    const visit = current;
    if (!visit || button.disabled) return;
    button.disabled = true;
    status.textContent = "";
    try {
      const place = visit.place?.();
      const postcard = composePostcard(view, visit.city, place);
      const blob = await new Promise(resolve => postcard.toBlob(resolve, "image/png"));
      if (visit !== current) return;
      if (!blob) throw new Error("PNG encoding failed");
      downloadPostcard(blob, visit.world);
      remember(blob, visit.world, visit.city, place);
    } catch {
      if (visit === current) status.textContent = "Could not save the postcard. Try again.";
    } finally {
      if (visit === current) button.disabled = false;
    }
  });

  return {
    ready(world, city, place) {
      current = {world, city, place};
      button.disabled = false;
    },
    clear(keepPreview = false) {
      current = null;
      button.disabled = true;
      status.textContent = "";
      if (!keepPreview) releasePreview();
    }
  };
}
