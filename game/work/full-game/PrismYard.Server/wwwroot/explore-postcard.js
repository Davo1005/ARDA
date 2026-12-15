function composePostcard(view, city) {
  const postcard = document.createElement("canvas");
  const footerHeight = Math.max(38, Math.round(view.width * 0.052));
  const inset = Math.round(footerHeight * 0.45);
  postcard.width = view.width;
  postcard.height = view.height + footerHeight;

  const ctx = postcard.getContext("2d");
  ctx.drawImage(view, 0, 0);
  ctx.fillStyle = "#22282b";
  ctx.fillRect(0, view.height, postcard.width, footerHeight);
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
  ctx.fillText(city, inset, baseline, Math.max(1, postcard.width - 3 * inset - brandWidth));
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

export function connectExplorePostcard(view, button, status) {
  let current = null;

  button.addEventListener("click", async () => {
    const visit = current;
    if (!visit || button.disabled) return;
    button.disabled = true;
    status.textContent = "";
    try {
      const postcard = composePostcard(view, visit.city);
      const blob = await new Promise(resolve => postcard.toBlob(resolve, "image/png"));
      if (visit !== current) return;
      if (!blob) throw new Error("PNG encoding failed");
      downloadPostcard(blob, visit.world);
    } catch {
      if (visit === current) status.textContent = "Could not save the postcard. Try again.";
    } finally {
      if (visit === current) button.disabled = false;
    }
  });

  return {
    ready(world, city) {
      current = {world, city};
      button.disabled = false;
    },
    clear() {
      current = null;
      button.disabled = true;
      status.textContent = "";
    }
  };
}
