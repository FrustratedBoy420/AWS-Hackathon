import { t, dish } from "./locale.js";
import { el, button, forWriting, silence } from "./recipe.js";

const $ = id => document.getElementById(id);
const dialog = $("writer");
const list = $("written-steps");
const fields = [
  ["method", "instruction"], ["ingredient", "ingredientName"],
  ["amount", "measure"], ["cue", "cueOptional"]
];

function renumber() {
  Array.from(list.children).forEach((row, i) => {
    row.querySelector("legend").textContent = t("step") + " " + (i + 1);
    const [up, down, remove] = row.querySelectorAll("button");
    up.disabled = !i;
    down.disabled = i === list.childElementCount - 1;
    remove.disabled = list.childElementCount === 1;
  });
  $("add-step").disabled = list.childElementCount >= 100;
}

function addRow(values = {}) {
  const row = el("fieldset");
  row.append(el("legend"));
  if (values.phase === "planned") row.append(el("p", t("planned"), "err"));
  for (const [key, label] of fields) {
    const wrapper = el("label", t(label));
    const input = el(["method", "cue"].includes(key) ? "textarea" : "input");
    if (input.tagName === "INPUT") input.type = "text";
    else input.rows = 2;
    input.name = key;
    input.required = key === "method";
    input.maxLength = input.type === "text" ? 100 : 1000;
    input.dir = "auto";
    input.value = values[key] || "";
    wrapper.append(input);
    row.append(wrapper);
  }
  const actions = el("div", null, "row");
  function move(down) {
    if (down) row.nextElementSibling.after(row);
    else row.previousElementSibling.before(row);
    renumber();
    row.querySelector("textarea").focus();
  }
  actions.append(button(t("moveUp"), () => move(false)), button(t("moveDown"), () => move(true)),
    button(t("removeStep"), () => {
      const next = row.nextElementSibling || row.previousElementSibling;
      row.remove();
      renumber();
      next.querySelector("textarea").focus();
    }, "danger"));
  row.append(actions);
  list.append(row);
  return row;
}

export function writeRecipe(data = null) {
  silence();
  $("writer-heading").textContent = t(data ? "writeCopy" : "writeNew");
  $("writer-title").value = data?.state.dish ? dish(data.state.dish, data.mode) : "";
  $("unfinished").checked = data?.status === "incomplete";
  $("writer-error").hidden = true;
  const ref = $("writer-reference");
  ref.open = false;
  const sources = ref.querySelector("ol");
  sources.replaceChildren();
  if (data && data.mode !== "written") {
    for (const entry of data.evidence) {
      if (entry.source === "cook" && !entry.id.includes(".")) {
        const line = el("li", entry.text);
        line.dir = "auto";
        sources.append(line);
      }
    }
  }
  ref.hidden = !sources.children.length;
  list.replaceChildren();
  for (const step of data?.state.steps || []) addRow(forWriting(step, data));
  if (!list.children.length) addRow();
  renumber();
  dialog.showModal();
  dialog.scrollTop = 0;
  $("writer-title").focus();
}

export function initWriter(create) {
  $("write-new").onclick = () => writeRecipe();
  $("write-cancel").onclick = () => dialog.close();
  dialog.oncancel = e => { if ($("write-review").disabled) e.preventDefault(); };
  dialog.onclose = () => {
    list.replaceChildren();
    $("writer-reference").querySelector("ol").replaceChildren();
    $("writer-title").value = "";
  };
  $("add-step").onclick = () => {
    const row = addRow();
    renumber();
    row.querySelector("textarea").focus();
  };
  $("writer-form").onsubmit = async event => {
    event.preventDefault();
    const error = $("writer-error");
    function fail(key, field) {
      error.textContent = t(key);
      error.hidden = false;
      field?.focus();
    }
    const title = $("writer-title").value.trim();
    if (!title) return fail("writeError", $("writer-title"));
    const steps = [];
    for (const row of list.children) {
      const step = Object.fromEntries(fields.map(([key]) => [key, row.elements[key].value.trim()]));
      if (!step.method) return fail("writeError", row.elements.method);
      if (step.amount && !step.ingredient) return fail("needIngredient", row.elements.ingredient);
      steps.push(step);
    }
    const payload = {title, steps, incomplete: $("unfinished").checked};
    error.hidden = true;
    const form = $("writer-form");
    form.inert = true;
    $("write-review").disabled = true;
    try {
      await create(payload);
      dialog.close();
    } catch { fail("writeError"); }
    finally {
      form.inert = false;
      $("write-review").disabled = false;
    }
  };
}
