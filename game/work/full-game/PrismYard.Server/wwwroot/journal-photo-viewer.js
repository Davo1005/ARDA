export function connectJournalPhotoViewer({dialog, image, title, close, save, zoom, viewport}) {
  let restoreFocus;

  function updateZoomControl() {
    if (!dialog.open || !dialog.classList.contains("album-photo-view")) return;
    const frame = image.getBoundingClientRect();
    const downscaled = image.naturalWidth - frame.width > .5 || image.naturalHeight - frame.height > .5;
    const hide = !dialog.classList.contains("photo-actual-size") && !downscaled;
    const refocus = hide && document.activeElement === zoom;
    zoom.hidden = hide;
    if (refocus) close.focus({preventScroll:true});
  }

  function setActualSize(actual) {
    dialog.classList.toggle("photo-actual-size", actual);
    zoom.setAttribute("aria-pressed", String(actual));
    viewport.tabIndex = actual ? 0 : -1;
    if (actual) {
      viewport.scrollLeft = (viewport.scrollWidth - viewport.clientWidth) / 2;
      viewport.scrollTop = (viewport.scrollHeight - viewport.clientHeight) / 2;
      viewport.focus({preventScroll:true});
    } else {
      viewport.scrollTo(0, 0);
    }
    updateZoomControl();
  }

  function finish(restore) {
    const focus = restoreFocus;
    restoreFocus = null;
    save.onclick = null;
    save.hidden = true;
    image.onerror = null;
    image.removeAttribute("src");
    image.alt = "";
    title.textContent = "";
    setActualSize(false);
    if (restore) focus?.();
  }

  function dismiss(restore = true) {
    if (!dialog.open) return;
    dialog.close();
    finish(restore);
  }

  image.addEventListener("load", updateZoomControl);
  new ResizeObserver(updateZoomControl).observe(image);
  close.addEventListener("click", () => dismiss());
  dialog.addEventListener("cancel", event => {
    event.preventDefault();
    dismiss();
  });
  dialog.addEventListener("close", () => {
    if (!dialog.open && restoreFocus) finish(true);
  });
  zoom.addEventListener("click", () => setActualSize(zoom.getAttribute("aria-pressed") !== "true"));

  return {
    get source() { return dialog.open ? image.getAttribute("src") : null; },
    dismiss,
    show({src, label, alt, album = false, fallback, download, restoreFocus:focus}) {
      if (dialog.open) return;
      restoreFocus = focus;
      dialog.classList.toggle("album-photo-view", album);
      title.textContent = label;
      save.hidden = !download;
      save.onclick = download ?? null;
      close.textContent = album ? "Close photograph" : "Close postcard";
      zoom.hidden = true;
      image.alt = alt;
      if (fallback) image.onerror = () => {
        image.onerror = null;
        image.src = fallback;
      };
      image.src = src;
      dialog.showModal();
      updateZoomControl();
      close.focus({preventScroll:true});
    }
  };
}
