"use strict";
const display = document.getElementById("status");
async function update(fixture) {
  try {
    const response = fixture
      ? await fetch("/lab-api/cases/" + encodeURIComponent(fixture), {
          method: "POST",
          headers: {"X-Phone-Lab": "synthetic"},
        })
      : await fetch("/lab-api/totals");
    if (!response.ok) throw new Error("Lab request failed");
    const data = await response.json();
    const counts = fixture ? data.totals : data;
    const last = fixture ? (data.valid ? "Last case: valid. " : "Last case: invalid. ") : "";
    display.textContent = last + "Valid: " + counts.valid + "; invalid: " + counts.invalid + ".";
  } catch {
    display.textContent = "The lab is unavailable. Check the local services.";
  }
}
for (const button of document.querySelectorAll("button[data-case]")) {
  button.addEventListener("click", async () => {
    button.disabled = true;
    await update(button.dataset.case);
    button.disabled = false;
  });
}
update();
