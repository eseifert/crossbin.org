// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.

// The button that switches between the colours of the system, light and dark.
// templates/scheme.js applies the stored choice before the page appears.

const NEXT = { system: "light", light: "dark", dark: "system" };

const meta = document.querySelector('meta[name="color-scheme"]');
const button = document.querySelector("#theme");
const status = button.nextElementSibling;
const systemIsDark = matchMedia("(prefers-color-scheme: dark)");
let choice = meta.content in NEXT ? meta.content : "system";

function show() {
  meta.content = choice === "system" ? "light dark" : choice;
  button.dataset.theme = choice;
  const now = systemIsDark.matches ? "dark" : "light";
  const name = choice === "system" ? `system, now ${now}` : choice;
  button.ariaLabel = `Theme: ${name}`;
  button.querySelector(".tip").textContent = button.ariaLabel;
}

button.addEventListener("click", () => {
  choice = NEXT[choice];
  show();
  status.textContent = button.ariaLabel;
  try {
    if (choice === "system") localStorage.removeItem("theme");
    else localStorage.setItem("theme", choice);
  } catch {
    // Without storage, the choice lasts until the next page.
  }
});

// Another tab may change it.
addEventListener("storage", (event) => {
  if (event.key !== "theme" && event.key !== null) return;
  choice = event.newValue in NEXT ? event.newValue : "system";
  show();
});
systemIsDark.addEventListener("change", show);

show();
button.hidden = false;
