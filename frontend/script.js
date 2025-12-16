document.addEventListener("DOMContentLoaded", () => {
  const chatBox = document.getElementById("chat-box");
  const promptInput = document.getElementById("prompt");
  const generateBtn = document.getElementById("generate");
  const viewMemoryBtn = document.getElementById("viewMemory");
  const clearBtn = document.getElementById("clear");

  function addMessage(role, html) {
    const msg = document.createElement("div");
    msg.classList.add("message", role);
    msg.innerHTML = html;
    chatBox.appendChild(msg);
    chatBox.scrollTop = chatBox.scrollHeight;
  }

  // Generate Recipes or Substitutes
  generateBtn.addEventListener("click", async () => {
    const prompt = promptInput.value.trim();
    if (!prompt) return;

    addMessage("user", `<div class="bubble user-bubble">${prompt}</div>`);
    promptInput.value = "";
    addMessage("ai", `<div class="bubble ai-bubble thinking">⏳ Thinking...</div>`);

    try {
      const response = await fetch("http://127.0.0.1:5000/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ prompt })
      });

      const data = await response.json();
      chatBox.lastChild.remove(); // remove "thinking"

      if (data.response) {
        const res = data.response;

        // 🥘 Case 1: Recipes (Array)
        if (Array.isArray(res)) {
          const cards = res.map(recipe => {
            const image = recipe.image || "https://via.placeholder.com/300x200?text=No+Image";
            const title = recipe.title || "Untitled Recipe";
            const time = recipe.readyInMinutes || recipe.time || "N/A";
            const ingredients = recipe.extendedIngredients
              ? recipe.extendedIngredients.map(i => i.original).slice(0, 5).join(", ")
              : recipe.ingredients
                ? recipe.ingredients.slice(0, 5).join(", ")
                : "No ingredients listed";
            const healthScore = recipe.healthScore ? `${recipe.healthScore}/100` : "N/A";
            const source = recipe.sourceUrl
              ? `<a href="${recipe.sourceUrl}" target="_blank">View Recipe ↗</a>`
              : "";

            return `
              <div class="recipe-card">
                <img src="${image}" alt="${title}" class="recipe-img" />
                <div class="recipe-content">
                  <h3>${title}</h3>
                  <p><strong>⏱ Time:</strong> ${time} mins</p>
                  <p><strong>🥦 Health Score:</strong> ${healthScore}</p>
                  <p><strong>Ingredients:</strong> ${recipe.ingredients ? recipe.ingredients.join(", ") : "N/A"}</p>
${recipe.summary ? `<p class="summary">${recipe.summary}</p>` : ""}

                  ${source}
                </div>
              </div>
            `;
          }).join("");
          addMessage("ai", `<div class="recipe-grid">${cards}</div>`);
        }

        // 🧀 Case 2: Ingredient Substitutes
        else if (res.ingredient && res.substitutes) {
          const subs = res.substitutes.join(", ");
          addMessage("ai", `
            <div class="substitute-card">
              <h3>Substitutes for <span>${res.ingredient}</span></h3>
              <p>${subs}</p>
            </div>
          `);
        }

        // 🗣️ Case 3: Text fallback
        else {
          addMessage("ai", `<div class="bubble ai-bubble">${res}</div>`);
        }

      } else {
        addMessage("ai", `<div class="bubble ai-bubble error">❌ ${data.error || "Unknown error"}</div>`);
      }
    } catch {
      chatBox.lastChild.remove();
      addMessage("ai", `<div class="bubble ai-bubble error">⚠️ Failed to connect to backend.</div>`);
    }
  });

  // 🧠 View Memory
  viewMemoryBtn.addEventListener("click", async () => {
    addMessage("ai", `<div class="bubble ai-bubble">🧠 Fetching memory...</div>`);
    try {
      const response = await fetch("http://127.0.0.1:5000/memory");
      const data = await response.json();
      chatBox.lastChild.remove();

      if (data.memory && data.memory.length > 0) {
        const formatted = data.memory.map(m => `
          <div class="memory-entry">
            <strong>${m.role}:</strong> ${m.content}
          </div>
        `).join("");
        addMessage("ai", `<div class="memory-panel">${formatted}</div>`);
      } else {
        addMessage("ai", `<div class="bubble ai-bubble">🧹 Memory is empty.</div>`);
      }
    } catch {
      chatBox.lastChild.remove();
      addMessage("ai", `<div class="bubble ai-bubble error">⚠️ Failed to load memory.</div>`);
    }
  });

  // 🧹 Clear Memory
  clearBtn.addEventListener("click", async () => {
    try {
      await fetch("http://127.0.0.1:5000/clear", { method: "POST" });
      addMessage("ai", `<div class="bubble ai-bubble cleared">🧹 Memory cleared.</div>`);
    } catch {
      addMessage("ai", `<div class="bubble ai-bubble error">⚠️ Failed to clear memory.</div>`);
    }
  });
});
