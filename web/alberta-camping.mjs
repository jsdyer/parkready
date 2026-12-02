const form = document.querySelector("#camp-cost");
const adults = document.querySelector("#camp-adults");
const nights = document.querySelector("#camp-nights");

function update() {
  const count = Number(adults.value);
  const length = Number(nights.value);
  const pass = Number(length <= 3 ? form.dataset.short : form.dataset.annual);
  for (const row of document.querySelectorAll("[data-nightly]")) {
    const nightly = Number(row.dataset.nightly);
    row.querySelector("[data-amount]").textContent = "$" + (nightly ? nightly * length : pass * count);
  }
  document.querySelector("#camp-example").textContent =
    count + (count === 1 ? " adult needing a pass" : " adults needing passes") +
    " · " + length + (length === 1 ? " night" : " nights") + " · 1 campsite";
}
form.hidden = false;
form.addEventListener("change", update);
update();
