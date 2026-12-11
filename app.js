"use strict";

const number = new Intl.NumberFormat("fa-IR");
const products = [
  { name: "Keyboard", price: 80, stock: 4 },
  { name: "Mouse", price: 25, stock: 0 },
  { name: "Monitor", price: 220, stock: 2 },
  { name: "Notebook", price: 8, stock: 9 },
  { name: "Pen", price: 3, stock: 12 },
  { name: "Gift Card", price: 50, stock: 5 }
];

const price = document.querySelector("#price");
const sort = document.querySelector("#sort");
const stock = document.querySelector("#stock");
const rows = document.querySelector("#lab-results");
const labCode = document.querySelector("#lab-code");

function highlight(element, code) {
  const tokens = /\/\/[^\n]*|"(?:\\.|[^"\\])*"|\b(?:var|new|int|decimal|bool|static|return|using|record|foreach|in|if|true|false|null|from|where|select|orderby|join|on|equals|into|delegate)\b|\b\d+(?:\.\d+)?m?\b/g;
  const content = document.createDocumentFragment();
  let cursor = 0;

  for (const match of code.matchAll(tokens)) {
    const value = match[0];
    content.append(code.slice(cursor, match.index));
    const token = document.createElement("span");
    if (value.startsWith("//")) token.className = "token-comment";
    else if (value.startsWith('"')) token.className = "token-string";
    else if (/^\d/.test(value)) token.className = "token-number";
    else token.className = "token-keyword";
    token.textContent = value;
    content.append(token);
    cursor = match.index + value.length;
  }

  content.append(code.slice(cursor));
  element.replaceChildren(content);
}

function renderLab() {
  const minPrice = Number(price.value);
  const descending = sort.value === "desc";
  const result = products.filter(product =>
    product.price >= minPrice && (!stock.checked || product.stock > 0)
  );
  result.sort((a, b) => descending ? b.price - a.price : a.price - b.price);

  document.querySelector("#price-value").textContent = number.format(minPrice);
  document.querySelector("#match-count").textContent = result.length
    ? number.format(result.length) + " محصول از " + number.format(products.length)
    : "محصولی با این شرایط پیدا نشد.";

  const condition = "p.Price >= " + minPrice + "m" + (stock.checked ? " && p.Stock > 0" : "");
  const orderBy = descending ? "OrderByDescending" : "OrderBy";
  highlight(labCode, [
    "var result = products",
    "    .Where(p => " + condition + ")",
    "    ." + orderBy + "(p => p.Price)",
    "    .ToList();"
  ].join("\n"));

  rows.replaceChildren(...result.map(product => {
    const row = document.createElement("tr");
    const name = row.insertCell();
    name.dir = "ltr";
    name.textContent = product.name;
    row.insertCell().textContent = number.format(product.price);
    row.insertCell().textContent = number.format(product.stock);
    return row;
  }));
}

price.addEventListener("input", renderLab);
sort.addEventListener("change", renderLab);
stock.addEventListener("change", renderLab);
renderLab();

const search = document.querySelector("#search");
const sidebar = document.querySelector(".sidebar");
const navLinks = Array.from(sidebar.querySelectorAll("nav a"));
const searchCount = document.querySelector("#search-count");
const lessons = Array.from(document.querySelectorAll(".lesson"));

function normalize(text) {
  return text.toLowerCase().normalize("NFKC")
    .replace(/ي/g, "ی").replace(/ك/g, "ک").replace(/\u200c/g, " ")
    .replace(/\s+/g, " ").trim();
}

const searchable = lessons.map(lesson => normalize(lesson.textContent));
function filterLessons() {
  const query = normalize(search.value);
  let matches = 0;
  lessons.forEach((lesson, index) => {
    const visible = searchable[index].includes(query);
    lesson.hidden = !visible;
    navLinks[index].hidden = !visible;
    if (visible) matches++;
  });

  for (const group of sidebar.querySelectorAll(".nav-group")) {
    let link = group.nextElementSibling;
    let visible = false;
    while (link?.matches("a")) {
      visible ||= !link.hidden;
      link = link.nextElementSibling;
    }
    group.hidden = !visible;
  }

  document.querySelector("#no-results").hidden = matches !== 0;
  searchCount.hidden = !query;
  searchCount.textContent = number.format(matches) + " بخش پیدا شد";
}

function showHashLesson() {
  const identifier = location.hash.slice(1);
  const target = document.getElementById(identifier);
  if (target?.matches(".lesson") && target.hidden) {
    search.value = "";
    filterLessons();
    target.scrollIntoView();
  }
  for (const link of navLinks) {
    if (link.hash === location.hash) link.setAttribute("aria-current", "location");
    else link.removeAttribute("aria-current");
  }
}

search.addEventListener("input", filterLessons);
window.addEventListener("hashchange", showHashLesson);
document.addEventListener("click", event => {
  const link = event.target.closest("a[href^='#']");
  if (link && link.hash === location.hash) showHashLesson();
});
showHashLesson();

const announcement = document.querySelector("#announcement");
document.querySelectorAll(".snippet").forEach(snippet => {
  const code = snippet.querySelector("code");
  const button = snippet.querySelector(".copy");
  highlight(code, code.textContent);

  let reset;
  button.addEventListener("click", async () => {
    clearTimeout(reset);
    try {
      await navigator.clipboard.writeText(code.textContent);
      button.textContent = "کپی شد";
    } catch {
      const selection = window.getSelection();
      const range = document.createRange();
      range.selectNodeContents(code);
      selection.removeAllRanges();
      selection.addRange(range);
      button.textContent = "متن انتخاب شد";
    }
    announcement.textContent = button.textContent;
    reset = setTimeout(() => {
      button.textContent = "کپی کد";
      announcement.textContent = "";
    }, 1800);
  });
});
