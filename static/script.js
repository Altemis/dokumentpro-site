document.addEventListener("DOMContentLoaded", () => {
  const userIcon = document.getElementById("userIcon");
  const dropdown = document.getElementById("userDropdown");

  userIcon.addEventListener("click", () => {
    dropdown.style.display = dropdown.style.display === "flex" ? "none" : "flex";
  });

  document.addEventListener("click", (e) => {
    if (!userIcon.contains(e.target) && !dropdown.contains(e.target)) {
      dropdown.style.display = "none";
    }
  });
});

function openModal() {
  document.getElementById('contactModal').style.display = 'flex';
}

function closeModal() {
  document.getElementById('contactModal').style.display = 'none';
}

window.onclick = function(event) {
  const modal = document.getElementById('contactModal');
  if (event.target === modal) {
    modal.style.display = 'none';
  }
}
// === Добавление и удаление из корзины без перезагрузки ===
document.addEventListener("click", async (e) => {
    // --- Добавление в корзину ---
    if (e.target.classList.contains("add-to-cart")) {
        e.preventDefault();

        const templateId = e.target.dataset.id;
        const response = await fetch(`/add_to_cart/${templateId}`, {
            method: "POST",
            headers: { "X-Requested-With": "XMLHttpRequest" }
        });

        const data = await response.json();

        if (data.status === "ok") {
            // Меняем текст кнопки
            e.target.textContent = "✅ В корзине";
            e.target.classList.add("in-cart");

            // Обновляем счётчик
            const countEl = document.querySelector(".cart-count");
            if (countEl) {
                countEl.textContent = data.cart_count > 0 ? data.cart_count : "";
            }
        }
    }

    // --- Удаление из корзины ---
    if (e.target.classList.contains("remove-from-cart")) {
        e.preventDefault();

        const templateId = e.target.dataset.id;
        const response = await fetch(`/remove_from_cart/${templateId}`, {
            method: "POST",
            headers: { "X-Requested-With": "XMLHttpRequest" }
        });

        const data = await response.json();

        if (data.status === "ok") {
            // Удаляем элемент из DOM
            e.target.closest(".cart-item").remove();

            // Обновляем счётчик
            const countEl = document.querySelector(".cart-count");
            if (countEl) {
                countEl.textContent = data.cart_count > 0 ? data.cart_count : "";
            }
        }
    }
});


