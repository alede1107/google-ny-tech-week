document.addEventListener("DOMContentLoaded", () => {
  const cookBtn = document.getElementById("cook-btn");
  const resetBtn = document.getElementById("reset-btn");
  const errorCloseBtn = document.getElementById("error-close-btn");
  const ingredientsInput = document.getElementById("ingredients-input");

  const mainWindow = document.getElementById("main-window");
  const downloadWindow = document.getElementById("download-window");
  const recipeWindow = document.getElementById("recipe-window");
  const errorWindow = document.getElementById("error-window");

  const progressFill = document.getElementById("progress-fill");
  const downloadStatus = document.getElementById("download-status");
  const errorMsg = document.getElementById("error-msg");

  let progressInterval;

  cookBtn.addEventListener("click", async () => {
    const text = ingredientsInput.value.trim();
    if (text.length < 3) {
      showError("Please enter some ingredients to cook with.");
      return;
    }

    startLoading();

    try {
      const response = await fetch("/api/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ingredients: text })
      });

      if (!response.ok) {
        const errData = await response.json();
        throw new Error(errData.detail || "Unknown error occurred.");
      }

      const data = await response.json();
      finishLoading(data);
    } catch (err) {
      console.error(err);
      stopLoadingError(err.message);
    }
  });

  resetBtn.addEventListener("click", () => {
    recipeWindow.style.display = "none";
    ingredientsInput.value = "";
    mainWindow.classList.remove("loading");
    ingredientsInput.disabled = false;
    cookBtn.disabled = false;
  });

  errorCloseBtn.addEventListener("click", () => {
    errorWindow.style.display = "none";
    mainWindow.classList.remove("loading");
    ingredientsInput.disabled = false;
    cookBtn.disabled = false;
  });

  function startLoading() {
    ingredientsInput.disabled = true;
    cookBtn.disabled = true;
    mainWindow.classList.add("loading");
    downloadWindow.style.display = "flex";
    recipeWindow.style.display = "none";
    errorWindow.style.display = "none";

    let pct = 0;
    progressFill.style.width = "0%";
    downloadStatus.innerText = "Download... 0%";

    progressInterval = setInterval(() => {
      // Simulate fake download progress up to ~95%
      if (pct < 95) {
        pct += Math.floor(Math.random() * 10) + 1;
        if (pct > 95) pct = 95;
        progressFill.style.width = pct + "%";
        downloadStatus.innerText = `Download... ${pct}%`;
      }
    }, 400);
  }

  function finishLoading(data) {
    clearInterval(progressInterval);
    progressFill.style.width = "100%";
    downloadStatus.innerText = "Download... 100%";

    setTimeout(() => {
      downloadWindow.style.display = "none";
      renderRecipe(data);
      recipeWindow.style.display = "flex";
    }, 500);
  }

  function stopLoadingError(msg) {
    clearInterval(progressInterval);
    downloadWindow.style.display = "none";
    errorMsg.innerText = `!! SYSTEM HICCUP — ${msg.toLowerCase()} ?`;
    errorWindow.style.display = "flex";
  }

  function renderRecipe(data) {
    document.getElementById("dish-img").src = data.imageB64;
    document.getElementById("recipe-title").innerText = data.title;
    document.getElementById("recipe-time").innerText = data.cookingTime || "15 mins";
    document.getElementById("recipe-servings").innerText = data.servings || "1 serving";
    document.getElementById("recipe-cyber-intro").innerText = data.cyberIntro || "✦ ready for cooking ✦";

    const ingList = document.getElementById("recipe-ingredients-list");
    ingList.innerHTML = "";
    (data.ingredients || []).forEach(ing => {
      const li = document.createElement("li");
      li.innerText = ing;
      ingList.appendChild(li);
    });

    const stepList = document.getElementById("recipe-instructions-list");
    stepList.innerHTML = "";
    (data.instructions || []).forEach(step => {
      const li = document.createElement("li");
      li.innerText = step;
      stepList.appendChild(li);
    });
  }
});
