const $ = (id) => document.getElementById(id),
  host = document.body.dataset.role === "host";
const controls = document.querySelectorAll("nav [aria-controls]"),
  preview = $("preview"),
  result = $("result");
let selection = 0,
  selected = null,
  statusTimer, spaceTimer;
function status(message, timeout = 0) {
  clearTimeout(statusTimer);
  result.querySelector("span").textContent = message;
  result.hidden = false;
  if (timeout)
    statusTimer = setTimeout(() => (result.hidden = true), timeout);
}
result.querySelector("button").onclick = () => {
  clearTimeout(statusTimer);
  result.hidden = true;
};
function closePanels(restoreFocus = true) {
  selection++;
  document.querySelector(".share-confirm")?.remove();
  clearTimeout(spaceTimer);
  $("parts").replaceChildren();
  for (const button of controls) {
    const panel = $(button.getAttribute("aria-controls"));
    if (restoreFocus && !panel.hidden) button.focus();
    panel.hidden = true;
    button.setAttribute("aria-expanded", "false");
  }
  preview.textContent = "";
  selected = null;
  $("copy").hidden = $("send").hidden = true;
}
function toggle(id) {
  const open = $(id).hidden;
  closePanels(false);
  result.hidden = true;
  if (open) {
    const panel = $(id);
    panel.hidden = false;
    panel.scrollTop = 0;
    document.querySelector(`[aria-controls="${id}"]`).setAttribute("aria-expanded", "true");
    panel.querySelector("[data-close]").focus({ preventScroll: true });
  }
  return open;
}
document
  .querySelectorAll("[data-close]")
  .forEach((button) => (button.onclick = () => closePanels()));
closePanels();
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape") closePanels();
});
if (host) {
  $("begin").textContent = "Open administration chat";
  $("welcome-hint").textContent = "Tell your assistant who you’d like to invite and what they’d like to work on.";
  $("editor-hint").textContent = "Ask your assistant to prepare each guest’s solvers before you send their invitation. Guests can add solvers later in chat.";
  $("editor-link").hidden = $("livebook-link").hidden = $("share-hint").hidden = true;
  $("prover-note").hidden = false;
  $("role").textContent = "Host";
  $("host-help").hidden = false;
  $("guest-help").hidden = true;
  $("secret").hidden = $("space").hidden = false;
} else {
  $("explore").hidden = $("explore-menu").hidden = false;
  $("explore").onclick = $("explore-menu").onclick = () => toggle("math-tools");
  for (const example of document.querySelectorAll("#math-tools details")) {
    const question = example.querySelector("p");
    const name = example.dataset.book;
    const link = example.querySelector("a");
    if (link) {
      link.target = "_blank";
      link.rel = "noopener";
      link.textContent = (name ? "Original notebook" : link.textContent) + " ↗";
    }
    const ask = button(name ? "Ask assistant" : "Copy question", async () => {
      const copied = await copyText(question.textContent, ask);
      if (!name || !copied) return;
      closePanels();
      $("begin").click();
      status("Question copied. Paste it into chat when ready.", 9000);
    });
    question.after(ask);
    if (name) ask.before(notebookLink("examples/logic/" + name + ".livemd"), " ");
  }
}
const engines = { isabelle: "Isabelle", lean: "Lean" };
function orient(info) {
  const label = $("space-name");
  label.textContent = info.space;
  label.title = `Space: ${info.space}`;
  label.setAttribute("aria-label", label.title);
  document.title = `${info.space} · ProofFriends${host ? " host" : ""}`;
  const person = host ? info.host : info.guest;
  $("welcome-title").textContent = person ? `Welcome, ${person}!` : `Welcome to ${info.space}`;
  if (host) return;
  $("invited-by").textContent = info.host
    ? `${info.host} invited you to ${info.space}.`
    : `You’re in ${info.space}.`;
  const names = [...new Set(info.provers?.map(p => engines[p.engine]))];
  $("available").textContent = !info.provers ? ""
    : names.length ? `You can check proofs remotely with ${names.join(" and ")}.`
    : "No remote prover is connected. You can still check proofs in Editor.";
}
async function spaceInfo(path = "/space-info?summary") {
  const response = await fetch(path, { cache: "no-store" });
  if (!response.ok) throw Error();
  const info = await response.json();
  $("isabelle-lesson").hidden = host || !info.provers?.some(p => p.engine === "isabelle");
  return info;
}
function refreshWelcome() {
  spaceInfo().then(orient).catch(() => ($("space-name").textContent = "Space unavailable"));
}
refreshWelcome();
const batchId = () => crypto.randomUUID().replaceAll("-", "");
async function uploadFile(batch, name, body, extra = {}) {
  const response = await fetch("/upload", {
    method: "POST",
    body,
    headers: {
      ...extra,
      "X-PF-Batch": batch,
      "X-PF-Name": encodeURIComponent(name),
    },
  });
  if (!response.ok) throw Error();
  return response.json();
}
$("import-files").onclick = () => $("files").click();
$("files").onchange = async () => {
  const batch = batchId(),
    saved = [],
    failed = [];
  if (!$("files").files.length) return;
  $("import-files").disabled = true;
  status("Importing…");
  for (const file of $("files").files) {
    if (file.size > 50 * 1024 * 1024) {
      failed.push(file.name + " (over 50 MiB)");
      continue;
    }
    try {
      saved.push(await uploadFile(batch, file.name, file));
    } catch {
      failed.push(file.name);
    }
  }
  recent = saved;
  result.hidden = true;
  $("import-files").disabled = false;
  $("files").value = "";
  await showFiles();
  if (failed.length) status("Couldn’t import " + failed.join(", ") + ".", 15000);
  else if ($("file-panel").hidden) status("Imported " + saved.join(", "), 8000);
};

const copies = new Map();
let recent = [];
function button(label, click) {
  const b = document.createElement("button");
  b.textContent = label;
  b.onclick = click;
  return b;
}

function share(names, anchor, publish = false) {
  const box = document.createElement("div");
  box.className = "share-confirm";
  box.setAttribute("role", "status");
  const cancel = button("Cancel", () => { box.remove(); anchor.focus(); });
  function question(text, ...choices) {
    const actions = document.createElement("div");
    actions.className = "actions";
    actions.append(cancel, ...choices);
    box.replaceChildren(text, actions);
    choices[0].focus({ preventScroll: true });
    box.scrollIntoView({ block: "nearest" });
  }
  async function send(action, revision) {
    box.textContent = "Sharing…";
    try {
      const response = await fetch("/share", {
        method: "POST", headers: { "X-PF-Share": "1", "Content-Type": "application/json" },
        body: JSON.stringify({ action, names, revision }),
      });
      const result = await response.json();
      if (result.conflicts) {
        const choices = [button("Keep both", () => send("keep"))];
        if (result.replaceable)
          choices.push(button("Replace", () => send("replace", result.revision)));
        question("Already in shared/ — " + result.conflicts.join(", ") + ". " +
          (result.replaceable ? "Keep both adds a number to your copy." :
            "Keeping both protects existing files and local edits."), ...choices);
        return;
      }
      if (!response.ok) {
        status(result.error, 12000);
        box.remove();
        return;
      }
      box.remove();
      if (publish) {
        if (!$("space-panel").hidden) await showSpace();
      } else {
        names.forEach((name, i) => copies.set(name, result.published[i]));
        if (!$("file-panel").hidden) await showFiles();
      }
      status("Shared in " + $("space-name").textContent + " — " + result.published.join(", ") + ". Others can refresh Space to see changes.", 9000);
    } catch {
      status("Couldn’t confirm sharing. Check Space before retrying.", 12000);
      box.remove();
    }
  }
  document.querySelector(".share-confirm")?.remove();
  anchor.parentElement.after(box);
  const title = publish ? "Publish changes to " : "Share a copy of ";
  question(title + names.join(", ") + " with everyone in " + $("space-name").textContent +
    "? Everyone can read and edit the shared copy." + (publish ? "" : " Your original stays private."),
    button(publish ? "Publish" : "Share with space", () => send(publish ? "publish" : "copy")));
}

function newTab(href, label) {
  const link = document.createElement("a");
  link.href = href;
  link.target = "_blank";
  link.rel = "noopener";
  link.textContent = label;
  return link;
}

function editorLink(file, label) {
  const folder = "/workspace/projects";
  const uri = `vscode-remote://${location.host}${folder}/${file}`;
  const payload = JSON.stringify([["openFile", uri]]);
  return newTab("/editor/?" + new URLSearchParams({ folder, payload }), label);
}

function notebookLink(file) {
  return newTab("/notebook.html#" + file, "Open in Livebook ↗");
}

function browserFile(path) {
  return /\.(pdf|djvu|djv|png|jpe?g|gif|webp|avif|mp3|wav|mp4|webm|ogg|epub|docx?|odt|xlsx?|pptx?)$/i.test(path);
}

function addFile(list, label, path, sharing) {
  const edited = sharing?.edited?.includes(label), removed = sharing?.removed?.includes(label);
  const item = document.createElement("li");
  const file = path.split("/").map(encodeURIComponent).join("/");
  if (!removed && browserFile(path)) {
    item.append(newTab("/view/" + file, label));
  } else if (host || removed || sharing) {
    item.textContent = label;
  } else {
    item.append(editorLink(file, label));
  }
  const actions = document.createElement("div");
  actions.className = "actions";
  function download(route, text) {
    const link = document.createElement("a");
    link.href = "/" + route + "/" + file;
    link.download = path.split("/").pop();
    link.textContent = text;
    link.setAttribute("aria-label", text + " " + label);
    actions.append(link);
  }
  if (!host && !removed && path.toLowerCase().endsWith(".livemd")) {
    actions.append(notebookLink(file));
  }
  if (!host && sharing && !removed && !browserFile(path)) actions.prepend(editorLink(file, "Open in Editor ↗"));
  if (edited) item.append(removed ? " · Deleted locally" : " · Local changes");
  if (!removed) download("download", "Download");
  if (edited) download("published", "Download published copy");
  if (!host && !label.startsWith(".")) {
    if (!sharing) {
      if (recent.includes(label)) item.classList.add("recent");
      const copy = copies.get(label);
      if (copy) {
        item.append(" · Shared");
        const shared = "shared/" + encodeURIComponent(copy);
        const view = browserFile(copy) ? newTab("/view/" + shared, "View shared copy") : editorLink(shared, "View shared copy");
        view.title = "Open shared/" + copy;
        actions.append(view);
      }
      actions.append(button(copy ? "Share again" : "Share", e => share([label], e.currentTarget)));
    } else if (edited && !removed) {
      actions.append(button("Publish changes", e => share([label], e.currentTarget, true)));
    }
  }
  if (actions.childElementCount) item.append(actions);
  list.append(item);
}
function showPeople(info) {
  $("space-title").textContent = info.space;
  $("space-members").textContent = `Host: ${info.host}`;
  $("guests").replaceChildren();
  $("guest-heading").hidden = !(host && info.guests?.length);
  if (host && info.guests?.length) {
    for (const guest of info.guests) {
      const item = document.createElement("li");
      item.textContent = `${guest.name} (@${guest.login}) · ${guest.state}`;
      $("guests").append(item);
    }
  } else $("space-members").append(`. Guests: ${info.members.join(", ") || "none yet"}.`);
  $("progress").hidden = !info.progress;
  $("progress").textContent = info.progress || "";
}
function showProvers(info) {
  const list = $("provers");
  list.replaceChildren();
  for (const { engine, provider, version, name, state } of info.provers || []) {
    const item = document.createElement("li");
    const title = engines[engine];
    const release = version?.startsWith(title) ? version : [title, version].filter(Boolean).join(" ");
    const where = { fly: "Fly", hetzner: "Hetzner", hpc: "HPC" }[provider];
    const label = name && name !== provider ? name : "";
    item.textContent = [release, where || (provider !== "default" && provider), label, state].filter(Boolean).join(" · ");
    list.append(item);
  }
  if (!list.childElementCount)
    list.textContent = !info.provers ? "Couldn’t load the prover list."
      : host ? "Ask your assistant to set up a prover." : "No remote prover configured yet.";
}
async function showSpace(refreshed = false) {
  const list = $("shared-files-list"), message = $("shared-files-status"), current = selection;
  clearTimeout(spaceTimer);
  try {
    const info = await spaceInfo("/space-info");
    if (current !== selection) return;
    showPeople(info);
    showProvers(info);
    if (host && info.progress) spaceTimer = setTimeout(() => showSpace(), 3000);
    const sharing = info.sharing;
    list.replaceChildren();
    $("refresh").hidden = host;
    if (sharing.state === "not_synced") {
      message.textContent = "Refresh to get your first copy.";
    } else if (sharing.state === "ready") {
      message.textContent = (refreshed ? "Shared files refreshed. " : "") + "Published in this space.";
      for (const [name, { count, edited }] of Object.entries(sharing.folders || {})) {
        const item = document.createElement("li");
        item.textContent = `${name}/ · ${count} ${count === 1 ? "file" : "files"}`;
        if (edited) item.append(` · ${edited} changed locally`);
        list.append(item);
      }
      for (const file of sharing.files)
        addFile(list, file, "shared/" + file, sharing);
      if (!list.childElementCount) list.textContent = "No shared files yet.";
    } else message.textContent = "Could not list shared files.";
  } catch {
    if (current !== selection) return;
    $("space-members").textContent = "Space information unavailable. Reopen Space to retry.";
    $("guests").replaceChildren();
    $("provers").replaceChildren();
    list.replaceChildren();
    message.textContent = "Could not list shared files.";
  }
}
$("space-details").onclick = () => {
  if (toggle("space-panel")) {
    $("shared-files-status").textContent = "Loading shared files…";
    showSpace();
  }
};
$("refresh").onclick = async () => {
  $("refresh").disabled = true;
  $("shared-files-status").textContent = "Fetching shared files…";
  try {
    const r = await fetch("/refresh-shared", { method: "POST", headers: { "X-PF-Refresh": "1" } });
    if (!r.ok) throw Error();
    if (!$("space-panel").hidden) await showSpace(true);
  } catch {
    $("shared-files-status").textContent = "Couldn’t refresh. Ask your assistant to check the connection and any conflicting edits.";
  } finally {
    $("refresh").disabled = false;
  }
};
async function showFiles() {
  if ($("file-panel").hidden) return;
  const list = $("files-list"), latest = $("recent-files"), current = ++selection;
  list.replaceChildren();
  latest.replaceChildren();
  try {
    const response = await fetch("/files", { cache: "no-store" });
    if (!response.ok) throw Error();
    const files = (await response.json()).map(path => path.slice("uploads/".length));
    if (current !== selection) return;
    const names = recent.filter(n => !n.startsWith(".") && !copies.has(n) && files.includes(n));
    if (recent.length) latest.append("Imported " + recent.length + (recent.length === 1 ? " file" : " files"));
    if (!host && names.length > 1)
      latest.append(button(names.length === 2 ? "Share both" : "Share all " + names.length, e => share(names, e.currentTarget)));
    for (const file of files.sort((a, b) => recent.includes(b) - recent.includes(a)))
      addFile(list, file, "uploads/" + file);
    if (!files.length) list.textContent = "No files imported yet.";
  } catch {
    if (current === selection) list.textContent = "Could not list imported files.";
  }
}
$("list-files").onclick = () => {
  if (toggle("file-panel")) { recent = []; showFiles(); }
};
async function tokens() {
  const list = $("tokens-list");
  list.replaceChildren();
  try {
    const response = await fetch("/tokens", { cache: "no-store" });
    if (!response.ok) throw Error();
    for (const token of await response.json()) {
      const li = document.createElement("li"),
        remove = document.createElement("button");
      const provider = { openrouter: "OpenRouter", openai: "OpenAI", anthropic: "Anthropic",
        "amazon-bedrock": "Amazon Bedrock", deepseek: "DeepSeek" }[token.purpose.toLowerCase()];
      const label = token.kind === "AI provider" ? provider || token.purpose || token.kind
        : [token.kind, token.purpose].filter(Boolean).join(" · ");
      li.textContent = `${label} · ${token.id}`;
      remove.textContent = "Remove";
      remove.setAttribute(
        "aria-label",
        "Remove " + token.kind + " " + token.id,
      );
      remove.onclick = async () => {
        remove.disabled = true;
        const r = await fetch("/tokens/" + token.id, {
          method: "DELETE",
          headers: { "X-PF-Token": "1" },
        }).catch(() => null);
        if (r?.ok) tokens();
        else {
          remove.disabled = false;
          status("Could not remove the saved copy. Please retry.");
        }
      };
      li.append(remove);
      list.append(li);
    }
    if (!list.childElementCount) list.textContent = "No saved tokens.";
  } catch {
    list.textContent = "Could not list saved tokens.";
  }
}
$("secret").onclick = () => {
  if (toggle("vault")) tokens();
};
$("kind").onchange = () => {
  const ssh = $("kind").value === "SSH key";
  const ai = $("kind").value === "AI provider";
  $("purpose-label").textContent = ai ? "Provider or label" : "Purpose";
  $("purpose").placeholder = ai ? "e.g. OpenRouter" : "e.g. Isabelle app";
  $("purpose").setAttribute("list", ai ? "providers" : "");
  $("single").hidden = $("value").disabled = ssh;
  $("ssh").hidden = !ssh;
  $("value").value = $("key-text").value = $("key-file").value = "";
};
$("key-file").onchange = () => {
  if ($("key-file").files.length) $("key-text").value = "";
};
$("key-text").oninput = () => ($("key-file").value = "");
$("credential").onsubmit = async (event) => {
  event.preventDefault();
  const submit = event.target.querySelector("button"),
    batch = batchId();
  submit.disabled = true;
  try {
    const kind = $("kind").value;
    const value = kind === "SSH key"
      ? $("key-file").files[0] || $("key-text").value.trim()
      : $("value").value.trim();
    if (!value) return status("Choose a key file or paste a value first.");
    const purpose = $("purpose").value.trim();
    await uploadFile(batch, "token", value, {
      "X-PF-Token": "1",
      "X-PF-Kind": encodeURIComponent(kind),
      "X-PF-Purpose": encodeURIComponent(purpose),
    });
    $("value").value = $("key-text").value = $("key-file").value = "";
    $("purpose").value = "";
    await tokens();
    status(
      `Saved ${purpose || kind}. You can ask the assistant to use it by name.`,
      12000,
    );
  } catch {
    status("Could not save the token. Please try again.");
  } finally {
    submit.disabled = false;
  }
};
$("space").onclick = async () => {
  if (!toggle("invites")) return;
  const current = selection,
    people = $("people");
  people.replaceChildren();
  try {
    const [response, info] = await Promise.all([
      fetch("/space/people.json", { cache: "no-store" }),
      spaceInfo().catch(() => null),
    ]);
    if (!response.ok && response.status !== 404) throw Error();
    const names = response.status === 404 ? [] : await response.json();
    if (current !== selection) return;
    for (const name of names) {
      const button = document.createElement("button");
      const person = info?.guests?.find(g => g.login === name)?.name;
      button.textContent = person ? `${person} (@${name})` : name;
      button.onclick = async () => {
        $("parts").replaceChildren();
        for (const option of people.children) option.setAttribute("aria-pressed", "false");
        if (selected === name) {
          selection++;
          selected = null;
          preview.textContent = "";
          $("copy").hidden = $("send").hidden = true;
          return;
        }
        selected = name;
        button.setAttribute("aria-pressed", "true");
        const request = ++selection;
        preview.textContent = "Loading…";
        $("copy").hidden = $("send").hidden = true;
        const reply = await fetch(
          "/space/" + encodeURIComponent(name) + ".txt",
          { cache: "no-store" },
        ).catch(() => null);
        const body = reply?.ok
          ? await reply.text().catch(() => null)
          : null;
        if (request !== selection) return;
        preview.replaceChildren();
        for (const part of (body || "Invitation unavailable.").split(/(https:\/\/[^\s<>]+)/g)) {
          if (part.startsWith("https://")) {
            const link = newTab(part, part);
            link.rel = "noopener noreferrer";
            preview.append(link);
          } else preview.append(part);
        }
        if (body) {
          for (const [label, pattern] of [
            ["link", /^ProofFriends chat: (https:\/\/\S+)/m],
            ["username", /^Username: (\S+)/m],
            ["password", /^Password: (\S+)/m],
          ]) {
            const value = body.match(pattern)?.[1];
            if (!value) continue;
            const action = document.createElement("button");
            action.textContent = "Copy " + label;
            action.onclick = () => copyText(value, action);
            $("parts").append(action);
          }
        }
        $("copy").hidden = !body;
        $("copy").textContent = "Copy invitation";
        $("send").hidden = !body || !navigator.share;
      };
      people.append(button);
    }
    if (!names.length)
      people.textContent = "Ask the assistant to invite someone first.";
  } catch {
    people.textContent = "Could not load invitations. Try again.";
  }
};
async function copyText(value, button) {
  if (button.textContent === "Copied") return;
  const label = button.textContent, current = selection;
  try {
    await navigator.clipboard.writeText(value);
    if (current !== selection) return;
    button.textContent = "Copied";
    setTimeout(() => { if (button.textContent === "Copied") button.textContent = label; }, 1800);
    return true;
  } catch {
    status("Copy unavailable. Select the text and copy it manually.");
  }
}
$("copy").onclick = () => copyText(preview.textContent, $("copy"));
$("send").onclick = () =>
  navigator.share({ text: preview.textContent }).catch(error => {
    if (error.name !== "AbortError") status("Couldn’t share. Try copying the invitation.");
  });
$("help").onclick = () => toggle("guide");
$("workspace-scope").textContent = host
  ? "Includes space settings and shared files. Saved credentials and invitations are excluded. Keep Sprites and cloud tokens, SSH keys and guest invitations separately for recovery. Each guest downloads their own workspace."
  : "Includes your local copy of shared files. Saved logins and prover credentials are excluded. Restoring won’t publish changes.";
$("restore").onclick = () => $("archive").click();
$("archive").onchange = async () => {
  const file = $("archive").files[0];
  $("archive").value = "";
  if (!file || !confirm(`Restore ${file.name}? This replaces matching project folders, chat and settings. Current logins stay in place. Only restore your own ZIP.`)) return;
  const message = $("restore-status");
  $("restore").disabled = true;
  message.textContent = "Restoring your workspace…";
  try {
    const response = await fetch("/workspace.zip", {
      method: "POST", headers: { "X-PF-Restore": "1" }, body: file
    });
    message.textContent = await response.json();
    if (response.ok) refreshWelcome();
  } catch {
    message.textContent = "Couldn’t confirm the restore. Check your connection and try again.";
  } finally {
    $("restore").disabled = false;
  }
};
const frame = document.querySelector("iframe");
const workspaceId = document.body.dataset.workspace;
async function openChat() {
  const startup = $("startup"), message = startup.querySelector("span");
  startup.hidden = false;
  $("retry").hidden = true;
  message.textContent = "Opening your project…";
  const deadline = AbortSignal.timeout(15000);
  try {
    let response;
    for (let attempt = 0; attempt < 12; attempt++) {
      response = await fetch("/api/location", { signal: deadline }).catch(() => null);
      if (response?.ok || deadline.aborted) break;
      await new Promise((resolve) => setTimeout(resolve, 1000));
    }
    if (!response?.ok) throw Error();
    const directory = "/workspace/projects";
    const url = new URL("/chat/", location.origin);
    url.searchParams.set("directory", directory);
    try {
      const query = new URLSearchParams({ directory, parentID: "null", archived: "false", order: "desc", limit: "1" });
      const response = await fetch("/api/session?" + query, { signal: AbortSignal.timeout(3000) });
      if (response.ok) {
        const session = (await response.json()).data?.[0];
        if (session?.id) url.searchParams.set("session", session.id);
      }
    } catch {}
    frame.hidden = !$("welcome").hidden;
    frame.src = url.pathname + url.search;
    try {
      localStorage.setItem("pf-welcome", workspaceId);
    } catch {}
    startup.hidden = true;
  } catch {
    message.textContent = "Chat hasn’t started yet. Try again.";
    $("retry").hidden = false;
  }
}
$("retry").onclick = openChat;
$("home").onclick = () => {
  closePanels(false);
  result.hidden = frame.hidden = true;
  $("welcome").hidden = false;
  $("welcome").scrollTop = 0;
  if (frame.hasAttribute("src")) $("begin").textContent = host ? "Return to administration chat" : "Return to chat";
  $("begin").focus({ preventScroll: true });
  refreshWelcome();
};
$("begin").onclick = () => {
  $("welcome").hidden = true;
  if (frame.hasAttribute("src")) frame.hidden = false;
  else if ($("startup").hidden) openChat();
  else if (!$("retry").hidden) $("retry").focus();
};
let returning = false;
try {
  returning = workspaceId && localStorage.getItem("pf-welcome") === workspaceId;
} catch {}
if (returning) openChat();
else $("welcome").hidden = false;
