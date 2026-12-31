// The person's view of the phone: a picture that keeps up, and their touches while it's theirs.
(() => {
  const token = location.hash.slice(1);
  history.replaceState(null, "", location.pathname);   // the way in doesn't stay in the address bar or the history
  const by = (id) => document.getElementById(id), phone = by("phone"), says = by("says"), turn = by("turn"), text = by("text");
  const headers = { Authorization: `Bearer ${token}` };
  const NO = { cant_type: "Only plain letters, numbers and signs can be typed here.", not_theirs: "Tap “Take over” first." };
  let mine = false, over = false, shown = "";

  const show = (theirs) => {
    mine = theirs;
    document.body.classList.toggle("mine", mine);
    turn.hidden = false;
    turn.textContent = mine ? "Give it back" : "Take over";
    says.textContent = mine ? "It's yours. Console can't see or touch it." : "Console is using the phone.";
  };
  const end = () => { over = true; turn.hidden = true; mine = false; document.body.classList.remove("mine"); phone.removeAttribute("src"); says.textContent = "This view has ended. Ask Console to show the phone again."; };
  async function post(what, body) {
    const answer = await fetch(`/view/${what}`, { method: "POST", headers, body: JSON.stringify(body) });
    if (answer.status === 401) { end(); return null; }
    const said = await answer.json();
    if (!said.ok) says.textContent = NO[said.reason] || "That didn't work. Try again.";
    return said;
  }
  async function look() {
    while (!over) {
      try {
        const answer = await fetch("/view/picture", { headers });
        if (answer.status === 401) return end();
        if (answer.ok) {
          const next = URL.createObjectURL(await answer.blob());
          phone.src = next;
          URL.revokeObjectURL(shown);
          shown = next;
        }
        const now = await post("state", {});
        if (now?.ok && (now.state === "theirs") !== mine) show(now.state === "theirs");
      } catch { says.textContent = "The phone can't be reached right now. Trying again…"; await new Promise((go) => setTimeout(go, 2000)); }
      await new Promise((go) => setTimeout(go, 400));
    }
  }

  const at = (event) => { const box = phone.getBoundingClientRect(); return [Math.round((event.clientX - box.left) / box.width * phone.naturalWidth), Math.round((event.clientY - box.top) / box.height * phone.naturalHeight)].map((n) => Math.max(0, n)); };
  let from = null;
  phone.addEventListener("pointerdown", (event) => { if (mine) { from = at(event); phone.setPointerCapture(event.pointerId); } });
  phone.addEventListener("pointerup", (event) => {
    if (!mine || !from) return;
    const [x, y] = from, [to_x, to_y] = at(event);
    from = null;
    post("touch", Math.hypot(to_x - x, to_y - y) > 24 ? { x, y, to_x, to_y } : { x, y });
  });
  const send = async () => { if (text.value && (await post("touch", { text: text.value }))?.ok) text.value = ""; };
  by("send").addEventListener("click", send);
  text.addEventListener("keydown", (event) => { if (event.key === "Enter") send(); });
  for (const button of document.querySelectorAll("[data-key]")) button.addEventListener("click", () => post("touch", { key: button.dataset.key }));
  turn.addEventListener("click", async () => { const now = await post("drive", { mine: !mine }); if (now?.ok) show(now.state === "theirs"); });

  if (token) { show(false); look(); } else end();
})();
